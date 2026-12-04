import os
from pathlib import Path


def directory():
    root = Path(os.environ.get("CURATA_DATA_DIR", Path.home() / ".curata")).expanduser().resolve()
    for start in (Path.cwd(), Path(__file__).resolve().parent):
        for parent in (start, *start.parents):
            if (parent / ".git").exists():
                if root.is_relative_to(parent):
                    raise ValueError("Choose a data directory outside the checkout")
                break
    mode = os.environ.get("CURATA_MODE", "fixture")
    if mode not in {"fixture", "gmail"}:
        raise ValueError("Unknown mode")
    path = root / mode
    if path.resolve() != path:
        raise ValueError("Unexpected directory link")
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return path


def local_file(name):
    path = directory() / name
    if path.is_symlink() or path.resolve().parent != directory():
        raise ValueError("Unexpected file link")
    return path
