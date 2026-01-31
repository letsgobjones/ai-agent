import os
from config import MAX_CHARS
from google.genai import types


def get_file_content(working_directory, file_path):
    try:
        # Build the full address
        working_dir_abs = os.path.abspath(working_directory)
        # Use normpath to clean up any "../" tricks
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        #  Security Check: Is the common path still the working directory?
        if os.path.commonpath([target_path, working_dir_abs]) != working_dir_abs:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Existence Check: Use the absolute target_path
        if not os.path.isfile(target_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_path, "r") as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += (
                    f'[...File "{target_path}" truncated at {MAX_CHARS} characters]'
                )
        return content

    except Exception as e:
        return f"Error: {e}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Retrieves the full text content of a specific file from the filesystem.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["working_directory", "file_path"],
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The root directory where the file is located.",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the specific file to be read, relative to the current working directory.",
            ),
        },
    ),
)
