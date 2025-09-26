import os
import glob as glob_module

class FileOperations:
    @staticmethod
    def file_read(file_path: str) -> str:
        try:
            if not os.path.exists(file_path):
                return f"Error: File '{file_path}' not found"

            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return f"File '{file_path}' contents:\n{content}"
        except Exception as e:
            return f"Error reading file: {str(e)}"

    @staticmethod
    def file_write(file_path: str, content: str) -> str:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Successfully wrote to '{file_path}'"
        except Exception as e:
            return f"Error writing file: {str(e)}"

    @staticmethod
    def file_append(file_path: str, content: str) -> str:
        try:
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(content)
            return f"Successfully appended to '{file_path}'"
        except Exception as e:
            return f"Error appending to file: {str(e)}"

    @staticmethod
    def list_files(directory: str = ".", pattern: str = "*") -> str:
        try:
            if not os.path.exists(directory):
                return f"Error: Directory '{directory}' not found"

            search_pattern = os.path.join(directory, pattern)
            files = glob_module.glob(search_pattern)

            if not files:
                return f"No files found matching pattern '{pattern}' in '{directory}'"

            file_list = "\n".join([f"- {os.path.basename(f)}" for f in files])
            return f"Files in '{directory}' matching '{pattern}':\n{file_list}"
        except Exception as e:
            return f"Error listing files: {str(e)}"