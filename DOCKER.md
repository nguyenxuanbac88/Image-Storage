# Docker Deployment

## Build Image

```bash
docker build -t ai-image-storage:latest .
```

## Run Container

### Basic
```bash
docker run -d \
  --name ai-image-storage \
  -p 5000:5000 \
  -v $(pwd)/uploads:/app/uploads \
  ai-image-storage:latest
```

### With Environment Variables
```bash
docker run -d \
  --name ai-image-storage \
  -p 5000:5000 \
  -v $(pwd)/uploads:/app/uploads \
  -e IMAGE_OUTPUT_FORMAT=WEBP_LOSSLESS \
  -e IMAGE_MAX_DIMENSION=2048 \
  -e BASE_URL=https://yourdomain.com/uploads \
  ai-image-storage:latest
```

### Using Docker Compose
```bash
docker-compose up -d
```

## Management

```bash
# View logs
docker logs ai-image-storage

# Stop
docker stop ai-image-storage

# Restart
docker restart ai-image-storage

# Remove
docker rm -f ai-image-storage

# Shell access
docker exec -it ai-image-storage /bin/bash
```

## Health Check
```bash
curl http://localhost:5000/api/health
```

## Production Notes

- Change `BASE_URL` in environment
- Use volume mount for persistent storage: `-v /path/on/host:/app/uploads`
- Recommended: Put behind nginx reverse proxy
- Monitor disk space in uploads volume
