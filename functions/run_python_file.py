import os
import subprocess

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a Python file in a specified file path relative to the working directory",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path of the Python file to execute, relative to the working directory (default is the working directory itself)",
                },
                "args": {
                    "type": "List of strings or None",
                    "description": "Optional arguments that can be provided while executing a Python file",
                },
            },
            "required": ["file_path"],
        },
    },
}

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        # Validate path
        absolute_working_directory = os.path.abspath(working_directory)
        target_file_path =  os.path.normpath(os.path.join(absolute_working_directory, file_path))
        valid_target_file = os.path.commonpath([absolute_working_directory, target_file_path]) == absolute_working_directory
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        # Command to run
        command = ["python", target_file_path]
        if args:
            command.extend(args)

        # Run python file
        result: list[str] = []
        completed_process: subprocess.CompletedProcess[str] = subprocess.run(command, capture_output=True, text=True, check=True, timeout=30)
        if completed_process.returncode != 0:
            result.append(f"Process exited with code {completed_process.returncode}")
        elif not completed_process.stdout and not completed_process.stderr:
            result.append("No output produced")
        else:
            if completed_process.stdout:
                result.append(f"STDOUT: {completed_process.stdout}")
            if completed_process.stderr:
                result.append(f"STDERR: {completed_process.stderr}")
        return "\n".join(result)

    except Exception as e:
        return f"Error: executing Python file: {e}"
