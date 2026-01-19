# Simple-TTS Web Application

A Flask-based web application for generating listening comprehension exam audio from DOCX files.

## Features

- 🎧 **Web Interface** - Easy-to-use drag-and-drop file upload
- 🔑 **User API Keys** - Users provide their own API keys (no server-side keys needed)
- 🤖 **AI-Powered** - Intelligent document analysis with DeepSeek
- 🎵 **Natural Voices** - Multiple voice options (Ethan, Cherry, Serena)
- ⏱️ **Perfect Timing** - Proper pause structure (5s/10s section boundaries)
- 🔁 **Repetition Support** - Auto-detects "twice" instructions
- 📦 **MP3 Output** - Pure Python audio processing (no ffmpeg)

## Quick Start (Local Development)

### Prerequisites

- Python 3.10+
- Users need their own API Keys:
  - **DeepSeek API Key** - Get yours at [platform.deepseek.com/api_keys](https://platform.deepseek.com/api_keys)
  - **Qwen TTS API Key (DashScope)** - Get yours at [Alibaba Cloud DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/activate-dashscope-and-create-an-api-key)

### Installation

```bash
# Clone repository
git clone https://github.com/Claude216/Simple-TTS.git
cd Simple-TTS

# Install dependencies
pip install -r requirements.txt

# Run the web app
bash start_webapp.sh
# Or: python web/webapp.py
```

Visit `http://localhost:5000` in your browser.

### Using the Web Interface

1. Open http://localhost:5000
2. **Enter API Keys:**
   - Paste your DeepSeek API key (click the link to get one if needed)
   - Paste your Qwen TTS API key (click the link to get one if needed)
3. **Upload Document:**
   - Click "Choose File" or drag-and-drop a DOCX file
   - Click "Generate Audio"
4. **Download:**
   - Wait for processing (2-5 minutes)
   - Download the generated MP3 file

> **Note:** The web app does not store API keys on the server. You need to provide them each time you use the service.

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Using Docker directly

```bash
# Build image
docker build -t simple-tts .

# Run container
docker run -d \
  -p 5000:5000 \
  -e DEEPSEEK_API_KEY=your_key \
  -e QWEN3TTS_API_KEY_CN=your_key \
  --name simple-tts \
  simple-tts

# View logs
docker logs -f simple-tts
```

## Cloud Deployment

### AWS Elastic Beanstalk

1. Install EB CLI:
```bash
pip install awsebcli
```

2. Initialize EB application:
```bash
eb init -p python-3.10 simple-tts-app
```

3. Create environment variables:
```bash
eb setenv DEEPSEEK_API_KEY=your_key QWEN3TTS_API_KEY_CN=your_key SECRET_KEY=your_secret
```

4. Deploy:
```bash
eb create simple-tts-env
eb deploy
```

5. Open application:
```bash
eb open
```

### Google Cloud Run

1. Build and push to Google Container Registry:
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/simple-tts
```

2. Deploy to Cloud Run:
```bash
gcloud run deploy simple-tts \
  --image gcr.io/PROJECT_ID/simple-tts \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars DEEPSEEK_API_KEY=your_key,QWEN3TTS_API_KEY_CN=your_key \
  --memory 2Gi \
  --timeout 600
```

### Azure App Service

1. Create App Service:
```bash
az webapp create \
  --resource-group myResourceGroup \
  --plan myAppServicePlan \
  --name simple-tts \
  --runtime "PYTHON:3.10"
```

2. Configure environment variables:
```bash
az webapp config appsettings set \
  --resource-group myResourceGroup \
  --name simple-tts \
  --settings DEEPSEEK_API_KEY=your_key QWEN3TTS_API_KEY_CN=your_key
```

3. Deploy:
```bash
az webapp up --name simple-tts --resource-group myResourceGroup
```

### Heroku

1. Create Heroku app:
```bash
heroku create simple-tts-app
```

2. Set environment variables:
```bash
heroku config:set DEEPSEEK_API_KEY=your_key
heroku config:set QWEN3TTS_API_KEY_CN=your_key
heroku config:set SECRET_KEY=your_secret
```

3. Deploy:
```bash
git push heroku main
```

4. Open app:
```bash
heroku open
```

### DigitalOcean App Platform

1. Create `app.yaml`:
```yaml
name: simple-tts
services:
- name: web
  github:
    repo: Claude216/Simple-TTS
    branch: main
  run_command: gunicorn --bind 0.0.0.0:8080 webapp:app
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-s
  envs:
  - key: DEEPSEEK_API_KEY
    value: your_key
  - key: QWEN3TTS_API_KEY_CN
    value: your_key
```

2. Deploy via DigitalOcean dashboard or CLI

## API Endpoints

### Upload Document
```bash
POST /api/upload
Content-Type: multipart/form-data

Response:
{
  "job_id": "uuid",
  "message": "File uploaded successfully",
  "status": "queued"
}
```

### Check Status
```bash
GET /api/status/<job_id>

Response:
{
  "job_id": "uuid",
  "filename": "exam.docx",
  "status": "completed",
  "progress": "Audio generation completed!",
  "file_size": "2.34 MB",
  "download_url": "/api/download/uuid"
}
```

### Download Audio
```bash
GET /api/download/<job_id>

Response: MP3 file download
```

### List Jobs
```bash
GET /api/jobs

Response:
{
  "jobs": [
    {
      "job_id": "uuid",
      "filename": "exam.docx",
      "status": "completed",
      "created_at": "2026-01-16T...",
      "completed_at": "2026-01-16T...",
      "file_size": "2.34 MB"
    }
  ]
}
```

### Health Check
```bash
GET /api/health

Response:
{
  "status": "healthy",
  "timestamp": "2026-01-16T...",
  "version": "2.0"
}
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DEEPSEEK_API_KEY` | Yes | DeepSeek AI API key for document analysis |
| `QWEN3TTS_API_KEY_CN` | Yes | Qwen TTS API key (CN endpoint) |
| `SECRET_KEY` | No | Flask secret key (auto-generated in dev) |
| `PORT` | No | Server port (default: 5000) |
| `FLASK_ENV` | No | Environment (development/production) |

## Architecture

```
Simple-TTS/
├── webapp.py              # Flask application
├── templates/
│   └── index.html        # Web UI
├── demo/                 # Core pipeline
│   ├── pipeline.py       # Main orchestrator
│   ├── extractor.py      # DOCX extraction
│   ├── prescanner.py     # AI analysis
│   ├── tts_generator.py  # TTS generation
│   ├── audio_processor.py # Audio merging
│   └── config.json       # Configuration
├── Dockerfile            # Container definition
├── docker-compose.yml    # Docker Compose config
└── requirements.txt      # Python dependencies
```

## Performance Notes

- File size limit: 16MB
- Processing time: ~2-5 minutes for typical exam (depends on content length)
- Memory usage: ~500MB-1GB during processing
- Concurrent jobs: Supported (threads)

## Production Recommendations

1. **Job Storage**: Replace in-memory `jobs` dict with Redis or database
2. **File Storage**: Use S3/GCS/Azure Blob for uploads/outputs
3. **Background Workers**: Use Celery with Redis/RabbitMQ for job queue
4. **Monitoring**: Add logging to CloudWatch/Stackdriver
5. **Rate Limiting**: Add Flask-Limiter to prevent abuse
6. **Authentication**: Add user authentication if needed
7. **HTTPS**: Use SSL/TLS in production (handled by cloud providers)

## Troubleshooting

### TTS API Errors
- Verify `QWEN3TTS_API_KEY_CN` is valid
- Check API endpoint: `https://dashscope.aliyuncs.com/api/v1`
- Ensure using CN endpoint (not US)

### Empty Content Errors
- Pipeline automatically skips TTS for separator tasks
- Check prescanner output for proper task structure

### Memory Issues
- Increase container memory (min 1GB recommended)
- For very long documents, consider chunking

### Timeout Issues
- Increase timeout in gunicorn/cloud provider settings
- Default timeout: 300s (5 minutes)

## Support

For issues or questions, please open an issue on GitHub.

## License

MIT License
