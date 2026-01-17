import os
import shutil
import tempfile
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv
import yt_dlp

# Load environment variables
load_dotenv()

def download_youtube_video(url, output_path):
    """Downloads a YouTube video to the specified path."""
    ydl_opts = {
        'format': 'best[height<=720]/best',  # Simplified format selector
        'outtmpl': os.path.join(output_path, 'input_video.%(ext)s'),
        'noplaylist': True,
        'quiet': False,
        'no_warnings': False,
        'nocheckcertificate': True,
        'extractor_args': {'youtube': {'player_client': ['android', 'web']}},  # Use android client to bypass restrictions
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"DEBUG: Starting download for {url}")
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            # Check for common extensions
            for ext in ['.mp4', '.webm', '.mkv']:
                potential_file = os.path.join(output_path, f'input_video{ext}')
                if os.path.exists(potential_file):
                    print(f"DEBUG: Found file at {potential_file}")
                    return potential_file
                    
            return filename
    except Exception as e:
        print(f"Error downloading YouTube video: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def configure_gemini(api_key):
    """Configures the Gemini API with the provided key."""
    if not api_key:
        return False
    genai.configure(api_key=api_key)
    return True

def save_uploaded_file(uploaded_file):
    """Saves an uploaded file to a temporary directory."""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            return tmp_file.name
    except Exception as e:
        print(f"Error saving file: {e}")
        return None

def cleanup_temp_files(file_paths):
    """Removes temporary files."""
    for path in file_paths:
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception as e:
            print(f"Error removing file {path}: {e}")

def create_temp_dir():
    """Creates a temporary directory for processing."""
    temp_dir = tempfile.mkdtemp()
    return temp_dir

def remove_temp_dir(dir_path):
    """Removes a temporary directory."""
    try:
        shutil.rmtree(dir_path)
    except Exception as e:
        print(f"Error removing directory {dir_path}: {e}")

def zip_files(files_to_zip, output_zip_path):
    """Zips a list of files into a single zip file."""
    import zipfile
    try:
        with zipfile.ZipFile(output_zip_path, 'w') as zipf:
            for file in files_to_zip:
                if os.path.exists(file):
                    zipf.write(file, os.path.basename(file))
        return output_zip_path
    except Exception as e:
        print(f"Error zipping files: {e}")
        return None

