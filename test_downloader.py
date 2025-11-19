from downloader import M3U8Downloader
import os

# Sample public M3U8 URL (Big Buck Bunny or similar)
# This is a stable test URL often used for HLS testing
URL = "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8"

def test_download():
    print("Starting test download...")
    output_dir = "test_downloads"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    downloader = M3U8Downloader(
        url=URL,
        output_dir=output_dir,
        filename="test_video",
        workers=3
    )
    
    downloader.run()
    
    # Verify output
    expected_file = os.path.join(output_dir, "test_video.mp4")
    if os.path.exists(expected_file):
        print(f"SUCCESS: File created at {expected_file}")
        size = os.path.getsize(expected_file)
        print(f"File size: {size / 1024 / 1024:.2f} MB")
    else:
        print("FAILURE: Output file not found.")

if __name__ == "__main__":
    test_download()
