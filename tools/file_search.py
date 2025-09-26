import os
from difflib import SequenceMatcher
from pathlib import Path

class FileSearch:
    @staticmethod
    def find_by_name(search_term: str, directory: str = ".", recursive: bool = True, limit: int = 20) -> str:
        try:
            if not os.path.exists(directory):
                return f"Error: Directory '{directory}' not found"

            search_term_lower = search_term.lower()
            matches = []

            if recursive:
                for root, dirs, files in os.walk(directory):
                    for file in files:
                        similarity = SequenceMatcher(None, search_term_lower, file.lower()).ratio()
                        if similarity > 0.3 or search_term_lower in file.lower():
                            full_path = os.path.join(root, file)
                            matches.append({
                                'path': full_path,
                                'name': file,
                                'similarity': similarity,
                                'size': os.path.getsize(full_path),
                                'modified': os.path.getmtime(full_path)
                            })
            else:
                for file in os.listdir(directory):
                    file_path = os.path.join(directory, file)
                    if os.path.isfile(file_path):
                        similarity = SequenceMatcher(None, search_term_lower, file.lower()).ratio()
                        if similarity > 0.3 or search_term_lower in file.lower():
                            matches.append({
                                'path': file_path,
                                'name': file,
                                'similarity': similarity,
                                'size': os.path.getsize(file_path),
                                'modified': os.path.getmtime(file_path)
                            })

            matches.sort(key=lambda x: x['similarity'], reverse=True)
            matches = matches[:limit]

            if not matches:
                return f"No files found matching '{search_term}'"

            result = f"Found {len(matches)} file(s) matching '{search_term}':\n\n"
            for i, match in enumerate(matches, 1):
                size_mb = match['size'] / (1024 * 1024)
                result += f"{i}. {match['name']}\n"
                result += f"   Path: {match['path']}\n"
                result += f"   Size: {size_mb:.2f} MB | Match: {match['similarity']*100:.0f}%\n\n"

            return result

        except Exception as e:
            return f"Error searching files: {str(e)}"

    @staticmethod
    def search_by_extension(extension: str, directory: str = ".", recursive: bool = True) -> str:
        try:
            if not os.path.exists(directory):
                return f"Error: Directory '{directory}' not found"

            if not extension.startswith('.'):
                extension = '.' + extension

            files = []

            if recursive:
                for root, dirs, filenames in os.walk(directory):
                    for filename in filenames:
                        if filename.endswith(extension):
                            full_path = os.path.join(root, filename)
                            files.append({
                                'path': full_path,
                                'name': filename,
                                'size': os.path.getsize(full_path),
                                'modified': os.path.getmtime(full_path)
                            })
            else:
                for filename in os.listdir(directory):
                    file_path = os.path.join(directory, filename)
                    if os.path.isfile(file_path) and filename.endswith(extension):
                        files.append({
                            'path': file_path,
                            'name': filename,
                            'size': os.path.getsize(file_path),
                            'modified': os.path.getmtime(file_path)
                        })

            if not files:
                return f"No {extension} files found in '{directory}'"

            files.sort(key=lambda x: x['modified'], reverse=True)

            result = f"Found {len(files)} {extension} file(s):\n\n"
            for i, file in enumerate(files[:50], 1):
                size_mb = file['size'] / (1024 * 1024)
                result += f"{i}. {file['name']} ({size_mb:.2f} MB)\n"
                result += f"   {file['path']}\n\n"

            return result

        except Exception as e:
            return f"Error searching by extension: {str(e)}"