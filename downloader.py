import os
import re
import time
import requests
import m3u8
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse
from tqdm import tqdm
import msvcrt
import threading
from utils import sanitize_filename, cleanup_temp_files, check_ffmpeg, get_ffmpeg_path

class M3U8Downloader:
    def __init__(self, url, output_dir, filename, workers=3, headers=None):
        self.url = url
        self.output_dir = output_dir
        self.filename = sanitize_filename(filename)
        self.workers = workers
        self.headers = headers or {}
        
        self.temp_dir = os.path.join(self.output_dir, f".tmp_{self.filename}")
        self.segments_dir = os.path.join(self.temp_dir, "segments")
        self.progress_file = os.path.join(self.temp_dir, "progress.json")
        
        self.segments = []
        self.downloaded_segments = set()
        self.is_paused = False
        self.is_stopped = False
        self.total_segments = 0
        self.pbar = None
        self.lock = threading.Lock()
        self.active_retries = 0
        self.total_errors = 0
        
        # Create directories
        os.makedirs(self.segments_dir, exist_ok=True)

    def parse_playlist(self):
        print("Parsing M3U8 playlist...")
        try:
            response = requests.get(self.url, headers=self.headers, timeout=10)
            response.raise_for_status()
            playlist = m3u8.loads(response.text)
            
            if playlist.is_variant:
                print("Master playlist detected. Selecting the highest quality...")
                # Simple logic: pick the last playlist (usually highest quality)
                # A better approach would be to parse bandwidth, but this suffices for now.
                playlist_uri = playlist.playlists[-1].uri
                self.url = urljoin(self.url, playlist_uri)
                return self.parse_playlist()
            
            self.segments = []
            for i, segment in enumerate(playlist.segments):
                seg_url = segment.uri
                if not seg_url.startswith('http'):
                    seg_url = urljoin(self.url, seg_url)
                self.segments.append({
                    'index': i,
                    'url': seg_url,
                    'filename': f"segment_{i:05d}.ts"
                })
            
            self.total_segments = len(self.segments)
            print(f"Found {self.total_segments} segments.")
            
        except Exception as e:
            print(f"Error parsing playlist: {e}")
            raise

    def load_progress(self):
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r') as f:
                    data = json.load(f)
                    self.downloaded_segments = set(data.get('downloaded', []))
                print(f"Resuming download. {len(self.downloaded_segments)} segments already downloaded.")
            except Exception as e:
                print(f"Error loading progress: {e}")

    def save_progress(self):
        try:
            with self.lock:
                downloaded_list = list(self.downloaded_segments)
                
            with open(self.progress_file, 'w') as f:
                json.dump({'downloaded': downloaded_list}, f)
        except Exception as e:
            print(f"Error saving progress: {e}")

    def download_segment(self, segment):
        if self.is_stopped:
            return False
            
        seg_index = segment['index']
        if seg_index in self.downloaded_segments:
            return True

        url = segment['url']
        filename = segment['filename']
        filepath = os.path.join(self.segments_dir, filename)
        
        attempts = 0
        max_retries = 5
        
        while attempts < max_retries:
            if self.is_stopped:
                return False
            
            while self.is_paused:
                time.sleep(0.5)
                if self.is_stopped:
                    return False

            try:
                response = requests.get(url, headers=self.headers, stream=True, timeout=20)
                response.raise_for_status()
                
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            
                return True
            except Exception as e:
                attempts += 1
                # Exponential backoff: 1s, 2s, 4s, 8s, 16s
                wait_time = min(2 ** (attempts - 1), 30)
                
                with self.lock:
                    self.active_retries += 1
                    self.total_errors += 1
                self._update_status()
                
                time.sleep(wait_time) # Exponential backoff-ish
                
                with self.lock:
                    self.active_retries -= 1
                self._update_status()
        
        return False

    def _update_status(self):
        if not self.pbar:
            return
            
        with self.lock:
            if self.active_retries > 0:
                desc = f"⟳ Reconnecting ({self.active_retries})"
            elif self.is_paused:
                desc = "PAUSED"
            else:
                desc = "Downloading"
            
            self.pbar.set_description(desc)
            
            if self.total_errors > 0:
                self.pbar.set_postfix(errors=self.total_errors)

    def monitor_input(self):
        print("Controls: [P] Pause/Resume, [S/Q] Stop")
        while not self.is_stopped and (len(self.downloaded_segments) < self.total_segments):
            if msvcrt.kbhit():
                key = msvcrt.getch().decode('utf-8').lower()
                if key == 'p':
                    self.is_paused = not self.is_paused
                    state = "PAUSED" if self.is_paused else "RESUMED"
                    if self.pbar:
                        self.pbar.set_description(f"Downloading ({state})")
                elif key in ['s', 'q']:
                    self.is_stopped = True
                    print("\nStopping download...")
            time.sleep(0.1)

    def download_all(self):
        self.load_progress()
        
        segments_to_download = [s for s in self.segments if s['index'] not in self.downloaded_segments]
        
        if not segments_to_download:
            print("All segments already downloaded.")
            return True

        # Start input monitoring thread
        input_thread = threading.Thread(target=self.monitor_input, daemon=True)
        input_thread.start()

        self.pbar = tqdm(total=self.total_segments, initial=len(self.downloaded_segments), unit='seg', desc="Downloading")
        
        with ThreadPoolExecutor(max_workers=self.workers) as executor:
            futures = {executor.submit(self.download_segment, seg): seg for seg in segments_to_download}
            
            for future in as_completed(futures):
                seg = futures[future]
                try:
                    success = future.result()
                    if success:
                        self.downloaded_segments.add(seg['index'])
                        self.pbar.update(1)
                        if len(self.downloaded_segments) % 10 == 0:
                            self.save_progress()
                    else:
                        if not self.is_stopped:
                            print(f"\nFailed to download segment {seg['index']}")
                except Exception as e:
                    print(f"\nError in thread: {e}")
                
                if self.is_stopped:
                    executor.shutdown(wait=False, cancel_futures=True)
                    break

        self.pbar.close()
        self.save_progress()
        
        if self.is_stopped:
            print("Download stopped by user.")
            return False
            
        return len(self.downloaded_segments) == self.total_segments

    def _run_ffmpeg(self, cmd, desc, cwd=None):
        cmd = cmd + ['-progress', 'pipe:', '-nostats']

        process = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            cwd=cwd, text=True, bufsize=1
        )

        total_seconds = None
        output_lines = []
        pbar = tqdm(desc=desc, bar_format='{desc}: {bar} {percentage:.0f}%')

        for line in process.stdout:
            output_lines.append(line)
            if len(output_lines) > 200:
                output_lines.pop(0)

            line = line.strip()

            if total_seconds is None:
                m = re.search(r'Duration: (\d+):(\d+):(\d+)\.(\d+)', line)
                if m:
                    h, mi, s, ms = map(int, m.groups())
                    total_seconds = h * 3600 + mi * 60 + s + ms / 100

            if line.startswith('out_time='):
                time_str = line.split('=', 1)[1]
                if time_str and time_str != 'N/A':
                    parts = time_str.split(':')
                    if len(parts) == 3:
                        try:
                            cur = int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
                            if total_seconds:
                                pbar.n = int(min(cur / total_seconds, 1.0) * 100)
                                pbar.refresh()
                        except ValueError:
                            pass

        process.wait()
        pbar.n = 100
        pbar.refresh()
        pbar.close()

        if process.returncode != 0:
            raise subprocess.CalledProcessError(
                process.returncode, cmd, stderr=''.join(output_lines[-100:])
            )

    def merge_and_convert(self):
        abs_temp_dir = os.path.abspath(self.temp_dir)
        abs_output_dir = os.path.abspath(self.output_dir)

        list_file_path = os.path.join(abs_temp_dir, "files.txt")
        with open(list_file_path, 'w') as f:
            for i in range(self.total_segments):
                f.write(f"file 'segments/segment_{i:05d}.ts'\n")

        output_ts = os.path.join(abs_output_dir, f"{self.filename}.ts")
        output_mp4 = os.path.join(abs_output_dir, f"{self.filename}.mp4")

        ffmpeg = get_ffmpeg_path()
        cmd_merge = [
            ffmpeg, '-y', '-f', 'concat', '-safe', '0',
            '-i', 'files.txt',
            '-c', 'copy', output_ts
        ]

        try:
            self._run_ffmpeg(cmd_merge, "Merging", cwd=abs_temp_dir)
            print(f"Merged to {output_ts}")

            cmd_convert = [
                ffmpeg, '-y', '-i', output_ts,
                '-c', 'copy', '-bsf:a', 'aac_adtstoasc', output_mp4
            ]
            self._run_ffmpeg(cmd_convert, "Converting", cwd=abs_output_dir)
            print(f"Converted to {output_mp4}")

            os.remove(output_ts)
            cleanup_temp_files(self.temp_dir)
            print("Cleanup complete.")

        except subprocess.CalledProcessError as e:
            print(f"FFmpeg error: {e}")
            print(e.stderr)
            print("Keeping temporary files for manual inspection.")
        except FileNotFoundError:
            print("FFmpeg not found. Please install FFmpeg to merge and convert files.")

    def run(self):
        check_ffmpeg()
        try:
            self.parse_playlist()
            if self.download_all():
                self.merge_and_convert()
        except KeyboardInterrupt:
            print("\nInterrupted by user.")
            self.save_progress()
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")
