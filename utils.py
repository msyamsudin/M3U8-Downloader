import re
import os
import shutil
import subprocess
import sys
import zipfile
import io
import requests

def get_headers(user_agent_choice, referer="https://www.patreon.com"):
    """
    Generates HTTP headers based on user choice.
    """
    user_agents = {
        "1": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "2": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15",
        "3": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0"
    }
    
    ua = user_agents.get(str(user_agent_choice), user_agents["1"])
    
    return {
        "User-Agent": ua,
        "Referer": referer,
        "Origin": referer
    }

def sanitize_filename(filename):
    """
    Sanitizes a string to be safe for use as a filename.
    """
    return re.sub(r'[<>:"/\\|?*]', '_', filename)

FFMPEG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg_bin")
FFMPEG_EXE = os.path.join(FFMPEG_DIR, "ffmpeg.exe")

def get_ffmpeg_path():
    if os.path.exists(FFMPEG_EXE):
        return FFMPEG_EXE
    return 'ffmpeg'

def install_ffmpeg():
    print("Mendownload FFmpeg portable...")
    url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    try:
        resp = requests.get(url, stream=True, timeout=60)
        resp.raise_for_status()
        total = int(resp.headers.get('content-length', 0))
        chunk_size = 8192
        data = io.BytesIO()
        downloaded = 0
        for chunk in resp.iter_content(chunk_size=chunk_size):
            if chunk:
                data.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = int(downloaded * 100 / total)
                    print(f"\r  Download: {pct}%", end='', flush=True)
        print()

        os.makedirs(FFMPEG_DIR, exist_ok=True)
        tmp_extract = os.path.join(FFMPEG_DIR, ".tmp_extract")
        os.makedirs(tmp_extract, exist_ok=True)

        data.seek(0)
        with zipfile.ZipFile(data) as zf:
            zf.extractall(tmp_extract)

        for root, dirs, files in os.walk(tmp_extract):
            for f in files:
                if f == "ffmpeg.exe":
                    src = os.path.join(root, f)
                    shutil.move(src, FFMPEG_EXE)
                    break
            else:
                continue
            break

        shutil.rmtree(tmp_extract, ignore_errors=True)
        print(f"FFmpeg berhasil diunduh ke: {FFMPEG_EXE}")

    except Exception as e:
        print(f"\nGagal mendownload FFmpeg: {e}")
        print("Silakan install FFmpeg secara manual: https://ffmpeg.org/download.html")
        sys.exit(1)

def check_ffmpeg():
    if os.path.exists(FFMPEG_EXE):
        return

    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

    print("FFmpeg tidak ditemukan di sistem.")
    ans = input("Download FFmpeg portable secara otomatis? (Y/n): ").strip().lower()
    if ans not in ('', 'y', 'yes'):
        print("Silakan install FFmpeg secara manual: https://ffmpeg.org/download.html")
        sys.exit(1)

    install_ffmpeg()

def cleanup_temp_files(folder_path):
    """
    Removes a directory and its contents.
    """
    if os.path.exists(folder_path):
        try:
            shutil.rmtree(folder_path)
        except Exception as e:
            print(f"Error cleaning up {folder_path}: {e}")
