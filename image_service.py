"""
Image Upload & Lossless Storage Service
Production-ready image processing for AI Training Data Storage
Prioritizes data integrity and maximum information preservation
"""
import os
import uuid
import secrets
from pathlib import Path
from typing import Tuple, Optional
from PIL import Image
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage


class ImageProcessingError(Exception):
    """Custom exception for image processing errors"""
    pass


class ImageService:
    """
    Service class for handling image uploads with lossless storage
    Designed for AI training data - maximum data integrity
    Supports easy cloud storage integration
    """
    
    # Supported image formats - Extended for AI training data
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp', 'bmp', 'tiff', 'tif'}
    ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png', 'image/webp', 'image/bmp', 'image/tiff'}
    
    # Image processing settings - AI Training optimization
    MAX_DIMENSION = 2048  # Only resize if exceeds this (preserve quality)
    OUTPUT_FORMAT = 'PNG'  # Lossless format: 'PNG' or 'WEBP_LOSSLESS'
    PNG_COMPRESSION_LEVEL = 6  # 0-9, balance between size and speed
    
    # File size limits - Increased for high-quality images
    MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # 50MB max upload
    
    def __init__(self, upload_folder: str, base_url: str, output_format: str = 'PNG'):
        """
        Initialize Image Service for AI Training Data Storage
        
        Args:
            upload_folder: Directory path to store uploaded images
            base_url: Base URL for accessing uploaded images (e.g., 'https://api.example.com/uploads')
            output_format: Output format - 'PNG' or 'WEBP_LOSSLESS'
        """
        self.upload_folder = Path(upload_folder)
        self.base_url = base_url.rstrip('/')
        self.output_format = output_format.upper()
        
        # Validate output format
        if self.output_format not in ['PNG', 'WEBP_LOSSLESS']:
            raise ValueError("output_format must be 'PNG' or 'WEBP_LOSSLESS'")
        
        # Create upload folder if it doesn't exist
        self.upload_folder.mkdir(parents=True, exist_ok=True)
    
    def _validate_file(self, file: FileStorage) -> None:
        """
        Validate uploaded file is a valid image
        
        Args:
            file: FileStorage object from Flask request
            
        Raises:
            ImageProcessingError: If file is invalid
        """
        if not file or not file.filename:
            raise ImageProcessingError("No file provided")
        
        # Check file extension
        filename = file.filename.lower()
        if not any(filename.endswith(f'.{ext}') for ext in self.ALLOWED_EXTENSIONS):
            raise ImageProcessingError(
                f"Invalid file extension. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"
            )
        
        # Check MIME type (flexible check - some clients don't send proper MIME)
        if file.content_type and file.content_type not in self.ALLOWED_MIME_TYPES:
            # Check if it's at least an image type
            if not file.content_type.startswith('image/'):
                raise ImageProcessingError(
                    f"Invalid file type. Expected image, got: {file.content_type}"
                )
    
    def _generate_unique_filename(self, extension: str = 'png') -> str:
        """
        Generate a unique random filename
        
        Args:
            extension: File extension (default: 'png' for lossless)
            
        Returns:
            Unique filename string
        """
        # Use UUID4 + secrets token for extra randomness
        unique_id = f"{uuid.uuid4().hex}_{secrets.token_hex(8)}"
        return f"{unique_id}.{extension}"
    
    def _resize_image(self, image: Image.Image) -> Image.Image:
        """
        Resize image ONLY if dimensions exceed MAX_DIMENSION
        Uses LANCZOS resampling to preserve maximum detail
        For AI training - only resize when absolutely necessary
        
        Args:
            image: PIL Image object
            
        Returns:
            Resized PIL Image object (or original if within limits)
        """
        width, height = image.size
        max_dim = max(width, height)
        
        # Only resize if image is larger than MAX_DIMENSION (2048px)
        if max_dim > self.MAX_DIMENSION:
            scale = self.MAX_DIMENSION / max_dim
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            # Use LANCZOS for highest quality downsampling
            # Preserves maximum detail for AI training
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return image
    
    def _prepare_for_save(self, image: Image.Image) -> Image.Image:
        """
        Prepare image for lossless storage
        Preserves all color modes including transparency (RGBA)
        NO automatic conversion - preserves original color space for AI training
        
        Args:
            image: PIL Image object
            
        Returns:
            Image ready for lossless save (preserves original mode)
        """
        # For lossless formats (PNG/WebP), preserve original color mode
        # No conversion needed - keep RGBA, RGB, L, etc. as-is
        # This preserves alpha channel and color information for AI training
        return image
    
    def _save_lossless(self, image: Image.Image, output_path: Path) -> int:
        """
        Save image in lossless format (PNG or WebP lossless)
        Preserves 100% of image data for AI training
        
        Args:
            image: PIL Image object to save
            output_path: Path to save image
            
        Returns:
            File size in bytes
        """
        if self.output_format == 'PNG':
            # PNG lossless with optimized compression
            # compress_level: 0-9 (6 is good balance)
            # Higher = smaller file but slower
            image.save(
                output_path,
                format='PNG',
                compress_level=self.PNG_COMPRESSION_LEVEL,
                optimize=False  # No lossy optimization
            )
        elif self.output_format == 'WEBP_LOSSLESS':
            # WebP lossless mode - better compression than PNG
            # lossless=True ensures NO quality loss
            image.save(
                output_path,
                format='WEBP',
                lossless=True,
                quality=100,  # Quality parameter ignored in lossless mode
                method=6  # Compression effort (0-6, higher = smaller but slower)
            )
        
        return output_path.stat().st_size
    
    def process_image(self, file: FileStorage) -> Tuple[str, dict]:
        """
        Main method to process uploaded image for AI Training Data Storage:
        1. Validate file
        2. Load and verify image (no data modification)
        3. Resize ONLY if exceeds 2048px (using LANCZOS)
        4. Save in lossless format (PNG or WebP lossless)
        5. Return public URL and metadata
        
        NO lossy compression - preserves 100% data integrity for AI training
        
        Args:
            file: FileStorage object from Flask request
            
        Returns:
            Tuple of (public_url, metadata_dict)
            
        Raises:
            ImageProcessingError: If processing fails
        """
        # Validate file
        self._validate_file(file)
        
        try:
            # Load image
            image = Image.open(file.stream)
            
            # Verify it's a valid image by trying to load it
            image.verify()
            
            # Reopen image (verify() closes the file)
            file.stream.seek(0)
            image = Image.open(file.stream)
            
            # Store original dimensions and metadata
            original_size = image.size
            original_format = image.format
            original_mode = image.mode
            
            # Process image - NO color space conversion, preserve original
            # Only resize if absolutely necessary (> 2048px)
            image = self._resize_image(image)
            image = self._prepare_for_save(image)  # Just returns image as-is
            
            # Generate unique filename with appropriate extension
            file_extension = 'png' if self.output_format == 'PNG' else 'webp'
            filename = self._generate_unique_filename(file_extension)
            output_path = self.upload_folder / filename
            
            # Save in lossless format
            file_size = self._save_lossless(image, output_path)
            
            # Generate public URL
            public_url = f"{self.base_url}/{filename}"
            
            # Prepare metadata
            metadata = {
                'filename': filename,
                'url': public_url,
                'size_bytes': file_size,
                'size_kb': round(file_size / 1024, 2),
                'size_mb': round(file_size / (1024 * 1024), 2),
                'dimensions': {
                    'width': image.size[0],
                    'height': image.size[1]
                },
                'original': {
                    'format': original_format,
                    'mode': original_mode,
                    'dimensions': {
                        'width': original_size[0],
                        'height': original_size[1]
                    }
                },
                'format': self.output_format,
                'lossless': True,
                'resized': original_size != image.size
            }
            
            return public_url, metadata
            
        except Exception as e:
            raise ImageProcessingError(f"Failed to process image: {str(e)}")
    
    def delete_image(self, filename: str) -> bool:
        """
        Delete an uploaded image file
        
        Args:
            filename: Name of file to delete
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            file_path = self.upload_folder / secure_filename(filename)
            if file_path.exists() and file_path.is_file():
                file_path.unlink()
                return True
            return False
        except Exception:
            return False
    
    def get_image_path(self, filename: str) -> Optional[Path]:
        """
        Get the full path to an uploaded image
        
        Args:
            filename: Name of the image file
            
        Returns:
            Path object if file exists, None otherwise
        """
        file_path = self.upload_folder / secure_filename(filename)
        return file_path if file_path.exists() else None


# Cloud storage adapter interface for future extensibility
class CloudStorageAdapter:
    """
    Abstract base class for cloud storage adapters
    Implement this interface for S3, Firebase, Google Cloud Storage, etc.
    """
    
    def upload(self, local_path: Path, remote_name: str) -> str:
        """Upload file to cloud storage and return public URL"""
        raise NotImplementedError
    
    def delete(self, remote_name: str) -> bool:
        """Delete file from cloud storage"""
        raise NotImplementedError
    
    def get_url(self, remote_name: str) -> str:
        """Get public URL for a file"""
        raise NotImplementedError


# Example S3 adapter implementation (commented out - uncomment when needed)
"""
import boto3
from botocore.exceptions import ClientError

class S3StorageAdapter(CloudStorageAdapter):
    def __init__(self, bucket_name: str, region: str, access_key: str, secret_key: str):
        self.bucket_name = bucket_name
        self.s3_client = boto3.client(
            's3',
            region_name=region,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
    
    def upload(self, local_path: Path, remote_name: str) -> str:
        try:
            self.s3_client.upload_file(
                str(local_path),
                self.bucket_name,
                remote_name,
                ExtraArgs={'ContentType': 'image/jpeg', 'ACL': 'public-read'}
            )
            return self.get_url(remote_name)
        except ClientError as e:
            raise ImageProcessingError(f"S3 upload failed: {str(e)}")
    
    def delete(self, remote_name: str) -> bool:
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=remote_name)
            return True
        except ClientError:
            return False
    
    def get_url(self, remote_name: str) -> str:
        return f"https://{self.bucket_name}.s3.amazonaws.com/{remote_name}"
"""
