"""
Flask Web Application for Simple-TTS Pipeline
Provides a web interface for uploading DOCX files and generating listening exam audio
Uses the enhanced pipeline from demo/ directory
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import threading
import uuid
from dotenv import load_dotenv

# Import pipeline components from demo
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'demo'))
from pipeline import TTSPipeline

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'web_uploads'
app.config['OUTPUT_FOLDER'] = 'web_outputs'
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Store job status in memory (use Redis/database in production)
jobs = {}

ALLOWED_EXTENSIONS = {'docx'}


def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def process_document_task(job_id, docx_path, output_dir, deepseek_key=None, qwen_key=None, custom_prompt=None):
    """Background task to process document"""
    try:
        jobs[job_id]['status'] = 'processing'
        jobs[job_id]['progress'] = 'Initializing pipeline...'
        logger.info(f"Job {job_id}: Initializing pipeline")
        
        # Initialize pipeline with config from demo and user-provided API keys
        config_path = os.path.join('demo', 'config.json')
        pipeline = TTSPipeline(
            config_path=config_path,
            deepseek_api_key=deepseek_key,
            dashscope_api_key=qwen_key
        )
        
        jobs[job_id]['progress'] = 'Extracting document content...'
        logger.info(f"Job {job_id}: Starting document processing")
        
        if custom_prompt:
            logger.info(f"Job {job_id}: Using custom prompt: {custom_prompt}")
        
        # Process document with custom prompt
        final_output = pipeline.process_document(docx_path, output_dir, custom_prompt=custom_prompt)
        
        # Get file info
        file_size = os.path.getsize(final_output) / (1024 * 1024)  # MB
        
        jobs[job_id]['status'] = 'completed'
        jobs[job_id]['progress'] = 'Audio generation completed!'
        jobs[job_id]['output_file'] = final_output
        jobs[job_id]['file_size'] = f"{file_size:.2f} MB"
        jobs[job_id]['completed_at'] = datetime.now().isoformat()
        
        logger.info(f"Job {job_id} completed successfully. Output: {final_output} ({file_size:.2f} MB)")
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {e}", exc_info=True)
        jobs[job_id]['status'] = 'failed'
        jobs[job_id]['error'] = str(e)
        jobs[job_id]['completed_at'] = datetime.now().isoformat()


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload and start processing"""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only .docx files are allowed'}), 400
        
        # Get API keys from form data
        deepseek_key = request.form.get('deepseek_key', '').strip()
        qwen_key = request.form.get('qwen_key', '').strip()
        custom_prompt = request.form.get('custom_prompt', '').strip()
        
        # Validate API keys
        if not deepseek_key:
            return jsonify({'error': 'DeepSeek API key is required'}), 400
        if not qwen_key:
            return jsonify({'error': 'Qwen TTS API key is required'}), 400
        
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        upload_filename = f"{timestamp}_{job_id[:8]}_{filename}"
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], upload_filename)
        file.save(upload_path)
        
        # Create output directory for this job
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], job_id)
        os.makedirs(output_dir, exist_ok=True)
        
        # Initialize job status
        jobs[job_id] = {
            'id': job_id,
            'filename': filename,
            'status': 'queued',
            'progress': 'Queued for processing',
            'created_at': datetime.now().isoformat(),
            'upload_path': upload_path,
            'output_dir': output_dir
        }
        
        # Start background processing with API keys and custom prompt
        thread = threading.Thread(
            target=process_document_task,
            args=(job_id, upload_path, output_dir, deepseek_key, qwen_key, custom_prompt)
        )
        thread.daemon = True
        thread.start()
        
        logger.info(f"Started job {job_id} for file {filename}")
        
        return jsonify({
            'job_id': job_id,
            'message': 'File uploaded successfully. Processing started.',
            'status': 'queued'
        }), 202
        
    except Exception as e:
        logger.error(f"Upload error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/status/<job_id>')
def job_status(job_id):
    """Get job status"""
    if job_id not in jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = jobs[job_id]
    
    response = {
        'job_id': job['id'],
        'filename': job['filename'],
        'status': job['status'],
        'progress': job['progress'],
        'created_at': job['created_at']
    }
    
    if job['status'] == 'completed':
        response['file_size'] = job.get('file_size')
        response['completed_at'] = job.get('completed_at')
        response['download_url'] = f"/api/download/{job_id}"
    elif job['status'] == 'failed':
        response['error'] = job.get('error')
        response['completed_at'] = job.get('completed_at')
    
    return jsonify(response)


@app.route('/api/download/<job_id>')
def download_file(job_id):
    """Download generated audio file"""
    if job_id not in jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = jobs[job_id]
    
    if job['status'] != 'completed':
        return jsonify({'error': 'Job not completed yet'}), 400
    
    output_file = job['output_file']
    
    if not os.path.exists(output_file):
        return jsonify({'error': 'Output file not found'}), 404
    
    return send_file(
        output_file,
        as_attachment=True,
        download_name=f"{Path(job['filename']).stem}_listening_audio.mp3",
        mimetype='audio/mpeg'
    )


@app.route('/api/jobs')
def list_jobs():
    """List all jobs"""
    job_list = []
    for job_id, job in jobs.items():
        job_info = {
            'job_id': job_id,
            'filename': job['filename'],
            'status': job['status'],
            'created_at': job['created_at']
        }
        if job['status'] == 'completed':
            job_info['completed_at'] = job.get('completed_at')
            job_info['file_size'] = job.get('file_size')
        job_list.append(job_info)
    
    # Sort by created_at descending
    job_list.sort(key=lambda x: x['created_at'], reverse=True)
    
    return jsonify({'jobs': job_list})


@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0'
    })


if __name__ == '__main__':
    # Development server
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    logger.info(f"Starting Simple-TTS Web App on port {port}")
    logger.info(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
    logger.info(f"Output folder: {app.config['OUTPUT_FOLDER']}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
