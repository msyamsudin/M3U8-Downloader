import os
import sys
from downloader import M3U8Downloader
from utils import get_headers

import argparse

def get_args():
    parser = argparse.ArgumentParser(description="M3U8 Downloader")
    parser.add_argument("url", nargs="?", help="M3U8 URL")
    parser.add_argument("-o", "--output", default="downloads", help="Output directory")
    parser.add_argument("-n", "--name", help="Output filename (without extension)")
    parser.add_argument("-r", "--referer", default="https://www.patreon.com", help="Referer URL")
    parser.add_argument("-u", "--user-agent", default="1", help="User Agent choice (1: Win/Chrome, 2: Mac/Safari, 3: Firefox) or custom string")
    parser.add_argument("-w", "--workers", type=int, default=3, help="Number of download workers")
    return parser.parse_args()

def main():
    args = get_args()
    
    # Interactive mode if URL is not provided via CLI
    if not args.url:
        print("=== M3U8 Downloader ===")
        
        # 1. URL
        url = input("Enter M3U8 URL: ").strip()
        if not url:
            print("URL is required.")
            return
            
        # 2. Referer
        referer_input = input(f"Enter Referer (default: {args.referer}): ").strip()
        referer = referer_input if referer_input else args.referer
        
        # 3. User Agent
        print("\nSelect User-Agent:")
        print("1. Windows (Chrome)")
        print("2. Mac (Safari)")
        print("3. Firefox")
        ua_input = input("Choice (1-3, default 1): ").strip()
        ua_choice = ua_input if ua_input else "1"
        
        # 4. Output Folder
        out_input = input(f"\nEnter Output Folder (default: {args.output}): ").strip()
        output_dir = out_input if out_input else args.output
        
        # 5. Filename
        name_input = input("Enter Output Filename (without extension): ").strip()
        filename = name_input if name_input else "video"
        
        # 6. Workers
        try:
            w_input = input(f"Enter Number of Workers (default {args.workers}): ").strip()
            workers = int(w_input) if w_input else args.workers
        except ValueError:
            workers = args.workers
            
    else:
        # CLI Mode
        url = args.url
        referer = args.referer
        ua_choice = args.user_agent
        output_dir = args.output
        filename = args.name if args.name else "video"
        workers = args.workers
        print(f"Starting download for: {filename}")

    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    headers = get_headers(ua_choice, referer)
    
    downloader = M3U8Downloader(
        url=url,
        output_dir=output_dir,
        filename=filename,
        workers=workers,
        headers=headers
    )
    
    downloader.run()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
