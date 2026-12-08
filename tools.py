from pathlib import Path

WORKSPACE=(Path(__file__).resolve().parent/"workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)

def get_file_path(path: str)->Path:
    file_path=(WORKSPACE / path).resolve()

    if not file_path.is_relative_to(WORKSPACE):
        raise ValueError("Cannot access files outside the workspace.")

    return file_path


def read_file(path: str)->str:
    file_path=get_file_path(path)

    with open(file_path, "r",encoding="utf-8") as file:
        return file.read()


def write_file(path:str,content:str)->str:
    file_path=get_file_path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(content)

    return f"Successfully wrote to {path}"


if __name__=="__main__":
    try:
        print(write_file("demo.txt","Hello from Mini Cursor!"))
        print("File contents:", read_file("demo.txt"))
        print(write_file("demo.txt", "The file has been updated."))
        print("Updated contents:", read_file("demo.txt"))

    except (OSError, ValueError) as error:
        print(f"Error: {error}")
