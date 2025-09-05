#1. Create a Python script that:

# Prompts the user for a URL containing an image

# Creates a directory called "Fetched_Images" if it doesn't exist

# Downloads the image from the provided URL

# Saves it to the Fetched_Images directory with an appropriate filename

# Handles errors gracefully, respecting that not all connections succeed


import requests
import os
from urllib.parse import urlparse

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URL from user
    url = input("Please enter the image URL: ")
    
    try:
        # Create directory if it doesn't exist
        os.makedirs("Fetched_Images", exist_ok=True)
        
        # Fetch the image
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise exception for bad status codes
        
        # Extract filename from URL or generate one
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        if not filename:
            filename = "downloaded_image.jpg"
            
        # Save the image
        filepath = os.path.join("Fetched_Images", filename)
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
            
        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")
        print("\nConnection strengthened. Community enriched.")
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ An error occurred: {e}")

if __name__ == "__main__":
    main()



# 2.Modified for multiple Urls


import requests
import os
import hashlib
from urllib.parse import urlparse

def fetch_image(url, seen_hashes):
    try:
        # Fetch with timeout and stream to avoid loading huge files in memory
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # --- Security precautions ---
        # Check content type: allow only images
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (Not an image): {url}")
            return None

        # Limit file size (precaution against giant files)
        max_size = 5 * 1024 * 1024  # 5 MB
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > max_size:
            print(f"✗ Skipped (Too large > 5MB): {url}")
            return None

        # Extract filename from URL
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = "downloaded_image.jpg"

        filepath = os.path.join("Fetched_Images", filename)

        # Read the content in chunks and calculate hash to detect duplicates
        hasher = hashlib.sha256()
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(8192):
                if chunk:
                    f.write(chunk)
                    hasher.update(chunk)

        file_hash = hasher.hexdigest()
        if file_hash in seen_hashes:
            # Duplicate found → remove and skip
            os.remove(filepath)
            print(f"✗ Duplicate skipped: {filename}")
            return None

        # Record the new hash
        seen_hashes.add(file_hash)

        print(f"✓ Saved: {filename}")
        return filepath

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ Error with {url}: {e}")
    return None


def main():
    print("Welcome to the Ubuntu Image Fetcher (Challenge Mode)")
    print("Mindfully fetching multiple images from the web\n")

    # Get multiple URLs separated by commas
    urls = input("Enter image URLs (comma-separated): ").split(",")

    # Clean URLs
    urls = [u.strip() for u in urls if u.strip()]

    # Create directory if not exists
    os.makedirs("Fetched_Images", exist_ok=True)

    seen_hashes = set()  # Store file hashes for duplicate detection

    for url in urls:
        fetch_image(url, seen_hashes)


if __name__ == "__main__":
    main()
