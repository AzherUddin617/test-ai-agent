import os
import requests
from pathlib import Path
import zipfile
import io

class SubtitleTool:
    @staticmethod
    def find_subtitles(video_path: str) -> str:
        try:
            if not os.path.exists(video_path):
                return f"Error: Video file '{video_path}' not found"

            directory = os.path.dirname(video_path)
            video_name = os.path.splitext(os.path.basename(video_path))[0]

            subtitle_extensions = ['.srt', '.sub', '.ass', '.ssa', '.vtt']
            found_subtitles = []

            for ext in subtitle_extensions:
                subtitle_path = os.path.join(directory, video_name + ext)
                if os.path.exists(subtitle_path):
                    found_subtitles.append({
                        'path': subtitle_path,
                        'name': os.path.basename(subtitle_path),
                        'size': os.path.getsize(subtitle_path)
                    })

            for file in os.listdir(directory):
                file_lower = file.lower()
                video_name_lower = video_name.lower()
                if any(file_lower.endswith(ext) for ext in subtitle_extensions):
                    if video_name_lower in file_lower:
                        subtitle_path = os.path.join(directory, file)
                        if not any(s['path'] == subtitle_path for s in found_subtitles):
                            found_subtitles.append({
                                'path': subtitle_path,
                                'name': file,
                                'size': os.path.getsize(subtitle_path)
                            })

            if not found_subtitles:
                return f"No subtitles found for '{video_name}'"

            result = f"Found {len(found_subtitles)} subtitle file(s) for '{video_name}':\n\n"
            for i, sub in enumerate(found_subtitles, 1):
                size_kb = sub['size'] / 1024
                result += f"{i}. {sub['name']} ({size_kb:.2f} KB)\n"
                result += f"   {sub['path']}\n\n"

            return result

        except Exception as e:
            return f"Error finding subtitles: {str(e)}"

    @staticmethod
    def search_opensubtitles(movie_name: str, language: str = "en") -> str:
        try:
            result = f"Subtitle search for '{movie_name}' (Language: {language})\n\n"
            result += "Note: To use OpenSubtitles API, you need:\n"
            result += "1. Register at https://www.opensubtitles.com/\n"
            result += "2. Get an API key\n"
            result += "3. Use the subliminal or opensubtitles-com library\n\n"
            result += "Alternative: Manually download from:\n"
            result += f"- https://www.opensubtitles.org/en/search/sublanguageid-{language}/moviename-{movie_name.replace(' ', '+')}\n"
            result += f"- https://subscene.com/subtitles/searchbytitle?query={movie_name.replace(' ', '+')}\n"

            return result

        except Exception as e:
            return f"Error searching subtitles: {str(e)}"

    @staticmethod
    def list_videos_without_subtitles(directory: str = ".") -> str:
        try:
            if not os.path.exists(directory):
                return f"Error: Directory '{directory}' not found"

            video_extensions = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm'}
            subtitle_extensions = {'.srt', '.sub', '.ass', '.ssa', '.vtt'}

            videos_without_subs = []

            for root, dirs, files in os.walk(directory):
                video_files = [f for f in files if os.path.splitext(f)[1].lower() in video_extensions]

                for video_file in video_files:
                    video_name = os.path.splitext(video_file)[0]
                    has_subtitle = False

                    for sub_ext in subtitle_extensions:
                        sub_file = video_name + sub_ext
                        if sub_file in files:
                            has_subtitle = True
                            break

                    if not has_subtitle:
                        full_path = os.path.join(root, video_file)
                        videos_without_subs.append({
                            'name': video_file,
                            'path': full_path,
                            'size': os.path.getsize(full_path)
                        })

            if not videos_without_subs:
                return f"All video files in '{directory}' have subtitles!"

            result = f"Videos without subtitles: {len(videos_without_subs)}\n\n"
            for i, video in enumerate(videos_without_subs[:100], 1):
                size_gb = video['size'] / (1024 * 1024 * 1024)
                result += f"{i}. {video['name']} ({size_gb:.2f} GB)\n"
                result += f"   {video['path']}\n\n"

            return result

        except Exception as e:
            return f"Error listing videos: {str(e)}"

    @staticmethod
    def create_subtitle_placeholder(video_path: str) -> str:
        try:
            if not os.path.exists(video_path):
                return f"Error: Video file '{video_path}' not found"

            directory = os.path.dirname(video_path)
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            subtitle_path = os.path.join(directory, video_name + '.srt')

            if os.path.exists(subtitle_path):
                return f"Subtitle already exists: {subtitle_path}"

            with open(subtitle_path, 'w', encoding='utf-8') as f:
                f.write("1\n")
                f.write("00:00:00,000 --> 00:00:05,000\n")
                f.write("Subtitle placeholder created\n")
                f.write("\n")

            return f"Created placeholder subtitle: {subtitle_path}"

        except Exception as e:
            return f"Error creating subtitle: {str(e)}"