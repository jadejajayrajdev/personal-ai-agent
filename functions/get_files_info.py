import os

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}

def get_files_info(working_directory: str, directory: str = ".") -> str:

    try:
        # Validate path
        absolute_working_directory = os.path.abspath(working_directory)
        target_directory =  os.path.normpath(os.path.join(absolute_working_directory, directory))
        valid_target_directory = os.path.commonpath([absolute_working_directory, target_directory]) == absolute_working_directory
        if not valid_target_directory:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_directory):
            return f'Error: "{directory}" is not a directory'

        # return files info
        result: list[str] = []
        for item in os.listdir(target_directory):
            item_path = os.path.join(target_directory, item)
            size = os.path.getsize(item_path)
            is_dir = os.path.isdir(item_path)
            result.append(f"- {item}: file_size={size} bytes, is_dir={is_dir}")
        return "\n".join(result)
    except Exception as e:
        return f"Error: {e}"
