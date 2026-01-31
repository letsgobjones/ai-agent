import os
from config import MAX_CHARS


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
