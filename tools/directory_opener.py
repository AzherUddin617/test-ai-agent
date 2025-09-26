import os
import subprocess
import platform

class DirectoryOpener:
    @staticmethod
    def open_directory(path: str) -> str:
        try:
            if not os.path.exists(path):
                return f"Error: Path '{path}' not found"

            if os.path.isfile(path):
                path = os.path.dirname(path)

            system = platform.system()

            if system == 'Windows':
                os.startfile(path)
            elif system == 'Darwin':
                subprocess.run(['open', path])
            else:
                subprocess.run(['xdg-open', path])

            return f"Opened directory: {path}"

        except Exception as e:
            return f"Error opening directory: {str(e)}"

    @staticmethod
    def open_file_location(file_path: str) -> str:
        try:
            if not os.path.exists(file_path):
                return f"Error: File '{file_path}' not found"

            directory = os.path.dirname(file_path) if os.path.isfile(file_path) else file_path
            system = platform.system()

            if system == 'Windows':
                subprocess.run(['explorer', '/select,', os.path.abspath(file_path)])
            elif system == 'Darwin':
                subprocess.run(['open', '-R', file_path])
            else:
                subprocess.run(['xdg-open', directory])

            return f"Opened location: {file_path}"

        except Exception as e:
            return f"Error opening file location: {str(e)}"

    @staticmethod
    def open_with_default_app(file_path: str) -> str:
        try:
            if not os.path.exists(file_path):
                return f"Error: File '{file_path}' not found"

            if not os.path.isfile(file_path):
                return f"Error: '{file_path}' is not a file"

            system = platform.system()

            if system == 'Windows':
                os.startfile(file_path)
            elif system == 'Darwin':
                subprocess.run(['open', file_path])
            else:
                subprocess.run(['xdg-open', file_path])

            return f"Opened file: {file_path}"

        except Exception as e:
            return f"Error opening file: {str(e)}"