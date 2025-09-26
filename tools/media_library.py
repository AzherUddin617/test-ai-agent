import os
import re
from datetime import datetime, timedelta
from pathlib import Path

class MediaLibrary:
    VIDEO_EXTENSIONS = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpg', '.mpeg'}

    @staticmethod
    def list_movies(directory: str = ".", sort_by: str = "name") -> str:
        try:
            if not os.path.exists(directory):
                return f"Error: Directory '{directory}' not found"

            movies = []

            for root, dirs, files in os.walk(directory):
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in MediaLibrary.VIDEO_EXTENSIONS:
                        full_path = os.path.join(root, file)
                        size = os.path.getsize(full_path)
                        modified = os.path.getmtime(full_path)

                        movies.append({
                            'name': file,
                            'path': full_path,
                            'size': size,
                            'modified': modified,
                            'extension': ext
                        })

            if not movies:
                return f"No video files found in '{directory}'"

            if sort_by == "recent":
                movies.sort(key=lambda x: x['modified'], reverse=True)
            elif sort_by == "size":
                movies.sort(key=lambda x: x['size'], reverse=True)
            else:
                movies.sort(key=lambda x: x['name'].lower())

            result = f"Found {len(movies)} video file(s):\n\n"
            for i, movie in enumerate(movies[:100], 1):
                size_gb = movie['size'] / (1024 * 1024 * 1024)
                mod_date = datetime.fromtimestamp(movie['modified']).strftime('%Y-%m-%d %H:%M')
                result += f"{i}. {movie['name']}\n"
                result += f"   Size: {size_gb:.2f} GB | Modified: {mod_date}\n"
                result += f"   {movie['path']}\n\n"

            return result

        except Exception as e:
            return f"Error listing movies: {str(e)}"

    @staticmethod
    def list_series(directory: str = ".") -> str:
        try:
            if not os.path.exists(directory):
                return f"Error: Directory '{directory}' not found"

            series_pattern = re.compile(r'[sS](\d+)[eE](\d+)', re.IGNORECASE)
            series_dict = {}

            for root, dirs, files in os.walk(directory):
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in MediaLibrary.VIDEO_EXTENSIONS:
                        match = series_pattern.search(file)
                        if match:
                            season = int(match.group(1))
                            episode = int(match.group(2))

                            series_name = re.split(r'[sS]\d+[eE]\d+', file)[0].strip()
                            series_name = re.sub(r'[\.\-_]', ' ', series_name).strip()

                            if series_name not in series_dict:
                                series_dict[series_name] = {}
                            if season not in series_dict[series_name]:
                                series_dict[series_name][season] = []

                            full_path = os.path.join(root, file)
                            series_dict[series_name][season].append({
                                'episode': episode,
                                'name': file,
                                'path': full_path,
                                'size': os.path.getsize(full_path)
                            })

            if not series_dict:
                return f"No TV series found in '{directory}'"

            result = f"Found {len(series_dict)} TV series:\n\n"
            for series_name, seasons in sorted(series_dict.items()):
                total_episodes = sum(len(episodes) for episodes in seasons.values())
                result += f"📺 {series_name}\n"
                result += f"   Seasons: {len(seasons)} | Episodes: {total_episodes}\n"

                for season_num in sorted(seasons.keys()):
                    episodes = sorted(seasons[season_num], key=lambda x: x['episode'])
                    result += f"   Season {season_num}: {len(episodes)} episodes\n"

                result += "\n"

            return result

        except Exception as e:
            return f"Error listing series: {str(e)}"

    @staticmethod
    def categorize_media(directory: str = ".") -> str:
        try:
            if not os.path.exists(directory):
                return f"Error: Directory '{directory}' not found"

            categories = {
                'Movies': [],
                'TV Series': [],
                'Unknown': []
            }

            series_pattern = re.compile(r'[sS]\d+[eE]\d+')

            for root, dirs, files in os.walk(directory):
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in MediaLibrary.VIDEO_EXTENSIONS:
                        full_path = os.path.join(root, file)
                        size = os.path.getsize(full_path)

                        if series_pattern.search(file):
                            categories['TV Series'].append({
                                'name': file,
                                'path': full_path,
                                'size': size
                            })
                        else:
                            categories['Movies'].append({
                                'name': file,
                                'path': full_path,
                                'size': size
                            })

            result = "Media Library Categories:\n\n"

            for category, items in categories.items():
                if items:
                    total_size = sum(item['size'] for item in items) / (1024 * 1024 * 1024)
                    result += f"📁 {category}: {len(items)} files ({total_size:.2f} GB)\n"

            return result

        except Exception as e:
            return f"Error categorizing media: {str(e)}"

    @staticmethod
    def recent_added(directory: str = ".", days: int = 7) -> str:
        try:
            if not os.path.exists(directory):
                return f"Error: Directory '{directory}' not found"

            cutoff_time = datetime.now() - timedelta(days=days)
            recent_files = []

            for root, dirs, files in os.walk(directory):
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in MediaLibrary.VIDEO_EXTENSIONS:
                        full_path = os.path.join(root, file)
                        modified = os.path.getmtime(full_path)

                        if datetime.fromtimestamp(modified) > cutoff_time:
                            recent_files.append({
                                'name': file,
                                'path': full_path,
                                'size': os.path.getsize(full_path),
                                'modified': modified
                            })

            if not recent_files:
                return f"No files added in the last {days} days"

            recent_files.sort(key=lambda x: x['modified'], reverse=True)

            result = f"Recently added (last {days} days): {len(recent_files)} file(s)\n\n"
            for i, file in enumerate(recent_files[:50], 1):
                size_gb = file['size'] / (1024 * 1024 * 1024)
                mod_date = datetime.fromtimestamp(file['modified']).strftime('%Y-%m-%d %H:%M')
                result += f"{i}. {file['name']}\n"
                result += f"   Added: {mod_date} | Size: {size_gb:.2f} GB\n"
                result += f"   {file['path']}\n\n"

            return result

        except Exception as e:
            return f"Error finding recent files: {str(e)}"