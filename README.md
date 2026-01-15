# Image Storage API for AI Training

Pipeline lưu trữ ảnh lossless (không mất dữ liệu) chất lượng cao cho huấn luyện AI, được xây dựng với Flask + Pillow.

## 🎯 Mục đích sử dụng

**⚠️ Hệ thống này được thiết kế để lưu trữ ảnh phục vụ huấn luyện AI, KHÔNG phải để tối ưu hiển thị cho người dùng cuối.**

### Ưu tiên chính:
- ✅ **Tính toàn vẹn dữ liệu 100%** - Không mất thông tin
- ✅ **Lưu trữ lossless** - PNG hoặc WebP lossless
- ✅ **Giữ nguyên texture, gradient, micro-contrast**
- ✅ **Không xử lý tự động** - Không enhance, sharpen, denoise
- ✅ **Resize tối thiểu** - Chỉ khi thật sự cần (> 2048px)
- ✅ **Bảo toàn color space** - Giữ nguyên RGB, RGBA, etc.

## 🚀 Tính năng chính

- **Lossless Storage**: Lưu ảnh ở định dạng PNG hoặc WebP lossless - 100% data integrity
- **Minimal Processing**: Chỉ resize khi cạnh dài > 2048px, sử dụng LANCZOS resampling
- **No Lossy Compression**: KHÔNG áp dụng JPEG quality reduction, chroma subsampling
- **Preserve Color Space**: Giữ nguyên RGBA, RGB, grayscale - không convert
- **No Auto Enhancement**: Không tăng/giảm contrast, brightness, sharpen, denoise
- **High Resolution Support**: Upload lên đến 50MB
- **Batch Upload**: Xử lý nhiều ảnh cùng lúc
- **Production Ready**: Error handling, logging, cloud-ready

## 📋 Yêu cầu hệ thống

- Python 3.8+
- pip (Python package manager)

## 🚀 Cài đặt

### 1. Clone hoặc tải project

```bash
cd ApiNutri
```

### 2. Tạo virtual environment (khuyến nghị)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 4. Cấu hình môi trường

```bash
# Copy file .env.example thành .env
copy .env.example .env
```

Chỉnh sửa `.env`:
```env
IMAGE_OUTPUT_FORMAT=PNG  # hoặc WEBP_LOSSLESS
IMAGE_MAX_DIMENSION=2048  # Only resize if exceeds
PNG_COMPRESSION_LEVEL=6   # 0-9 (higher = slower but smaller)
```

### 5. Chạy server

```bash
# Development mode
python app.py

# Production mode với Gunicorn (Linux/Mac)
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Production mode với Waitress (Windows)
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

Server sẽ chạy tại: `http://localhost:5000`

## 📱 API Endpoints

### 1. Health Check

**GET** `/api/health`

Kiểm tra trạng thái server.

**Response:**
```json
{
  "success": true,
  "service": "AI Training Image Storage API",
  "status": "healthy",
  "version": "2.0.0",
  "storage_format": "PNG",
  "lossless": true
}
```

### 2. Upload Single Image (Lossless)

**POST** `/api/upload`

Upload và lưu trữ ảnh ở định dạng lossless cho AI training.

**Request:**
- Content-Type: `multipart/form-data`
- Field name: `image` hoặc `file`
- Max size: 50MB
- Supported formats: JPEG, PNG, WebP, BMP, TIFF

**Response thành công (201):**
```json
{
  "success": true,
  "message": "Image stored successfully in lossless format for AI training",
  "data": {
    "url": "http://localhost:5000/uploads/abc123_def456.png",
    "filename": "abc123_def456.png",
    "size_kb": 2456.78,
    "size_mb": 2.40,
    "size_bytes": 2515968,
    "dimensions": {
      "width": 2048,
      "height": 1536
    },
    "format": "PNG",
    "lossless": true,
    "resized": false,
    "original": {
      "format": "JPEG",
      "mode": "RGB",
      "dimensions": {
        "width": 2048,
        "height": 1536
      }
    }
  }
}
```

**Response lỗi (400):**
```json
{
  "success": false,
  "error": "Image processing failed",
  "message": "Invalid file extension. Allowed: jpg, jpeg, png"
}
```

### 3. Upload Multiple Images

**POST** `/api/upload/batch`

Upload và xử lý nhiều ảnh cùng lúc.

**Request:**
- Content-Type: `multipart/form-data`
- Field name: `images` hoặc `images[]` (multiple files)

**Response (201):**
```json
{
  "success": true,
  "message": "Processed 3 of 3 images",
  "data": {
    "uploaded": [
      {
        "success": true,
        "index": 0,
        "url": "http://localhost:5000/uploads/abc123.jpg",
        "filename": "abc123.jpg",
        "size_kb": 345.67
      }
    ],
    "failed": [],
    "total": 3,
    "successful": 3,
    "failed_count": 0
  }
}
```

### 4. Get Image

**GET** `/api/images/<filename>`

Lấy ảnh đã upload.

**Response:** Image file (image/jpeg)

### 5. Delete Image

**DELETE** `/api/images/<filename>`

Xóa ảnh đã upload.

**Response (200):**
```json
{
  "success": true,
  "message": "Image \"abc123.jpg\" deleted successfully"
}
```

## 📱 Tích hợp với Mobile App

### Android (Kotlin) Example

```kotlin
import okhttp3.*
import okhttp3.MediaType.Companion.toMediaType
import java.io.File

class ImageUploadService {
    private val client = OkHttpClient()
    private val baseUrl = "http://your-server.com"

    fun uploadImage(file: File, callback: (String?) -> Unit) {
        val requestBody = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart(
                "image",
                file.name,
                RequestBody.create("image/jpeg".toMediaType(), file)
            )
            .build()

        val request = Request.Builder()
            .url("$baseUrl/api/upload")
            .post(requestBody)
            .build()

        client.newCall(request).enqueue(object : Callback {
            override fun onResponse(call: Call, response: Response) {
                val json = JSONObject(response.body?.string() ?: "")
                val imageUrl = json.getJSONObject("data").getString("url")
                callback(imageUrl)
            }

            override fun onFailure(call: Call, e: IOException) {
                callback(null)
            }
        })
    }
}
```

### iOS (Swift) Example

```swift
import UIKit

class ImageUploadService {
    let baseURL = "http://your-server.com"
    
    func uploadImage(_ image: UIImage, completion: @escaping (String?) -> Void) {
        guard let url = URL(string: "\(baseURL)/api/upload") else { return }
        guard let imageData = image.jpegData(compressionQuality: 0.8) else { return }
        
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        
        let boundary = UUID().uuidString
        request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")
        
        var body = Data()
        body.append("--\(boundary)\r\n".data(using: .utf8)!)
        body.append("Content-Disposition: form-data; name=\"image\"; filename=\"image.jpg\"\r\n".data(using: .utf8)!)
        body.append("Content-Type: image/jpeg\r\n\r\n".data(using: .utf8)!)
        body.append(imageData)
        body.append("\r\n--\(boundary)--\r\n".data(using: .utf8)!)
        
        request.httpBody = body
        
        URLSession.shared.dataTask(with: request) { data, response, error in
            guard let data = data,
                  let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let responseData = json["data"] as? [String: Any],
                  let imageUrl = responseData["url"] as? String else {
                completion(nil)
                return
            }
            completion(imageUrl)
        }.resume()
    }
}
```

### React Native Example

```javascript
import { Platform } from 'react-native';
import * as ImagePicker from 'expo-image-picker';

const uploadImage = async (imageUri) => {
  const formData = new FormData();
  
  formData.append('image', {
    uri: Platform.OS === 'ios' ? imageUri.replace('file://', '') : imageUri,
    type: 'image/jpeg',
    name: 'photo.jpg',
  });

  try {
    const response = await fetch('http://your-server.com/api/upload', {
      method: 'POST',
      body: formData,
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    const result = await response.json();
    if (result.success) {
      console.log('Image URL:', result.data.url);
      return result.data.url;
    }
  } catch (error) {
    console.error('Upload failed:', error);
    return null;
  }
};

// Usage
const pickAndUploadImage = async () => {
  const result = await ImagePicker.launchImageLibraryAsync({
    mediaTypes: ImagePicker.MediaTypeOptions.Images,
    quality: 0.8,
    allowsEditing: true,
  });

  if (!result.canceled) {
    const imageUrl = await uploadImage(result.assets[0].uri);
    // Use imageUrl in your app
  }
};
```

### Flutter (Dart) Example

```dart
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';
import 'dart:io';

class ImageUploadService {
  final String baseUrl = 'http://your-server.com';
  
  Future<String?> uploadImage(File imageFile) async {
    var request = http.MultipartRequest(
      'POST',
      Uri.parse('$baseUrl/api/upload'),
    );
    
    request.files.add(
      await http.MultipartFile.fromPath('image', imageFile.path)
    );
    
    try {
      var response = await request.send();
      var responseData = await response.stream.bytesToString();
      var json = jsonDecode(responseData);
      
      if (json['success']) {
        return json['data']['url'];
      }
      return null;
    } catch (e) {
      print('Upload error: $e');
      return null;
    }
  }
}

// Usage
final picker = ImagePicker();
final image = await picker.pickImage(source: ImageSource.gallery);

if (image != null) {
  final service = ImageUploadService();
  final imageUrl = await service.uploadImage(File(image.path));
  print('Uploaded: $imageUrl');
}
```

## ☁️ Mở rộng sang Cloud Storage

### AWS S3 Integration

1. Cài đặt boto3:
```bash
pip install boto3
```

2. Uncomment code S3 adapter trong `image_service.py`

3. Cấu hình trong `.env`:
```
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
AWS_S3_BUCKET=your-bucket
AWS_REGION=us-east-1
```

4. Sửa `image_service.py` để sử dụng S3:
```python
from image_service import ImageService, S3StorageAdapter

s3_adapter = S3StorageAdapter(
    bucket_name=os.getenv('AWS_S3_BUCKET'),
    region=os.getenv('AWS_REGION'),
    access_key=os.getenv('AWS_ACCESS_KEY_ID'),
    secret_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

# Sau khi compress, upload lên S3
s3_url = s3_adapter.upload(local_path, filename)
```

### Firebase Storage Integration

1. Cài đặt firebase-admin:
```bash
pip install firebase-admin
```

2. Tạo Firebase adapter tương tự S3 adapter

3. Download service account key từ Firebase Console

4. Cấu hình và sử dụng

## 🔒 Security Best Practices

1. **File Validation**: API đã validate extension và MIME type
2. **File Size Limit**: Giới hạn 10MB mỗi file
3. **Random Filenames**: Tránh path traversal attacks
4. **CORS Configuration**: Cấu hình CORS phù hợp với domain của bạn
5. **HTTPS**: Luôn dùng HTTPS trong production
6. **Environment Variables**: Không commit .env file
7. **Rate Limiting**: Cân nhắc thêm rate limiting cho production

## 📊 Performance Tips

1. **Client-side Resize**: Mobile client nên resize ảnh trước khi upload
2. **CDN**: Sử dụng CDN để serve static images
3. **Async Processing**: Với volume lớn, xem xét dùng Celery/RQ
4. **Caching**: Cache processed images với Redis
5. **Load Balancing**: Dùng nginx hoặc load balancer cho multiple instances

## 🔧 Production Deployment

### Docker Deployment

Tạo `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create uploads directory
RUN mkdir -p uploads

# Expose port
EXPOSE 5000

# Run with gunicorn
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;
    client_max_body_size 10M;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /uploads/ {
        alias /path/to/uploads/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

## 🧪 Testing

Test API với curl:

```bash
# Upload single image
curl -X POST http://localhost:5000/api/upload \
  -F "image=@/path/to/image.jpg"

# Get image
curl http://localhost:5000/api/images/filename.jpg --output downloaded.jpg

# Delete image
curl -X DELETE http://localhost:5000/api/images/filename.jpg

# Batch upload
curl -X POST http://localhost:5000/api/upload/batch \
  -F "images=@image1.jpg" \
  -F "images=@image2.jpg" \
  -F "images=@image3.jpg"
```

Test với Postman:
1. Tạo POST request tới `http://localhost:5000/api/upload`
2. Chọn Body → form-data
3. Add key `image` với type `File`
4. Chọn file và gửi request

## 📝 Cấu trúc Project

```
ApiNutri/
├── app.py                  # Flask application & API endpoints
├── image_service.py        # Core image processing service
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .env                  # Your environment config (don't commit!)
├── uploads/              # Uploaded images directory
└── README.md            # This file
```

## 🐛 Troubleshooting

**Lỗi "No module named 'PIL'":**
```bash
pip install Pillow
```

**Lỗi "413 Request Entity Too Large":**
- Tăng `MAX_CONTENT_LENGTH` trong config.py
- Cấu hình nginx client_max_body_size nếu dùng nginx

**Ảnh bị mất chất lượng:**
- Tăng `IMAGE_QUALITY` trong config (85-95)
- Kiểm tra client có resize quá mức không

**Upload chậm:**
- Resize ảnh ở client trước khi upload
- Sử dụng CDN hoặc cloud storage
- Enable compression trong nginx

## 📄 License

MIT License - Feel free to use in your projects

## 🤝 Support

Nếu gặp vấn đề, hãy tạo issue hoặc liên hệ support.

---

**Made with ❤️ for Mobile Developers**
