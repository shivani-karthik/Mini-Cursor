import ast
import json
from scanner import scan_files
from tools import read_file


def extract_function(node):
    """Extract information about a function."""
    return{
        "name":node.name,
        "arguments":ast.unparse(node.args),
        "start_line":node.lineno,
        "end_line":node.end_lineno,
        "is_async":isinstance(node, ast.AsyncFunctionDef)
    }


def parse_code(code: str) -> dict:
    """Parse Python source code and extract structural information."""
    result={
        "functions":[],
        "classes":[],
        "imports":[],
        "error":None
    }

    try:
        tree=ast.parse(code)

    except SyntaxError as error:
        result["error"]={
            "message":error.msg,
            "line":error.lineno
        }
        return result

    for node in tree.body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            result["functions"].append(
                extract_function(node)
            )

        elif isinstance(node, ast.ClassDef):
            class_info={
                "name":node.name,
                "start_line":node.lineno,
                "end_line":node.end_lineno,
                "methods":[]
            }

            for item in node.body:
                if isinstance(item,(ast.FunctionDef, ast.AsyncFunctionDef)):
                    class_info["methods"].append(
                        extract_function(item)
                    )

            result["classes"].append(class_info)

        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            result["imports"].append(
                ast.unparse(node)
            )
    return result


def analyze_file(path: str) -> dict:
    """Read and analyze a single Python file."""
    try:
        code=read_file(path)
        return parse_code(code)
    except (OSError, ValueError, RuntimeError) as error:
        return {"error": str(error)}


def analyze_project() -> dict:
    """Scan and analyze all Python files in the workspace."""
    project_map = {}
    files = scan_files()
    for file in files:
        if file.endswith(".py"):
            project_map[file] = analyze_file(file)
    return project_map


if __name__ == "__main__":
    project_map = analyze_project()
    print(json.dumps(project_map, indent=4))
