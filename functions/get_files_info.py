# functions/get_files_info.py
#
import os
from google.genai import types


def get_files_info(working_directory, directory="."):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        print(f"This is the working_dir_abs: {working_dir_abs}")

        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        print(f"This is the target_dir: {target_dir}")

        # Will be True or Faluse
        valid_target = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )
        print(f"This is the valid_target: {valid_target}")

        if not valid_target:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        file_names = os.listdir(target_dir)
        files_info = []

        for file_name in file_names:
            file_path = os.path.join(target_dir, file_name)

            file_size = os.path.getsize(file_path)
            is_dir = os.path.isdir(file_path)

            line = f"- {file_name}: file_size={file_size} bytes, is_dir={is_dir}"
            files_info.append(line)
        return "\n".join(files_info)

    except Exception as e:
        return f"Error: {e}"


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself).",
            ),
        },
    ),
)
