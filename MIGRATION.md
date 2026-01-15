# MIGRATION GUIDE: Mobile Compression → AI Training Storage

## Thay đổi quan trọng (Breaking Changes)

### v1.x (Mobile Compression) → v2.0 (AI Training Storage)

| Aspect | v1.x (Old) | v2.0 (New) |
|--------|------------|------------|
| **Output Format** | JPEG (lossy) | PNG/WebP (lossless) |
| **File Extension** | `.jpg` | `.png` hoặc `.webp` |
| **Quality** | 85% (lossy) | 100% (lossless) |
| **Max Dimension** | 1080px | 2048px |
| **Max Upload Size** | 10MB | 50MB |
| **Target File Size** | 200-600KB | Không giới hạn |
| **Data Loss** | Có (chấp nhận được) | Không (0%) |

## Lý do thay đổi

**Yêu cầu mới**: Ảnh được sử dụng để lưu trữ phục vụ huấn luyện AI, không phải hiển thị cho người dùng cuối.

**Ưu tiên**:
- ❌ ~~File size nhỏ cho mobile~~ 
- ✅ **Tính toàn vẹn dữ liệu 100%**
- ✅ **Giữ nguyên texture, gradient, micro-contrast**
- ✅ **Không xử lý tự động (no enhancement)**

## Migration Steps

### 1. Update Configuration

#### Old (.env)
```env
IMAGE_MAX_DIMENSION=1080
IMAGE_QUALITY=85
```

#### New (.env)
```env
IMAGE_MAX_DIMENSION=2048
IMAGE_OUTPUT_FORMAT=PNG  # hoặc WEBP_LOSSLESS
PNG_COMPRESSION_LEVEL=6
MAX_CONTENT_LENGTH=52428800  # 50MB
```

### 2. Update Code (nếu có custom integration)

#### Old API Response
```json
{
  "data": {
    "url": "http://api.com/uploads/abc123.jpg",
    "format": "JPEG",
    "quality": 85,
    "size_kb": 345
  }
}
```

#### New API Response
```json
{
  "data": {
    "url": "http://api.com/uploads/abc123.png",
    "format": "PNG",
    "lossless": true,
    "resized": false,
    "size_kb": 2456,
    "size_mb": 2.4
  }
}
```

### 3. Handle Larger File Sizes

```python
# Old: Expect 200-600KB files
# New: Expect 1-10MB files (lossless)

# Update your storage capacity planning
# Old: 1GB = ~2000 images
# New: 1GB = ~200-500 images
```

### 4. Update MIME Type Handling

#### Old (client-side)
```javascript
// Mobile app sent compressed JPEG
formData.append('image', {
  uri: compressedUri,
  type: 'image/jpeg',
  name: 'photo.jpg'
});
```

#### New (client-side)
```javascript
// Send original quality, let server handle lossless storage
formData.append('image', {
  uri: originalUri,  // Don't compress on client
  type: originalMimeType,  // Can be any format
  name: originalFilename
});
// Server will convert to lossless format
```

### 5. Update Image Display (nếu cần)

```html
<!-- Old: JPEG images -->
<img src="/uploads/image.jpg" alt="Photo">

<!-- New: PNG/WebP images -->
<img src="/uploads/image.png" alt="Training Data">
<!-- Or -->
<img src="/uploads/image.webp" alt="Training Data">
```

## Backward Compatibility

### Option 1: Dual Format Support (khuyến nghị)

Giữ cả v1 và v2 endpoints:

```python
# v1 endpoint (mobile compression) - deprecated
@app.route('/api/v1/upload', methods=['POST'])
def upload_compressed():
    # Old logic: JPEG compression
    pass

# v2 endpoint (AI training) - current
@app.route('/api/upload', methods=['POST'])
def upload_lossless():
    # New logic: Lossless storage
    pass
```

### Option 2: Format Parameter

```python
@app.route('/api/upload', methods=['POST'])
def upload():
    mode = request.args.get('mode', 'lossless')  # 'lossless' or 'compressed'
    
    if mode == 'compressed':
        # Old mobile logic
        return process_for_mobile(file)
    else:
        # New AI training logic
        return process_for_ai(file)
```

## Storage Impact

### Disk Space
- **Old**: 200-600KB per image
- **New**: 1-10MB per image (5-10x larger)
- **Action**: Ensure adequate storage or use cloud storage

### Bandwidth
- **Old**: Optimized for mobile networks
- **New**: Larger files, may need CDN
- **Action**: Consider cloud storage with CDN

## Performance Considerations

### Processing Speed
```
PNG (compress_level=6):
- Small images (< 1MB): ~100-200ms
- Large images (2-5MB): ~300-500ms

WebP Lossless (method=6):
- Small images: ~150-300ms
- Large images: ~400-700ms
```

**Recommendation**: 
- Development: PNG (faster)
- Production: WebP lossless (better compression)

## Testing Checklist

- [ ] Upload JPEG → converts to lossless format
- [ ] Upload PNG → preserved as-is
- [ ] Upload image > 2048px → resized with LANCZOS
- [ ] Upload image < 2048px → no resize
- [ ] Verify `lossless: true` in response
- [ ] Check file sizes (expect larger)
- [ ] Test RGBA images (transparency preserved)
- [ ] Verify no quality degradation
- [ ] Test batch upload
- [ ] Check storage capacity

## Rollback Plan

Nếu cần rollback về v1.x:

```bash
# 1. Restore old files
git checkout v1.x-branch -- image_service.py app.py config.py

# 2. Update .env
IMAGE_MAX_DIMENSION=1080
IMAGE_QUALITY=85

# 3. Restart server
python app.py
```

## FAQ

**Q: File quá lớn so với trước?**  
A: Đúng, đây là expected behavior. Lossless format lớn hơn 5-10x nhưng giữ 100% data integrity cho AI training.

**Q: Có thể dùng cả 2 modes?**  
A: Có, implement dual endpoints hoặc mode parameter (xem Option 1, 2 ở trên).

**Q: Ảnh cũ (JPEG) có bị ảnh hưởng?**  
A: Không, ảnh đã upload giữ nguyên. Chỉ ảnh mới được xử lý theo logic mới.

**Q: Client có cần thay đổi gì?**  
A: Minimal. Chỉ cần handle file extension mới (.png/.webp thay vì .jpg) và expect larger file sizes.

**Q: Production deployment?**  
A: Khuyến nghị:
1. Deploy v2.0 lên staging
2. Test thoroughly
3. Update clients nếu cần
4. Deploy production with monitoring
5. Watch storage usage

## Contact

Nếu gặp vấn đề trong migration, tạo issue hoặc liên hệ support team.
