#!/usr/bin/env python
"""Quick test script for Image Upload API"""
import requests
import os
from PIL import Image

# Create a test image
print("Creating test image...")
img = Image.new('RGB', (1500, 1000), color='blue')
img.save('test_image.jpg', 'JPEG')
print(f"✓ Created test_image.jpg (1500x1000)")

# Test health endpoint
print("\n1. Testing health endpoint...")
response = requests.get('http://localhost:5000/api/health')
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")

# Test upload endpoint
print("\n2. Testing upload endpoint...")
with open('test_image.jpg', 'rb') as f:
    files = {'image': f}
    response = requests.post('http://localhost:5000/api/upload', files=files)

print(f"Status: {response.status_code}")
data = response.json()

if data['success']:
    print("✓ Upload successful!")
    print(f"  URL: {data['data']['url']}")
    print(f"  Format: {data['data']['format']}")
    print(f"  Lossless: {data['data']['lossless']}")
    print(f"  Resized: {data['data']['resized']}")
    print(f"  Size: {data['data']['size_mb']} MB")
    print(f"  Dimensions: {data['data']['dimensions']['width']}x{data['data']['dimensions']['height']}")
    print(f"  Original: {data['data']['original']['format']} {data['data']['original']['dimensions']['width']}x{data['data']['original']['dimensions']['height']}")
else:
    print(f"✗ Upload failed: {data.get('message')}")

print("\n3. Testing batch upload...")
# Create more test images
img2 = Image.new('RGB', (800, 600), color='red')
img2.save('test_image2.jpg', 'JPEG')
img3 = Image.new('RGBA', (1200, 900), color=(0, 255, 0, 128))
img3.save('test_image3.png', 'PNG')

files = [
    ('images', open('test_image.jpg', 'rb')),
    ('images', open('test_image2.jpg', 'rb')),
    ('images', open('test_image3.png', 'rb'))
]

response = requests.post('http://localhost:5000/api/upload/batch', files=files)

# Close files
for _, f in files:
    f.close()

print(f"Status: {response.status_code}")
data = response.json()
print(f"✓ Uploaded: {data['data']['successful']} images")
print(f"✗ Failed: {data['data']['failed_count']} images")

print("\n" + "="*60)
print("All tests completed!")
print("="*60)
