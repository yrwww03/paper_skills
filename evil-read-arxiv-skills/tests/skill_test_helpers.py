from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[2]


def read_workspace_text(relative_path: str) -> str:
    return (WORKSPACE / relative_path).read_text(encoding="utf-8")
