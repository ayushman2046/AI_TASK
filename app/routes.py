"""
Application Routes with MongoDB and Job Email Agent
"""
from flask import Blueprint, jsonify, request, current_app
from app.models import UserModel, ItemModel, serialize_doc
from app.agents import JobEmailAgent
from app.utils import JobURLExtractor, ResumeExtractor, is_valid_pdf, is_valid_url, EmailTemplate
from bson import ObjectId
from bson.errors import InvalidId
from werkzeug.utils import secure_filename
import os

# Create blueprint
main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Home route - welcome page with API information"""
    return jsonify({
        'message': 'Welcome to Flask API with MongoDB and AI Agent',
        'status': 'success',
        'database': 'MongoDB',
        'endpoints': {
            'home': '/',
            'health': '/health',
            'database_info': '/api/db-info',
            'users': {
                'list': 'GET /api/users',
                'create': 'POST /api/users',
                'get': 'GET /api/users/<id>',
                'delete': 'DELETE /api/users/<id>'
            },
            'items': {
                'list': 'GET /api/items',
                'create': 'POST /api/items',
                'get': 'GET /api/items/<id>',
                'delete': 'DELETE /api/items/<id>'
            },
            'ai_agent': {
                'generate_job_email_text': 'POST /api/agent/generate-job-email (with text)',
                'generate_job_email_files': 'POST /api/agent/generate-job-email-from-files (with URL & PDF)'
            }
        }
    })


@main_bp.route('/health')
def health():
    """Health check endpoint with database connection status"""
    try:
        current_app.db.command('ping')
        return jsonify({
            'status': 'healthy',
            'service': 'Flask API with AI Agent',
            'database': 'MongoDB',
            'db_connected': True
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'service': 'Flask API',
            'database': 'MongoDB',
            'db_connected': False,
            'error': str(e)
        }), 500


@main_bp.route('/api/db-info')
def db_info():
    """Get database information"""
    try:
        collections = current_app.db.list_collection_names()
        
        info = {
            'database_name': current_app.db.name,
            'collections': collections,
            'stats': {}
        }
        
        for collection in collections:
            info['stats'][collection] = current_app.db.get_collection(collection).count_documents({})
        
        return jsonify(info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# AI AGENT ROUTES - Job Email Generation
# ============================================================================

@main_bp.route('/api/agent/generate-job-email', methods=['POST'])
def generate_job_email():
    """
    Generate personalized job application email using LangGraph agent (TEXT INPUT)
    
    Request Body:
    {
        "job_post": "job posting text",
        "resume": "your resume text",
        "model_provider": "openai" or "anthropic" (optional, default: openai)
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        job_post = data.get('job_post')
        resume = data.get('resume')
        model_provider = data.get('model_provider', 'openai')
        
        if not job_post:
            return jsonify({'error': 'job_post is required'}), 400
        
        if not resume:
            return jsonify({'error': 'resume is required'}), 400
        
        if model_provider not in ['openai', 'anthropic']:
            return jsonify({'error': 'model_provider must be "openai" or "anthropic"'}), 400
        
        # Initialize and run the agent
        agent = JobEmailAgent(model_provider=model_provider)
        result = agent.run(job_post, resume)
        
        if result.get('error'):
            return jsonify({
                'success': False,
                'error': result['error'],
                'partial_result': result
            }), 500
        
        # Format email with HTML template
        formatted_email = EmailTemplate.format_email(result['email'])
        
        return jsonify({
            'success': True,
            'company_name': result['company_name'],
            'job_title': result['job_title'],
            'extracted_keywords': result['extracted_keywords'],
            'matched_skills': result['matched_skills'],
            'email': {
                'subject': formatted_email['subject'],
                'plain_text': formatted_email['plain_text'],
                'html': formatted_email['html'],
                'preview': formatted_email['preview']
            }
        })
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'hint': 'Make sure OPENAI_API_KEY or ANTHROPIC_API_KEY is set in your .env file'
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Unexpected error: {str(e)}'
        }), 500


@main_bp.route('/api/agent/generate-job-email-from-files', methods=['POST'])
def generate_job_email_from_files():
    """
    Generate personalized job application email from JOB URL and RESUME PDF
    
    Form Data:
    - job_url: URL of the job posting
    - resume: PDF file (supports OCR for scanned PDFs)
    - model_provider: "openai" or "anthropic" (optional, default: openai)
    
    Returns:
    {
        "success": true,
        "company_name": "...",
        "job_title": "...",
        "extracted_keywords": [...],
        "matched_skills": [...],
        "email": "...",
        "job_extraction": {...},
        "resume_extraction": {...}
    }
    """
    try:
        # Get form data
        job_url = request.form.get('job_url')
        model_provider = request.form.get('model_provider', 'openai')
        
        # Get uploaded file
        if 'resume' not in request.files:
            return jsonify({'error': 'Resume PDF file is required'}), 400
        
        resume_file = request.files['resume']
        
        if not job_url:
            return jsonify({'error': 'job_url is required'}), 400
        
        # Validate URL
        if not is_valid_url(job_url):
            return jsonify({'error': 'Invalid job URL format'}), 400
        
        # Validate PDF file
        if resume_file.filename == '':
            return jsonify({'error': 'No resume file selected'}), 400
        
        if not is_valid_pdf(resume_file):
            return jsonify({'error': 'Resume must be a PDF file'}), 400
        
        if model_provider not in ['openai', 'anthropic']:
            return jsonify({'error': 'model_provider must be "openai" or "anthropic"'}), 400
        
        # Extract job posting from URL
        print(f"📄 Extracting job posting from URL: {job_url}")
        job_extraction = JobURLExtractor.extract_from_url(job_url)
        
        if not job_extraction['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to extract job posting from URL',
                'details': job_extraction.get('error')
            }), 400
        
        job_post_text = job_extraction['text']
        
        if len(job_post_text.strip()) < 50:
            return jsonify({
                'success': False,
                'error': 'Extracted job posting text is too short. The URL might not contain a valid job posting.',
                'extracted_text_length': len(job_post_text)
            }), 400
        
        # Extract resume from PDF
        print(f"📄 Extracting text from resume PDF: {resume_file.filename}")
        resume_extraction = ResumeExtractor.extract_from_pdf(resume_file)
        
        if not resume_extraction['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to extract text from resume PDF',
                'details': resume_extraction.get('error')
            }), 400
        
        resume_text = resume_extraction['text']
        
        if len(resume_text.strip()) < 50:
            return jsonify({
                'success': False,
                'error': 'Extracted resume text is too short. Make sure the PDF is readable.',
                'extracted_text_length': len(resume_text)
            }), 400
        
        # Generate email using AI agent
        print(f"🤖 Generating personalized email with {model_provider}...")
        agent = JobEmailAgent(model_provider=model_provider)
        result = agent.run(job_post_text, resume_text)
        
        if result.get('error'):
            return jsonify({
                'success': False,
                'error': result['error'],
                'partial_result': result,
                'job_extraction': job_extraction,
                'resume_extraction': {'success': True, 'word_count': resume_extraction['word_count']}
            }), 500
        
        # Format email with HTML template
        formatted_email = EmailTemplate.format_email(result['email'])
        
        return jsonify({
            'success': True,
            'company_name': result['company_name'],
            'job_title': result['job_title'],
            'extracted_keywords': result['extracted_keywords'],
            'matched_skills': result['matched_skills'],
            'email': {
                'subject': formatted_email['subject'],
                'plain_text': formatted_email['plain_text'],
                'html': formatted_email['html'],
                'preview': formatted_email['preview']
            },
            'job_extraction': {
                'url': job_url,
                'word_count': job_extraction['word_count'],
                'title': job_extraction.get('title'),
                'company': job_extraction.get('company')
            },
            'resume_extraction': {
                'filename': secure_filename(resume_file.filename),
                'word_count': resume_extraction['word_count']
            }
        })
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'hint': 'Make sure OPENAI_API_KEY or ANTHROPIC_API_KEY is set in your .env file'
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Unexpected error: {str(e)}'
        }), 500


# ============================================================================
# USER ROUTES
# ============================================================================

@main_bp.route('/api/users', methods=['GET', 'POST'])
def users():
    """Users endpoint - GET all users or POST to create new user"""
    users_collection = current_app.db.get_collection(UserModel.collection_name)
    
    if request.method == 'GET':
        try:
            users = list(users_collection.find())
            users = [serialize_doc(user) for user in users]
            
            return jsonify({
                'users': users,
                'count': len(users)
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            is_valid, error_msg = UserModel.validate(data)
            if not is_valid:
                return jsonify({'error': error_msg}), 400
            
            if users_collection.find_one({'username': data['username']}):
                return jsonify({'error': 'Username already exists'}), 400
            
            if users_collection.find_one({'email': data['email']}):
                return jsonify({'error': 'Email already exists'}), 400
            
            user_doc = UserModel.create(data['username'], data['email'])
            result = users_collection.insert_one(user_doc)
            user_doc['_id'] = result.inserted_id
            
            return jsonify({
                'message': 'User created successfully',
                'user': serialize_doc(user_doc)
            }), 201
        except Exception as e:
            return jsonify({'error': str(e)}), 400


@main_bp.route('/api/users/<user_id>', methods=['GET', 'DELETE'])
def user_by_id(user_id):
    """Get or delete a specific user by ID"""
    users_collection = current_app.db.get_collection(UserModel.collection_name)
    
    try:
        object_id = ObjectId(user_id)
    except InvalidId:
        return jsonify({'error': 'Invalid user ID format'}), 400
    
    if request.method == 'GET':
        user = users_collection.find_one({'_id': object_id})
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'user': serialize_doc(user)})
    
    elif request.method == 'DELETE':
        result = users_collection.delete_one({'_id': object_id})
        if result.deleted_count == 0:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'message': 'User deleted successfully',
            'user_id': user_id
        })


# ============================================================================
# ITEM ROUTES
# ============================================================================

@main_bp.route('/api/items', methods=['GET', 'POST'])
def items():
    """Items endpoint - GET all items or POST to create new item"""
    items_collection = current_app.db.get_collection(ItemModel.collection_name)
    
    if request.method == 'GET':
        try:
            items = list(items_collection.find())
            items = [serialize_doc(item) for item in items]
            
            return jsonify({
                'items': items,
                'count': len(items)
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            is_valid, error_msg = ItemModel.validate(data)
            if not is_valid:
                return jsonify({'error': error_msg}), 400
            
            item_doc = ItemModel.create(
                data['name'],
                data.get('description', '')
            )
            
            result = items_collection.insert_one(item_doc)
            item_doc['_id'] = result.inserted_id
            
            return jsonify({
                'message': 'Item created successfully',
                'item': serialize_doc(item_doc)
            }), 201
        except Exception as e:
            return jsonify({'error': str(e)}), 400


@main_bp.route('/api/items/<item_id>', methods=['GET', 'DELETE'])
def item_by_id(item_id):
    """Get or delete a specific item by ID"""
    items_collection = current_app.db.get_collection(ItemModel.collection_name)
    
    try:
        object_id = ObjectId(item_id)
    except InvalidId:
        return jsonify({'error': 'Invalid item ID format'}), 400
    
    if request.method == 'GET':
        item = items_collection.find_one({'_id': object_id})
        if not item:
            return jsonify({'error': 'Item not found'}), 404
        
        return jsonify({'item': serialize_doc(item)})
    
    elif request.method == 'DELETE':
        result = items_collection.delete_one({'_id': object_id})
        if result.deleted_count == 0:
            return jsonify({'error': 'Item not found'}), 404
        
        return jsonify({
            'message': 'Item deleted successfully',
            'item_id': item_id
        })
