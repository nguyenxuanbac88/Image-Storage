"""
Example script demonstrating how to use the Image Upload API
"""
import requests
import os
from pathlib import Path


# Configuration
API_BASE_URL = "http://localhost:5000"
API_UPLOAD_URL = f"{API_BASE_URL}/api/upload"
API_BATCH_UPLOAD_URL = f"{API_BASE_URL}/api/upload/batch"


def upload_single_image(image_path: str) -> dict:
    """
    Upload a single image to the API
    
    Args:
        image_path: Path to the image file
        
    Returns:
        API response as dictionary
    """
    if not os.path.exists(image_path):
        print(f"Error: File not found: {image_path}")
        return None
    
    print(f"Uploading: {image_path}")
    
    with open(image_path, 'rb') as f:
        files = {'image': f}
        response = requests.post(API_UPLOAD_URL, files=files)
    
    if response.status_code == 201:
        data = response.json()
        print("✓ Upload successful!")
        print(f"  URL: {data['data']['url']}")
        print(f"  Size: {data['data']['size_kb']} KB")
        print(f"  Dimensions: {data['data']['dimensions']['width']}x{data['data']['dimensions']['height']}")
        return data
    else:
        print(f"✗ Upload failed: {response.status_code}")
        print(f"  Error: {response.json().get('message', 'Unknown error')}")
        return None


def upload_multiple_images(image_paths: list) -> dict:
    """
    Upload multiple images in a single batch request
    
    Args:
        image_paths: List of paths to image files
        
    Returns:
        API response as dictionary
    """
    print(f"Uploading {len(image_paths)} images...")
    
    files = []
    for path in image_paths:
        if os.path.exists(path):
            files.append(('images', open(path, 'rb')))
        else:
            print(f"Warning: File not found: {path}")
    
    if not files:
        print("Error: No valid files to upload")
        return None
    
    try:
        response = requests.post(API_BATCH_UPLOAD_URL, files=files)
        
        # Close file handles
        for _, f in files:
            f.close()
        
        if response.status_code == 201:
            data = response.json()
            print(f"✓ Batch upload completed!")
            print(f"  Successful: {data['data']['successful']}")
            print(f"  Failed: {data['data']['failed_count']}")
            
            for item in data['data']['uploaded']:
                print(f"  - {item['filename']}: {item['size_kb']} KB")
            
            return data
        else:
            print(f"✗ Batch upload failed: {response.status_code}")
            print(f"  Error: {response.json().get('message', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return None


def check_health() -> bool:
    """
    Check if the API server is running
    
    Returns:
        True if server is healthy, False otherwise
    """
    try:
        response = requests.get(f"{API_BASE_URL}/api/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Server is healthy: {data['service']} v{data['version']}")
            return True
        else:
            print("✗ Server returned non-200 status")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to server. Is it running?")
        return False
    except Exception as e:
        print(f"✗ Error checking health: {str(e)}")
        return False


def download_image(image_url: str, output_path: str) -> bool:
    """
    Download an image from the API
    
    Args:
        image_url: URL of the image
        output_path: Path to save the downloaded image
        
    Returns:
        True if download successful, False otherwise
    """
    try:
        response = requests.get(image_url, stream=True)
        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"✓ Downloaded to: {output_path}")
            return True
        else:
            print(f"✗ Download failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error downloading: {str(e)}")
        return False


def delete_image(filename: str) -> bool:
    """
    Delete an image from the server
    
    Args:
        filename: Name of the file to delete
        
    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        url = f"{API_BASE_URL}/api/images/{filename}"
        response = requests.delete(url)
        
        if response.status_code == 200:
            print(f"✓ Deleted: {filename}")
            return True
        else:
            print(f"✗ Delete failed: {response.status_code}")
            print(f"  Error: {response.json().get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"✗ Error deleting: {str(e)}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Image Upload API - Example Client")
    print("=" * 60)
    print()
    
    # Check server health
    print("1. Checking server health...")
    if not check_health():
        print("\nPlease start the server first:")
        print("  python app.py")
        exit(1)
    
    print()
    
    # Example 1: Single image upload
    print("2. Example: Single Image Upload")
    print("-" * 60)
    
    # You need to provide your own test image
    test_image = "test_image.jpg"
    
    if os.path.exists(test_image):
        result = upload_single_image(test_image)
        
        if result:
            # Download the processed image
            filename = result['data']['filename']
            download_image(result['data']['url'], f"downloaded_{filename}")
            
            # Optionally delete it
            # delete_image(filename)
    else:
        print(f"  Skipped: Test image '{test_image}' not found")
    
    print()
    
    # Example 2: Batch upload
    print("3. Example: Batch Upload")
    print("-" * 60)
    
    test_images = ["image1.jpg", "image2.jpg", "image3.png"]
    existing_images = [img for img in test_images if os.path.exists(img)]
    
    if existing_images:
        result = upload_multiple_images(existing_images)
    else:
        print(f"  Skipped: No test images found")
        print(f"  Looking for: {', '.join(test_images)}")
    
    print()
    print("=" * 60)
    print("Examples completed!")
    print("=" * 60)
