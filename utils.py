import re
import os
import shutil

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

def cleanup_temp_files(folder_path):
    """
    Removes a directory and its contents.
    """
    if os.path.exists(folder_path):
        try:
            shutil.rmtree(folder_path)
        except Exception as e:
            print(f"Error cleaning up {folder_path}: {e}")
