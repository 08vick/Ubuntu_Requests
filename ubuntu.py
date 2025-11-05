#!/usr/bin/env python3
"""
Ubuntu Image Fetcher
A respectful, community-minded tool for downloading images from the web.

Principles:
- Community: Connects to the global web with purpose
- Respect: Handles errors gracefully, avoids crashes
- Sharing: Saves images in an organized, reusable way
- Practicality: Solves a real-world need safely
"""

import os
import hashlib
import requests
from urllib.parse import urlparse
from pathlib import Path

# Supported image MIME types for safety
ALLOWED_CONTENT_TYPES = {
    'image/jpeg',
    'image/png',
    'image/gif',
    'image/webp',
    'image/bmp',
    'image/tiff'
}

# Directory to store images
DOWNLOAD_DIR = "Fetched_Images"

def get_safe_filename(url: str, content_type: str) -> str:
    """Generate a safe, extension-aware filename from URL and content type."""
    parsed = urlparse(url)
    basename = os.path.basename(parsed.path)
    
    # Clean filename: remove query params, ensure it has an extension
    if '?' in basename:
        basename = basename.split('?')[0]
    
    # Map common MIME types to extensions if missing
    ext_map = {
        'image/jpeg': '.jpg',
        'image/png': '.png',
        'image/gif': '.gif',
        'image/webp': '.webp',
        'image/bmp': '.bmp',
        'image/tiff': '.tiff'
    }
    
    if not basename or '.' not in basename:
        ext = ext_map.get(content_type, '.jpg')
        basename = f"image_{abs(hash(url)) % (10**8)}{ext}"
    else:
        # Ensure extension matches content type (security)
        current_ext = Path(basename).suffix.lower()
        expected_ext = ext_map.get(content_type, '.jpg')
        if current_ext not in expected_ext:
            basename = Path(basename).stem + expected_ext

    # Sanitize filename (remove dangerous chars)
    basename = "".join(c for c in basename if c.isalnum() or c in "._- ")
    return basename or "downloaded_image.jpg"

def is_duplicate(content: bytes, directory: str) -> bool:
    """Check if image already exists by comparing SHA-256 hashes."""
    img_hash = hashlib.sha256(content).hexdigest()
    for file_path in Path(directory).iterdir():
        if file_path.is_file():
            try:
                with open(file_path, 'rb') as f:
                    if hashlib.sha256(f.read()).hexdigest() == img_hash:
                        return True
            except (IOError, OSError):
                continue
    return False

def fetch_image(url: str):
    """Fetch a single image with safety and respect."""
    try:
        print(f"📡 Connecting to: {url}")
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # Check Content-Type for safety
        content_type = response.headers.get('content-type', '').lower()
        if not any(ct in content_type for ct in ALLOWED_CONTENT_TYPES):
            print(f"⚠️  Skipped: Unsupported or unsafe content type: {content_type}")
            return

        # Read content
        content = response.content

        # Prevent duplicates
        if is_duplicate(content, DOWNLOAD_DIR):
            print("♻️  Skipped: Duplicate image already exists.")
            return

        # Generate safe filename
        filename = get_safe_filename(url, content_type)
        filepath = os.path.join(DOWNLOAD_DIR, filename)

        # Save in binary mode
        with open(filepath, 'wb') as f:
            f.write(content)

        print(f"✓ Success: Saved as {filename}")
        
    except requests.exceptions.Timeout:
        print("✗ Error: Request timed out.")
    except requests.exceptions.ConnectionError:
        print("✗ Error: Failed to connect to the server.")
    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP Error: {e}")
    except requests.exceptions.RequestException as e:
        print(f"✗ Network error: {e}")
    except OSError as e:
        print(f"✗ File system error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

def main():
    print("🌍 Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Create download directory
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    # Get input
    user_input = input("Enter one or more image URLs (separated by commas): ").strip()
    if not user_input:
        print("No URL provided. Exiting.")
        return

    urls = [url.strip() for url in user_input.split(',') if url.strip()]

    if not urls:
        print("No valid URLs found.")
        return

    print(f"\n📥 Preparing to fetch {len(urls)} image(s)...\n")

    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}]")
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        fetch_image(url)

    print(f"\n✨ Done! All images are saved in '{DOWNLOAD_DIR}/'")
    print("Connection strengthened. Community enriched. 🌱")

if __name__ == "__main__":
    main()