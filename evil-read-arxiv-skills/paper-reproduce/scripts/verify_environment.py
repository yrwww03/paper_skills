#!/usr/bin/env python3
"""
Verify and lock the reproduction environment.

Records Python, framework, CUDA versions, and key dependencies.
Supports requirements.txt, environment.yaml (conda), and pip freeze.
"""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


def get_python_version() -> str:
    return sys.version.split()[0]


def get_pip_freeze() -> Dict[str, str]:
    """Get all installed packages via pip freeze."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True, text=True, check=True, timeout=30,
        )
        packages = {}
        for line in result.stdout.strip().splitlines():
            line = line.strip()
            if not line or line.startswith(("#", "-e", "git+")):
                continue
            if "==" in line:
                name, version = line.split("==", 1)
                packages[name.lower()] = version
        return packages
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
        return {}


def check_cuda() -> Optional[str]:
    """Detect CUDA version via nvidia-smi ornvcc."""
    # Try nvidia-smi first
    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        try:
            result = subprocess.run(
                [nvidia_smi, "--query-gpu=name,driver_version", "--format=csv,noheader"],
                capture_output=True, text=True, check=True, timeout=15,
            )
            return result.stdout.strip()
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            pass

    # Try nvcc
    nvcc = shutil.which("nvcc")
    if nvcc:
        try:
            result = subprocess.run(
                [nvcc, "--version"], capture_output=True, text=True, check=True, timeout=15,
            )
            match = re.search(r"release (\d+\.\d+)", result.stdout)
            if match:
                return f"CUDA {match.group(1)}"
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            pass

    return None


def check_torch() -> Optional[str]:
    """Detect PyTorch version and CUDA availability."""
    try:
        import torch
        info = f"torch=={torch.__version__}"
        if torch.cuda.is_available():
            info += f", cuda_available={torch.cuda.is_available()}"
            info += f", device_count={torch.cuda.device_count()}"
            info += f", device_name={torch.cuda.get_device_name(0)}"
        return info
    except ImportError:
        return None


def check_tensorflow() -> Optional[str]:
    """Detect TensorFlow version."""
    try:
        import tensorflow as tf
        return f"tensorflow=={tf.__version__}"
    except ImportError:
        return None


def load_requirements(path: Path) -> Dict[str, str]:
    """Parse a requirements.txt file."""
    packages = {}
    if not path.is_file():
        return packages
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "--")):
            continue
        if "==" in line:
            name, version = line.split("==", 1)
            packages[name.lower()] = version
    return packages


def compare_requirements(
    expected: Dict[str, str], actual: Dict[str, str]
) -> List[Dict[str, str]]:
    """Compare expected vs actual packages and report drift."""
    diffs = []
    for name, expected_ver in expected.items():
        actual_ver = actual.get(name)
        if actual_ver is None:
            diffs.append({
                "package": name,
                "expected": expected_ver,
                "actual": "missing",
                "drift": "missing",
            })
        elif actual_ver != expected_ver:
            diffs.append({
                "package": name,
                "expected": expected_ver,
                "actual": actual_ver,
                "drift": f"{expected_ver} → {actual_ver}",
            })
    return diffs


def main():
    parser = argparse.ArgumentParser(
        description="Verify and lock reproduction environment"
    )
    parser.add_argument(
        "--requirements",
        type=Path,
        help="Path to requirements.txt to compare against",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("environment_report.json"),
        help="Output JSON path (default: environment_report.json)",
    )
    parser.add_argument(
        "--project-name",
        default="unnamed",
        help="Project name for the report",
    )
    args = parser.parse_args()

    report = {
        "project": args.project_name,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "hostname": platform.node(),
        "platform": platform.platform(),
        "python": get_python_version(),
        "pip_path": shutil.which("pip") or "not found",
        "cuda": check_cuda(),
        "frameworks": {
            "torch": check_torch(),
            "tensorflow": check_tensorflow(),
        },
        "python_packages": get_pip_freeze(),
    }

    if args.requirements:
        expected = load_requirements(args.requirements)
        actual = report["python_packages"]
        report["requirements_path"] = str(args.requirements)
        report["dependency_drift"] = compare_requirements(expected, actual)
        report["drift_count"] = len(report["dependency_drift"])

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Environment report written to {args.output}")

    if args.requirements:
        drifted = report["dependency_drift"]
        if drifted:
            print(f"\n⚠️  {len(drifted)} dependency drift(s) detected:")
            for d in drifted:
                print(f"   {d['package']}: {d['drift']}")
        else:
            print("\n✅ All required dependencies match.")

    # Return non-zero if drift is detected
    sys.exit(1 if args.requirements and report.get("drift_count", 0) > 0 else 0)


if __name__ == "__main__":
    main()
