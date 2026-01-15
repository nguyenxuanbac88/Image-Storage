"""
Flask API for Image Upload & Lossless Storage
Production-ready backend for AI Training Data Storage
Prioritizes data integrity over file size
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge
import os
from pathlib import Path

from image_service import ImageService, ImageProcessingError
from config import Config


# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS for API access
CORS(app, resources={
    r"/api/*": {
        "origins": "*",  # In production, specify your allowed domains
        "methods": ["GET", "POST", "DELETE"],
        "allow_headers": ["Content-Type"]
    }
})

# Initialize Image Service with lossless storage
image_service = ImageService(
    upload_folder=app.config['UPLOAD_FOLDER'],
    base_url=app.config['BASE_URL'],
    output_format=app.config.get('IMAGE_OUTPUT_FORMAT', 'PNG')
)


@app.errorhandler(413)
@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    """Handle file size limit exceeded"""
    return jsonify({
        'success': False,
        'error': 'File too large',
        'message': f"File size exceeds maximum allowed size of {app.config['MAX_CONTENT_LENGTH'] // (1024*1024)}MB. High-resolution images accepted for AI training."
    }), 413


@app.errorhandler(500)
def handle_internal_error(e):
    """Handle internal server errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    
    Returns:
        JSON response with service status
    """
    return jsonify({
        'success': True,
        'service': 'AI Training Image Storage API',
        'status': 'healthy',
        'version': '2.0.0',
        'storage_format': app.config.get('IMAGE_OUTPUT_FORMAT', 'PNG'),
        'lossless': True
    }), 200


@app.route('/api/upload', methods=['POST'])
def upload_image():
    """
    Upload and store image in lossless format for AI training
    
    Expected request:
        - Method: POST
        - Content-Type: multipart/form-data
        - Field name: 'image' or 'file'
    
    Returns:
        JSON response with image URL and metadata
        
    Example response:
    {
        "success": true,
        "message": "Image stored successfully in lossless format",
        "data": {
            "url": "https://api.example.com/uploads/abc123.png",
            "filename": "abc123.png",
            "size_kb": 2456.78,
            "size_mb": 2.40,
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
    """
    try:
        # Check if file is in request
        if 'image' not in request.files and 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided',
                'message': 'Please upload a file with field name "image" or "file"'
            }), 400
        
        # Get file from request (try both common field names)
        file = request.files.get('image') or request.files.get('file')
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'Empty filename',
                'message': 'Please select a valid file'
            }), 400
        
        # Process image in lossless format
        public_url, metadata = image_service.process_image(file)
        
        # Return success response
        return jsonify({
            'success': True,
            'message': 'Image stored successfully in lossless format for AI training',
            'data': {
                'url': metadata['url'],
                'filename': metadata['filename'],
                'size_kb': metadata['size_kb'],
                'size_mb': metadata['size_mb'],
                'size_bytes': metadata['size_bytes'],
                'dimensions': metadata['dimensions'],
                'format': metadata['format'],
                'lossless': metadata['lossless'],
                'resized': metadata['resized'],
                'original': metadata['original']
            }
        }), 201
        
    except ImageProcessingError as e:
        return jsonify({
            'success': False,
            'error': 'Image processing failed',
            'message': str(e)
        }), 400
        
    except Exception as e:
        app.logger.error(f"Unexpected error during upload: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Upload failed',
            'message': 'An unexpected error occurred while processing your image'
        }), 500


@app.route('/api/images/<filename>', methods=['GET'])
def get_image(filename):
    """
    Serve uploaded image
    
    Args:
        filename: Name of the image file
        
    Returns:
        Image file
    """
    try:
        # Determine MIME type from file extension
        if filename.lower().endswith('.png'):
            mimetype = 'image/png'
        elif filename.lower().endswith('.webp'):
            mimetype = 'image/webp'
        elif filename.lower().endswith(('.jpg', '.jpeg')):
            mimetype = 'image/jpeg'
        else:
            mimetype = 'application/octet-stream'
            
        return send_from_directory(
            app.config['UPLOAD_FOLDER'],
            filename,
            mimetype=mimetype
        )
    except FileNotFoundError:
        return jsonify({
            'success': False,
            'error': 'Image not found',
            'message': f'Image "{filename}" does not exist'
        }), 404


@app.route('/api/images/<filename>', methods=['DELETE'])
def delete_image(filename):
    """
    Delete an uploaded image
    
    Args:
        filename: Name of the image file to delete
        
    Returns:
        JSON response confirming deletion
    """
    try:
        success = image_service.delete_image(filename)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Image "{filename}" deleted successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Image not found',
                'message': f'Image "{filename}" does not exist or could not be deleted'
            }), 404
            
    except Exception as e:
        app.logger.error(f"Error deleting image: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Deletion failed',
            'message': 'An error occurred while deleting the image'
        }), 500


@app.route('/api/upload/batch', methods=['POST'])
def upload_batch():
    """
    Upload multiple images at once
    
    Expected request:
        - Method: POST
        - Content-Type: multipart/form-data
        - Field name: 'images[]' (multiple files)
    
    Returns:
        JSON response with array of upload results
    """
    try:
        # Check if files are in request
        if 'images' not in request.files:
            files = request.files.getlist('images[]')
            if not files:
                return jsonify({
                    'success': False,
                    'error': 'No files provided',
                    'message': 'Please upload files with field name "images" or "images[]"'
                }), 400
        else:
            files = request.files.getlist('images')
        
        # Process each image
        results = []
        errors = []
        
        for idx, file in enumerate(files):
            try:
                if file.filename == '':
                    errors.append({
                        'index': idx,
                        'error': 'Empty filename'
                    })
                    continue
                
                public_url, metadata = image_service.process_image(file)
                results.append({
                    'success': True,
                    'index': idx,
                    'url': metadata['url'],
                    'filename': metadata['filename'],
                    'size_kb': metadata['size_kb']
                })
                
            except ImageProcessingError as e:
                errors.append({
                    'index': idx,
                    'filename': file.filename,
                    'error': str(e)
                })
        
        # Return batch results
        return jsonify({
            'success': len(results) > 0,
            'message': f'Processed {len(results)} of {len(files)} images',
            'data': {
                'uploaded': results,
                'failed': errors,
                'total': len(files),
                'successful': len(results),
                'failed_count': len(errors)
            }
        }), 201 if len(results) > 0 else 400
        
    except Exception as e:
        app.logger.error(f"Unexpected error during batch upload: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Batch upload failed',
            'message': 'An unexpected error occurred while processing images'
        }), 500


# Route to serve static uploads (alternative to nginx/CDN in development)
@app.route('/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded files (for development only - use CDN/nginx in production)"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


if __name__ == '__main__':
    # Create uploads directory if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Run development server
    app.run(
        host=app.config.get('HOST', '0.0.0.0'),
        port=app.config.get('PORT', 5000),
        debug=app.config.get('DEBUG', True)
    )
