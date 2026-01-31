import os
from os.path import isdir
from google.genai import types


def write_file(working_directory, file_path, content):
    try:
        working_directory_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_directory_abs, file_path))

        if (
            os.path.commonpath([working_directory_abs, target_path])
            != working_directory_abs
        ):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(target_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        # Get the folder part only
        target_dir = os.path.dirname(target_path)
        # Create the folders, not the file itself
        os.makedirs(target_dir, exist_ok=True)

        with open(target_path, "w") as f:
            f.write(content)
        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )

    except Exception as e:
        return f"Error: {e}"


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites a file with the provided content.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["working_directory", "file_path", "content"],
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The root directory where the project is located.",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to be written, starting from the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The full text content to be saved to the file. This will replace the entire contents of the file.",
            ),
        },
    ),
)
