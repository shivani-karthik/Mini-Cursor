from pathlib import Path
import subprocess
import os

WORKSPACE=(Path(__file__).resolve().parent/"workspace").resolve()

IGNORE_DIRS={".git",".venv","venv","__pycache__","node_modules",".pytest_cache","dist","build"}

IGNORE_EXTENSIONS={".pyc",".exe",".dll",".jpg",".jpeg",".png",".pdf",".zip",".mp4",".mp3"}

def scan_files()->list[str]:
    """
    Recursively scan the workspace and return relative file paths.
    Respect Git ignore rules and exclude unnecessary files.
    """
    if not WORKSPACE.is_dir():
        raise FileNotFoundError("Workspace directory does not exist.")

    files =[]

    is_git_repo=any((folder/".git").exists() for folder in [WORKSPACE,*WORKSPACE.parents])

    if is_git_repo:
        result=subprocess.run(["git","ls-files", "--cached","--others","--exclude-standard","-z", "--","."],
            cwd=WORKSPACE,
            capture_output=True,
            check=True,
            timeout=10
        )

        paths=[
            WORKSPACE/os.fsdecode(path)
            for path in result.stdout.split(b"\0")
            if path
        ]

    else:
        paths=WORKSPACE.rglob("*")

    for item in paths:
        if item.is_symlink() or not item.is_file():
            continue

        if not item.resolve().is_relative_to(WORKSPACE):
            continue

        relative_path = item.relative_to(WORKSPACE)

        if any(part in IGNORE_DIRS for part in relative_path.parts):
            continue

        if item.suffix.lower() in IGNORE_EXTENSIONS:
            continue

        if item.name.startswith(".env"):
            continue

        files.append(relative_path.as_posix())

    return sorted(set(files))


if __name__=="__main__":
    try:
        files=scan_files()

        print("\nFiles found:\n")

        for file in files:
            print(file)

        print(f"\nTotal files: {len(files)}")

    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Scanner error: {error}")
