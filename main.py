import os
from pathlib import Path


def output_dirs():
    seen = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    candidates = [env_dir, "/output", str(Path.cwd() / "output")]
    for candidate in candidates:
        if candidate and candidate not in seen:
            seen.append(candidate)
    return [Path(item) for item in seen]


def copy_entry():
    source = Path(__file__).resolve().parent / "entry.png"
    data = source.read_bytes()
    if not data:
        raise SystemExit("entry.png is empty")
    for target in output_dirs():
        try:
            target.mkdir(parents=True, exist_ok=True)
            (target / "entry.png").write_bytes(data)
        except Exception:
            continue


if __name__ == "__main__":
    copy_entry()
