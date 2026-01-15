# Quick Start Guide - AI Training Image Storage

## Cài đặt nhanh

```bash
# 1. Cài đặt dependencies
pip install -r requirements.txt

# 2. Copy file cấu hình
copy .env.example .env

# 3. Chạy server
python app.py
```

Server sẽ chạy tại: http://localhost:5000

## Test nhanh với curl

```bash
# Upload ảnh (lossless storage)
curl -X POST http://localhost:5000/api/upload -F "image=@your_image.jpg"

# Kiểm tra server
curl http://localhost:5000/api/health
```

## Các tính năng chính

✅ **Lossless Storage**: PNG hoặc WebP lossless - 100% data integrity  
✅ **No Quality Loss**: Không mất dữ liệu, phục vụ AI training  
✅ **Minimal Resize**: Chỉ resize nếu > 2048px với LANCZOS  
✅ **Preserve Color**: Giữ nguyên RGBA, RGB, grayscale  
✅ **No Auto Processing**: Không enhance/sharpen/denoise  
✅ **High Resolution**: Support 50MB files  
✅ **Production-ready**: Error handling đầy đủ  
✅ **Cloud-ready**: Dễ mở rộng sang S3/Firebase  

## API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/api/health` | Kiểm tra server |
| POST | `/api/upload` | Upload ảnh lossless |
| POST | `/api/upload/batch` | Upload nhiều ảnh |
| GET | `/api/images/<filename>` | Lấy ảnh |
| DELETE | `/api/images/<filename>` | Xóa ảnh |

## Cấu hình quan trọng

### .env file
```env
IMAGE_OUTPUT_FORMAT=PNG         # hoặc WEBP_LOSSLESS
IMAGE_MAX_DIMENSION=2048        # Chỉ resize nếu > giá trị này
PNG_COMPRESSION_LEVEL=6         # 0-9 (lossless, chỉ ảnh hưởng tốc độ)
MAX_CONTENT_LENGTH=52428800     # 50MB
```

## So sánh PNG vs WebP Lossless

| Format | File Size | Speed | Quality | Compatibility |
|--------|-----------|-------|---------|---------------|
| **PNG** | Lớn hơn | Nhanh | 100% | Universal |
| **WebP Lossless** | Nhỏ hơn 25-30% | Chậm hơn | 100% | Modern |

**Khuyến nghị:**
- Development: PNG (dễ debug)
- Production: WebP lossless (tiết kiệm storage)

## Test API Response

```json
{
  "success": true,
  "message": "Image stored successfully in lossless format for AI training",
  "data": {
    "url": "http://localhost:5000/uploads/abc123.png",
    "format": "PNG",
    "lossless": true,
    "resized": false,
    "size_mb": 2.4
  }
}
```

## Python Example

```python
import requests

with open('training_image.jpg', 'rb') as f:
    files = {'image': f}
    response = requests.post('http://localhost:5000/api/upload', files=files)
    
data = response.json()
print(f"URL: {data['data']['url']}")
print(f"Lossless: {data['data']['lossless']}")
print(f"Resized: {data['data']['resized']}")
```

## ⚠️ Important Notes

- **Mục đích**: AI training data storage, KHÔNG phải mobile optimization
- **Ưu tiên**: Data integrity > File size
- **Resize**: Chỉ khi thật sự cần (> 2048px)
- **Format**: Lossless only (PNG/WebP lossless)
- **No Processing**: Không áp dụng enhancement tự động

Xem [README.md](README.md) để biết chi tiết đầy đủ.
