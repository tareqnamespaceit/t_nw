# TubeScript AI - Deployment Guide

## 🚀 Production Deployment Setup

### 1. Environment Variables

Create a `.env` file in your project root:

```bash
# Django Settings
DJANGO_ENV=production
SECRET_KEY=your-super-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database (if using PostgreSQL)
DATABASE_URL=postgresql://username:password@localhost:5432/tubescript_ai

# YouTube Transcript API Proxy (UPDATED CREDENTIALS)
YOUTUBE_PROXY_ENABLED=True
YOUTUBE_PROXY_USERNAME=pclffufy
YOUTUBE_PROXY_PASSWORD=0tmsp6ud1whi
YOUTUBE_PROXY_HOST=142.111.48.253
YOUTUBE_PROXY_PORT=7030

# Gemini AI (Optional)
GEMINI_API_KEY=your-gemini-api-key-here
```

### 2. Update Settings for Production

In `tubescript_ai/settings.py`, add environment-based configuration:

```python
import os
from dotenv import load_dotenv

load_dotenv()

# Production settings
if os.environ.get('DJANGO_ENV') == 'production':
    DEBUG = False
    ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')
    
    # Enable proxy for production
    YOUTUBE_PROXY_CONFIG['enabled'] = True
    
    # Set Gemini API key
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    
    # Database configuration for production
    import dj_database_url
    DATABASES['default'] = dj_database_url.parse(os.environ.get('DATABASE_URL'))
```

### 3. Install Production Dependencies

```bash
pip install gunicorn psycopg2-binary dj-database-url python-dotenv
```

### 4. Proxy Configuration Benefits

The integrated proxy system provides:

- **IP Rotation**: Prevents rate limiting and IP blocking
- **Geographic Distribution**: Uses US and German proxy servers
- **Reliability**: Ensures consistent transcript extraction
- **Scalability**: Handles high-volume requests without blocking

### 5. Server Deployment Commands

```bash
# Collect static files
python manage.py collectstatic --noinput

# Run database migrations
python manage.py migrate

# Start production server
gunicorn tubescript_ai.wsgi:application --bind 0.0.0.0:8000
```

### 6. Nginx Configuration (Optional)

```nginx
server {
    listen 80;
    server_name youtubesummarypro.com www.youtubesummarypro.com;
    
    location /static/ {
        alias /websites/t_nw/staticfiles/;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### 7. Docker Deployment (Alternative)

Create `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["gunicorn", "tubescript_ai.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### 8. Security Considerations

- Keep proxy credentials secure
- Use environment variables for sensitive data
- Enable HTTPS in production
- Set proper CORS headers if needed
- Monitor API usage and costs

### 9. Monitoring & Logging

- Monitor transcript generation success rates
- Log proxy usage and performance
- Track API response times
- Set up alerts for failures

### 10. Scaling Tips

- Use Redis for caching frequent transcripts
- Implement background task processing with Celery
- Consider CDN for static files
- Monitor server resources and scale accordingly

## 🔧 Troubleshooting

### Common Issues:

1. **Proxy Connection Errors**: Check proxy credentials and network connectivity
2. **Rate Limiting**: Ensure proxy is enabled and working correctly
3. **Memory Issues**: Monitor memory usage during large transcript processing
4. **Database Locks**: Use connection pooling for high-traffic scenarios

### Performance Optimization:

- Cache frequently requested transcripts
- Implement pagination for large transcript lists
- Use database indexing for video_id lookups
- Optimize summary generation algorithms

## 📊 Production Checklist

- [ ] Environment variables configured
- [ ] Proxy credentials tested
- [ ] Database migrations applied
- [ ] Static files collected
- [ ] SSL certificate installed
- [ ] Monitoring setup
- [ ] Backup strategy implemented
- [ ] Error logging configured
- [ ] Performance testing completed
- [ ] Security audit performed

Your TubeScript AI application is now ready for production deployment with robust proxy support and enhanced reliability!
