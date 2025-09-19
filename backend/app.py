from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import json
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
import joblib
import os
import bcrypt
import jwt
from datetime import datetime, timedelta
from functools import wraps
import re
from dotenv import load_dotenv
from apifreellm_helper import (
    apifreellm_client,
    generate_career_explanation,
    generate_qa_response,
    generate_dynamic_suggestions,
    generate_career_predictions,
    generate_fallback_qa_response,
    generate_fallback_suggestions
)

load_dotenv()

app = Flask(__name__)
CORS(app, origins=[os.getenv('FRONTEND_URL', 'http://localhost:3000')])

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600))

# Configure ApiFreeLLM API
# Test ApiFreeLLM availability
try:
    test_response = apifreellm_client.chat("Hello")
    # print("✅ ApiFreeLLM API configured successfully - Free AI service ready")
    ai_available = True
except Exception as e:
    print(f"⚠️ ApiFreeLLM API test failed: {str(e)}")
    print("⚠️ Enhanced explanations will be disabled.")
    ai_available = False

# Database configuration
db_config = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'career_guide'),
    'autocommit': False,
    'raise_on_warnings': True
}

def get_db_connection():
    """Get database connection with error handling"""
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None

# Input validation functions
def validate_email(email):
    """Validate email format"""
    if not email or not isinstance(email, str):
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Za-z]', password):
        return False, "Password must contain at least one letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    return True, "Valid password"

def validate_percentage(percentage):
    """Validate percentage range"""
    try:
        percentage_float = float(percentage)
        return 0.0 <= percentage_float <= 100.0
    except (ValueError, TypeError):
        return False

def validate_graduation_year(year):
    """Validate graduation year range"""
    try:
        year_int = int(year)
        current_year = datetime.now().year
        return 2020 <= year_int <= current_year
    except (ValueError, TypeError):
        return False



# JWT token functions
def generate_token(user_id):
    """Generate JWT token for user"""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(seconds=app.config['JWT_ACCESS_TOKEN_EXPIRES'])
    }
    return jwt.encode(payload, app.config['JWT_SECRET_KEY'], algorithm='HS256')

def verify_token(token):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
        return payload['user_id']
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def token_required(f):
    """Decorator for routes that require authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is missing'}), 401

        try:
            if token.startswith('Bearer '):
                token = token[7:]
            user_id = verify_token(token)
            if user_id is None:
                return jsonify({'error': 'Token is invalid or expired'}), 401
        except Exception as e:
            return jsonify({'error': 'Token verification failed'}), 401

        return f(user_id, *args, **kwargs)
    return decorated

def admin_required(f):
    """Decorator for routes that require admin authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is missing'}), 401

        try:
            if token.startswith('Bearer '):
                token = token[7:]
            user_id = verify_token(token)
            if user_id is None:
                return jsonify({'error': 'Token is invalid or expired'}), 401

            # Check if user is admin
            conn = get_db_connection()
            if not conn:
                return jsonify({'error': 'Database connection failed'}), 500

            cursor = conn.cursor()
            cursor.execute("SELECT is_admin FROM students WHERE id = %s", (user_id,))
            result = cursor.fetchone()

            if not result or not result[0]:
                return jsonify({'error': 'Admin access required'}), 403

        except Exception as e:
            return jsonify({'error': 'Admin verification failed'}), 401
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals() and conn:
                conn.close()

        return f(user_id, *args, **kwargs)
    return decorated

# AI Helper Functions (using ApiFreeLLM)
def generate_gemini_career_explanation(user_profile, career_prediction, skills, interests):
    """Generate detailed career explanation using ApiFreeLLM (wrapper for compatibility)"""
    return generate_career_explanation(user_profile, career_prediction, skills, interests)

# Note: parse_alternative_careers and parse_skills_alignment functions are now in apifreellm_helper module

def generate_fallback_qa_response(question, user_profile, career_context=None):
    """Generate basic fallback responses when AI service is unavailable"""
    question_lower = question.lower()

    # Basic career guidance responses
    if any(word in question_lower for word in ['career', 'job', 'profession', 'work']):
        if any(word in question_lower for word in ['choose', 'pick', 'select', 'decide']):
            return """When choosing a career, consider these key factors:

1. **Your Interests**: What activities do you enjoy and find engaging?
2. **Your Skills**: What are you naturally good at or have developed through practice?
3. **Values**: What's important to you in work (salary, work-life balance, helping others, creativity)?
4. **Market Demand**: Research which careers are growing and have good job prospects.
5. **Education Requirements**: Consider the time and cost of required training or education.

Take career assessments, talk to professionals in fields that interest you, and consider internships or job shadowing to get real experience."""

        elif any(word in question_lower for word in ['salary', 'pay', 'money', 'income']):
            return """Career salaries vary widely based on location, experience, education, and industry. Here are some general guidelines:

**High-paying fields typically include:**
- Technology (Software Engineering, Data Science)
- Healthcare (Medicine, Nursing, Pharmacy)
- Finance (Investment Banking, Financial Analysis)
- Engineering (All specialties)
- Law and Legal Services

**Factors affecting salary:**
- Geographic location (urban vs rural, different countries)
- Years of experience
- Education level and certifications
- Company size and industry
- Specialized skills and expertise

Research specific roles on sites like Glassdoor, PayScale, or Bureau of Labor Statistics for accurate salary data in your area."""

        elif any(word in question_lower for word in ['skill', 'skills', 'ability', 'abilities']):
            return """Important skills for career success include:

**Technical Skills** (job-specific):
- Programming languages for tech careers
- Data analysis and statistics
- Digital marketing and social media
- Financial analysis and accounting
- Design and creative software

**Soft Skills** (universal):
- Communication (written and verbal)
- Problem-solving and critical thinking
- Leadership and teamwork
- Time management and organization
- Adaptability and learning agility
- Emotional intelligence

**How to develop skills:**
- Online courses (Coursera, edX, Udemy)
- Professional certifications
- Volunteer work and internships
- Personal projects and practice
- Networking and mentorship"""

    elif any(word in question_lower for word in ['education', 'degree', 'college', 'university', 'study']):
        return """Education plays a crucial role in career development:

**Types of Education:**
- Bachelor's degree (4 years) - Required for many professional roles
- Associate degree (2 years) - Good for technical and healthcare roles
- Trade schools and certifications - Excellent for skilled trades
- Master's degree - Advanced roles, management, specialized fields
- Professional certifications - Industry-specific credentials

**Choosing Education:**
- Research job requirements in your target field
- Consider return on investment (cost vs. potential earnings)
- Look at job placement rates for programs
- Consider online vs. traditional programs
- Think about continuing education throughout your career

**Alternatives to Traditional College:**
- Coding bootcamps for tech careers
- Trade apprenticeships
- Professional certifications
- Self-directed learning with portfolio building"""

    elif any(word in question_lower for word in ['future', 'trend', 'growing', 'demand']):
        return """Future career trends and growing fields:

**Technology:**
- Artificial Intelligence and Machine Learning
- Cybersecurity
- Cloud Computing
- Data Science and Analytics
- Software Development

**Healthcare:**
- Nursing and Healthcare Support
- Mental Health Services
- Telemedicine and Health Tech
- Elderly Care Services

**Green Economy:**
- Renewable Energy
- Environmental Engineering
- Sustainability Consulting
- Green Construction

**Other Growing Areas:**
- Digital Marketing
- E-commerce and Logistics
- Financial Technology (FinTech)
- Remote Work Support Services
- Content Creation and Digital Media

Stay adaptable and focus on developing transferable skills that will remain valuable as technology evolves."""

    else:
        return """I'm currently running in basic mode. While I can provide general career guidance, I recommend trying your question again in a few minutes when the full AI service is available for more personalized and detailed responses.

In the meantime, I can help with:
- General career planning advice
- Information about different career fields
- Tips for skill development
- Education and training guidance
- Job search strategies

Feel free to ask a more specific question about any of these topics!"""

def generate_fallback_suggestions(user_profile, context='general'):
    """Generate helpful fallback suggestions when AI service is unavailable"""
    base_suggestions = [
        "What are the most in-demand careers right now?",
        "How do I choose between different career paths?",
        "What skills should I develop for my future career?",
        "How important is my college major for my career?",
        "What are some high-paying career options?",
        "How do I prepare for job interviews?",
        "What's the difference between different engineering fields?",
        "How can I gain experience in my chosen field?",
        "What are the pros and cons of remote work?",
        "How do I build a professional network?"
    ]

    # Customize suggestions based on user profile if available
    if user_profile:
        major = user_profile.get('major', '').lower()
        if 'computer' in major or 'software' in major or 'it' in major:
            base_suggestions.extend([
                "What programming languages should I learn first?",
                "How do I break into the tech industry?",
                "What's the difference between software engineering and data science?"
            ])
        elif 'business' in major or 'management' in major:
            base_suggestions.extend([
                "What are the different types of business careers?",
                "How do I develop leadership skills?",
                "What's the path to becoming a manager?"
            ])
        elif 'engineering' in major:
            base_suggestions.extend([
                "What are the different engineering specializations?",
                "How important are engineering certifications?",
                "What's the job market like for engineers?"
            ])
        elif 'health' in major or 'medical' in major or 'nursing' in major:
            base_suggestions.extend([
                "What are the different healthcare career paths?",
                "How long does it take to become a doctor?",
                "What are alternative careers in healthcare?"
            ])

    # Return a random selection of 5 suggestions
    import random
    return random.sample(base_suggestions, min(5, len(base_suggestions)))

def generate_gemini_qa_response(question, user_profile, career_context=None):
    """Generate Q&A response using ApiFreeLLM (wrapper for compatibility)"""
    return generate_qa_response(question, user_profile, career_context)

# Note: generate_dynamic_suggestions and extract_section functions are now in apifreellm_helper module

# Note: Alternative career paths are now generated by Gemini AI in parse_alternative_careers()
# This removes all hardcoded career mappings in favor of AI-generated suggestions

# ML Model initialization
def load_ml_models():
    """Load ML models with proper path handling"""
    global model, scaler, label_encoder, major_encoder, model_loaded

    try:
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # Go up one level to the project root
        project_root = os.path.dirname(script_dir)
        models_dir = os.path.join(project_root, 'models')

        print(f"Loading models from: {models_dir}")

        # Check if models directory exists
        if not os.path.exists(models_dir):
            raise FileNotFoundError(f"Models directory not found: {models_dir}")

        # Load all model components
        model_files = {
            'career_model.pkl': 'model',
            'scaler.pkl': 'scaler',
            'label_encoder.pkl': 'label_encoder',
            'major_encoder.pkl': 'major_encoder'
        }

        loaded_components = {}
        for filename, var_name in model_files.items():
            filepath = os.path.join(models_dir, filename)
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Model file not found: {filepath}")

            component = joblib.load(filepath)
            loaded_components[var_name] = component
            print(f"✅ Loaded {filename}")

        # Assign to global variables
        model = loaded_components['model']
        scaler = loaded_components['scaler']
        label_encoder = loaded_components['label_encoder']
        major_encoder = loaded_components['major_encoder']

        model_loaded = True
        print("✅ All ML models loaded successfully")

        # Validate model components
        if hasattr(model, 'classes_'):
            print(f"Model has {len(model.classes_)} career classes")
        if hasattr(label_encoder, 'classes_'):
            print(f"Label encoder has {len(label_encoder.classes_)} classes")

        return True

    except Exception as e:
        model_loaded = False
        print(f"❌ ML model loading failed: {e}")
        print("Please ensure models are trained and saved properly.")
        return False

# Initialize models
load_ml_models()

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

# API Routes
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': model_loaded
    }), 200

@app.route('/api/register', methods=['POST'])
def register():
    """Enhanced user registration with validation and security"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Validate required fields (removed personality)
        required_fields = ['name', 'email', 'password', 'percentage', 'major', 'graduation_year', 'skills', 'interests']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400

        # Validate email
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400

        # Validate password
        is_valid_password, password_message = validate_password(data['password'])
        if not is_valid_password:
            return jsonify({'error': password_message}), 400

        # Validate percentage
        if not validate_percentage(data['percentage']):
            return jsonify({'error': 'Percentage must be between 0 and 100'}), 400

        # Validate graduation year
        if not validate_graduation_year(data['graduation_year']):
            current_year = datetime.now().year
            return jsonify({'error': f'Graduation year must be between 2020 and {current_year}'}), 400

        # Hash password
        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())

        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor()

        # Check if email already exists
        cursor.execute("SELECT id FROM students WHERE email = %s", (data['email'],))
        if cursor.fetchone():
            return jsonify({'error': 'Email already registered'}), 409

        # Insert student
        cursor.execute(
            "INSERT INTO students (name, email, password, percentage, major, graduation_year) VALUES (%s, %s, %s, %s, %s, %s)",
            (data['name'], data['email'], hashed_password.decode('utf-8'), data['percentage'], data['major'], data['graduation_year'])
        )
        student_id = cursor.lastrowid

        # Save skills
        for skill in data['skills']:
            if skill['name'].strip():  # Only save non-empty skills
                cursor.execute(
                    "INSERT INTO skills (student_id, skill_name, proficiency_level) VALUES (%s, %s, %s)",
                    (student_id, skill['name'].strip(), skill['level'])
                )

        # Save interests
        for interest in data['interests']:
            if interest['name'].strip():  # Only save non-empty interests
                cursor.execute(
                    "INSERT INTO interests (student_id, interest_name, interest_level) VALUES (%s, %s, %s)",
                    (student_id, interest['name'].strip(), interest['level'])
                )

        conn.commit()

        # Generate token for immediate login
        token = generate_token(student_id)

        return jsonify({
            'message': 'User registered successfully',
            'student_id': student_id,
            'token': token
        }), 201

    except mysql.connector.IntegrityError as e:
        if conn:
            conn.rollback()
        return jsonify({'error': 'Email already exists'}), 409
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    """Enhanced login with password hashing and JWT tokens"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Validate required fields
        if 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password are required'}), 400

        # Validate email format
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400

        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get user with hashed password
        cursor.execute(
            "SELECT id, name, email, password, percentage, major, graduation_year FROM students WHERE email = %s",
            (data['email'],)
        )
        user = cursor.fetchone()

        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401

        # Verify password
        if not bcrypt.checkpw(data['password'].encode('utf-8'), user['password'].encode('utf-8')):
            return jsonify({'error': 'Invalid credentials'}), 401

        # Remove password from response
        del user['password']

        # Get user skills
        cursor.execute("SELECT skill_name, proficiency_level FROM skills WHERE student_id = %s", (user['id'],))
        skills = cursor.fetchall()

        # Get user interests
        cursor.execute("SELECT interest_name, interest_level FROM interests WHERE student_id = %s", (user['id'],))
        interests = cursor.fetchall()

        user['skills'] = skills
        user['interests'] = interests

        # Generate JWT token
        token = generate_token(user['id'])

        return jsonify({
            'user': user,
            'token': token,
            'message': 'Login successful'
        }), 200

    except Exception as e:
        return jsonify({'error': f'Login failed: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/profile/<int:user_id>', methods=['GET'])
@token_required
def get_profile(current_user_id, user_id):
    """Get user profile (protected endpoint)"""
    # Users can only access their own profile
    if current_user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403

    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get user data
        cursor.execute(
            "SELECT id, name, email, percentage, major, graduation_year, created_at FROM students WHERE id = %s",
            (user_id,)
        )
        user = cursor.fetchone()

        if not user:
            return jsonify({'error': 'User not found'}), 404

        # Get user skills
        cursor.execute("SELECT skill_name, proficiency_level FROM skills WHERE student_id = %s", (user_id,))
        skills = cursor.fetchall()

        # Get user interests
        cursor.execute("SELECT interest_name, interest_level FROM interests WHERE student_id = %s", (user_id,))
        interests = cursor.fetchall()

        # Get career suggestions history
        cursor.execute(
            "SELECT career_path, confidence_score, reasons, generated_at FROM career_suggestions WHERE student_id = %s ORDER BY generated_at DESC LIMIT 5",
            (user_id,)
        )
        career_history = cursor.fetchall()

        user['skills'] = skills
        user['interests'] = interests
        user['career_history'] = career_history

        return jsonify(user), 200

    except Exception as e:
        return jsonify({'error': f'Failed to get profile: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/predict-career/<int:student_id>', methods=['GET'])
@token_required
def predict_career(current_user_id, student_id):
    """Enhanced career prediction with Gemini AI integration"""
    # Users can only get predictions for themselves
    if current_user_id != student_id:
        return jsonify({'error': 'Access denied'}), 403

    if not model_loaded:
        return jsonify({'error': 'ML model not available. Please contact administrator.'}), 503

    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get comprehensive student data
        cursor.execute("SELECT percentage, major, graduation_year FROM students WHERE id = %s", (student_id,))
        student = cursor.fetchone()

        if not student:
            return jsonify({'error': 'Student not found'}), 404

        # Get skills and interests for enhanced prediction
        cursor.execute("SELECT skill_name, proficiency_level FROM skills WHERE student_id = %s", (student_id,))
        skills = cursor.fetchall()

        cursor.execute("SELECT interest_name, interest_level FROM interests WHERE student_id = %s", (student_id,))
        interests = cursor.fetchall()

        # Calculate additional features (simplified without personality)
        internship_experience = len([s for s in skills if 'intern' in s['skill_name'].lower()]) if skills else 0
        leadership_experience = len([s for s in skills if 'leadership' in s['skill_name'].lower() or 'management' in s['skill_name'].lower()]) if skills else 0
        technical_skills_score = calculate_technical_score(skills)
        communication_skills_score = calculate_communication_score(skills)

        # Simplified feature vector without personality traits
        features_dict = {
            'percentage': student['percentage'],
            'major': student['major'],
            'graduation_year': student['graduation_year'],
            'internship_experience': min(internship_experience, 3),  # Cap at 3
            'leadership_experience': min(leadership_experience, 2),  # Cap at 2
            'technical_skills_score': technical_skills_score,
            'communication_skills_score': communication_skills_score
        }

        # Use Gemini AI for comprehensive career predictions
        career_suggestions = generate_gemini_career_predictions(student, skills, interests)

        # Get Gemini AI explanations for the top suggestion
        top_suggestion = career_suggestions[0]
        gemini_explanation = generate_gemini_career_explanation(student, top_suggestion, skills, interests)

        # Enhance the top suggestion with Gemini data
        enhanced_top_suggestion = {
            **top_suggestion,
            'gemini_explanation': gemini_explanation['explanation'],
            'growth_outlook': gemini_explanation['growth_outlook'],
            'salary_range': gemini_explanation['salary_range'],
            'skills_breakdown': gemini_explanation['skills_breakdown']
        }

        # Save the top prediction
        cursor.execute(
            "INSERT INTO career_suggestions (student_id, career_path, confidence_score, reasons) VALUES (%s, %s, %s, %s)",
            (student_id, top_suggestion['career_path'], top_suggestion['confidence'], top_suggestion['reasons'])
        )
        conn.commit()

        return jsonify({
            'primary_suggestion': enhanced_top_suggestion,
            'alternative_suggestions': career_suggestions[1:],
            'alternative_paths': gemini_explanation['alternative_paths'],
            'analysis_summary': generate_simplified_analysis_summary(features_dict),
            'timestamp': datetime.now().isoformat()
        }), 200

    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/career-qa/<int:user_id>', methods=['POST'])
@token_required
def career_qa(current_user_id, user_id):
    """Gemini-powered career Q&A endpoint"""
    # Users can only ask questions for themselves
    if current_user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403

    try:
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({'error': 'Question is required'}), 400

        question = data['question'].strip()
        if not question:
            return jsonify({'error': 'Question cannot be empty'}), 400

        # Get user profile for context
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get user data
        cursor.execute("SELECT percentage, major, graduation_year FROM students WHERE id = %s", (user_id,))
        user_profile = cursor.fetchone()

        if not user_profile:
            return jsonify({'error': 'User not found'}), 404

        # Get recent career suggestion for context
        cursor.execute(
            "SELECT career_path FROM career_suggestions WHERE student_id = %s ORDER BY generated_at DESC LIMIT 1",
            (user_id,)
        )
        recent_career = cursor.fetchone()
        career_context = recent_career['career_path'] if recent_career else None

        # Generate response using Gemini
        response = generate_gemini_qa_response(question, user_profile, career_context)

        return jsonify({
            'question': question,
            'answer': response,
            'timestamp': datetime.now().isoformat()
        }), 200

    except Exception as e:
        return jsonify({'error': f'Q&A failed: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/career-explanation/<int:user_id>', methods=['POST'])
@token_required
def get_career_explanation(current_user_id, user_id):
    """Get detailed Gemini explanation for a specific career"""
    # Users can only get explanations for themselves
    if current_user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403

    try:
        data = request.get_json()
        if not data or 'career_path' not in data:
            return jsonify({'error': 'Career path is required'}), 400

        career_path = data['career_path'].strip()
        if not career_path:
            return jsonify({'error': 'Career path cannot be empty'}), 400

        # Get user profile and skills/interests
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get user data
        cursor.execute("SELECT percentage, major, graduation_year FROM students WHERE id = %s", (user_id,))
        user_profile = cursor.fetchone()

        if not user_profile:
            return jsonify({'error': 'User not found'}), 404

        # Get skills and interests
        cursor.execute("SELECT skill_name, proficiency_level FROM skills WHERE student_id = %s", (user_id,))
        skills = cursor.fetchall()

        cursor.execute("SELECT interest_name, interest_level FROM interests WHERE student_id = %s", (user_id,))
        interests = cursor.fetchall()

        # Create a mock career prediction for Gemini
        mock_prediction = {
            'career_path': career_path,
            'confidence': 0.85  # Default confidence for explanation requests
        }

        # Generate detailed explanation using Gemini
        explanation = generate_gemini_career_explanation(user_profile, mock_prediction, skills, interests)

        return jsonify({
            'career_path': career_path,
            'explanation': explanation['explanation'],
            'growth_outlook': explanation['growth_outlook'],
            'salary_range': explanation['salary_range'],
            'alternative_paths': explanation['alternative_paths'],
            'skills_breakdown': explanation['skills_breakdown'],
            'timestamp': datetime.now().isoformat()
        }), 200

    except Exception as e:
        return jsonify({'error': f'Explanation failed: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/dynamic-suggestions/<int:user_id>', methods=['POST'])
@token_required
def get_dynamic_suggestions(current_user_id, user_id):
    """Get dynamic suggestions using Gemini AI based on user profile and context"""
    # Users can only get suggestions for themselves
    if current_user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403

    try:
        data = request.get_json()
        context = data.get('context', 'general') if data else 'general'

        # Get user profile
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get user data
        cursor.execute("SELECT percentage, major, graduation_year FROM students WHERE id = %s", (user_id,))
        user_profile = cursor.fetchone()

        if not user_profile:
            return jsonify({'error': 'User not found'}), 404

        # Generate dynamic suggestions using Gemini
        suggestions = generate_dynamic_suggestions(user_profile, context)

        return jsonify({
            'suggestions': suggestions,
            'context': context,
            'timestamp': datetime.now().isoformat()
        }), 200

    except Exception as e:
        return jsonify({'error': f'Suggestions failed: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

def calculate_technical_score(skills):
    """Calculate technical skills score based on user skills"""
    if not skills:
        return 0.5

    technical_keywords = ['programming', 'coding', 'software', 'python', 'java', 'javascript', 'data', 'analysis', 'sql', 'machine learning', 'ai']
    technical_skills = [s for s in skills if any(keyword in s['skill_name'].lower() for keyword in technical_keywords)]

    if not technical_skills:
        return 0.3

    # Weight by proficiency level
    score = 0
    for skill in technical_skills:
        if skill['proficiency_level'] == 'Advanced':
            score += 1.0
        elif skill['proficiency_level'] == 'Intermediate':
            score += 0.7
        else:  # Beginner
            score += 0.4

    return min(score / len(technical_skills), 1.0)

def calculate_communication_score(skills):
    """Calculate communication skills score"""
    if not skills:
        return 0.5

    communication_keywords = ['communication', 'presentation', 'writing', 'speaking', 'leadership', 'teamwork', 'collaboration']
    comm_skills = [s for s in skills if any(keyword in s['skill_name'].lower() for keyword in communication_keywords)]

    if not comm_skills:
        return 0.4

    score = 0
    for skill in comm_skills:
        if skill['proficiency_level'] == 'Advanced':
            score += 1.0
        elif skill['proficiency_level'] == 'Intermediate':
            score += 0.7
        else:
            score += 0.4

    return min(score / len(comm_skills), 1.0)

def generate_gemini_career_predictions(user_profile, skills, interests):
    """Generate comprehensive career predictions using ApiFreeLLM (wrapper for compatibility)"""
    return generate_career_predictions(user_profile, skills, interests)

# Note: parse_gemini_text_predictions and generate_simplified_predictions functions are now in apifreellm_helper module



# Note: Simplified reasons generation has been removed in favor of Gemini AI-generated explanations

def generate_simplified_analysis_summary(features_dict):
    """Generate analysis summary without personality traits"""
    summary = {
        'academic_strength': 'High' if features_dict['percentage'] >= 87.5 else 'Moderate' if features_dict['percentage'] >= 75.0 else 'Developing',
        'technical_aptitude': 'High' if features_dict['technical_skills_score'] >= 0.7 else 'Moderate' if features_dict['technical_skills_score'] >= 0.4 else 'Developing',
        'communication_skills': 'High' if features_dict['communication_skills_score'] >= 0.7 else 'Moderate' if features_dict['communication_skills_score'] >= 0.4 else 'Developing',
        'experience_level': 'High' if features_dict['internship_experience'] >= 2 else 'Moderate' if features_dict['internship_experience'] >= 1 else 'Entry Level'
    }

    return summary

def preprocess_features_for_prediction(df):
    """Preprocess features for prediction (simplified version)"""
    # Encode major
    major_mapping = {
        'Computer Science': 0, 'Engineering': 1, 'Business': 2, 'Arts': 3,
        'Science': 4, 'Mathematics': 5, 'Psychology': 6, 'Medicine': 7,
        'Law': 8, 'Education': 9, 'Other': 10
    }
    df['major_encoded'] = df['major'].map(major_mapping).fillna(10)

    # Create interaction features (matching training data)
    df['percentage_conscientiousness'] = (df['percentage'] / 100.0) * df['conscientiousness']
    df['tech_analytical'] = df['technical_skills_score'] * df['conscientiousness']
    df['leadership_extraversion'] = df['leadership_experience'] * df['extraversion']
    df['communication_agreeableness'] = df['communication_skills_score'] * df['agreeableness']

    # Create composite scores
    df['academic_performance'] = (df['percentage'] / 100.0) * 0.7 + df['conscientiousness'] * 0.3
    df['social_skills'] = (df['extraversion'] + df['agreeableness'] + df['communication_skills_score']) / 3
    df['technical_aptitude'] = (df['technical_skills_score'] + df['conscientiousness'] + (1 - df['neuroticism'])) / 3
    df['creative_potential'] = (df['openness'] + df['technical_skills_score'] + (1 - df['conscientiousness'])) / 3

    # Drop original categorical column
    df = df.drop('major', axis=1)

    return df, None

# Note: Enhanced reasons generation has been removed in favor of Gemini AI-generated explanations

def generate_analysis_summary(features_dict, personality):
    """Generate a comprehensive analysis summary"""
    summary = {
        'academic_strength': 'High' if features_dict['percentage'] >= 87.5 else 'Moderate' if features_dict['percentage'] >= 75.0 else 'Developing',
        'technical_aptitude': 'High' if features_dict['technical_skills_score'] >= 0.7 else 'Moderate' if features_dict['technical_skills_score'] >= 0.4 else 'Developing',
        'communication_skills': 'High' if features_dict['communication_skills_score'] >= 0.7 else 'Moderate' if features_dict['communication_skills_score'] >= 0.4 else 'Developing',
        'personality_highlights': []
    }

    # Personality highlights
    if personality['openness'] >= 0.7:
        summary['personality_highlights'].append('Highly creative and open to new experiences')
    if personality['conscientiousness'] >= 0.7:
        summary['personality_highlights'].append('Very organized and detail-oriented')
    if personality['extraversion'] >= 0.7:
        summary['personality_highlights'].append('Strong social and leadership tendencies')
    if personality['agreeableness'] >= 0.7:
        summary['personality_highlights'].append('Excellent collaborative and interpersonal skills')
    if personality['neuroticism'] <= 0.3:
        summary['personality_highlights'].append('High emotional stability and stress resilience')

    return summary

# Note: Legacy reason generation functions have been removed in favor of Gemini AI

@app.route('/api/career-paths', methods=['GET'])
def get_career_paths():
    """Get all available career paths with descriptions"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM career_paths ORDER BY name")
        career_paths = cursor.fetchall()

        return jsonify(career_paths), 200

    except Exception as e:
        return jsonify({'error': f'Failed to get career paths: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/update-profile/<int:user_id>', methods=['PUT'])
@token_required
def update_profile(current_user_id, user_id):
    """Update user profile"""
    if current_user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403

    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor()

        # Update basic info if provided
        if 'name' in data:
            cursor.execute("UPDATE students SET name = %s WHERE id = %s", (data['name'], user_id))

        if 'percentage' in data and validate_percentage(data['percentage']):
            cursor.execute("UPDATE students SET percentage = %s WHERE id = %s", (data['percentage'], user_id))

        if 'major' in data:
            cursor.execute("UPDATE students SET major = %s WHERE id = %s", (data['major'], user_id))

        # Update skills if provided
        if 'skills' in data:
            cursor.execute("DELETE FROM skills WHERE student_id = %s", (user_id,))
            for skill in data['skills']:
                if skill['name'].strip():
                    cursor.execute(
                        "INSERT INTO skills (student_id, skill_name, proficiency_level) VALUES (%s, %s, %s)",
                        (user_id, skill['name'].strip(), skill['level'])
                    )

        # Update interests if provided
        if 'interests' in data:
            cursor.execute("DELETE FROM interests WHERE student_id = %s", (user_id,))
            for interest in data['interests']:
                if interest['name'].strip():
                    cursor.execute(
                        "INSERT INTO interests (student_id, interest_name, interest_level) VALUES (%s, %s, %s)",
                        (user_id, interest['name'].strip(), interest['level'])
                    )

        conn.commit()
        return jsonify({'message': 'Profile updated successfully'}), 200

    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({'error': f'Failed to update profile: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/career-suggestions/<int:user_id>', methods=['GET'])
@token_required
def get_career_suggestions_history(current_user_id, user_id):
    """Get user's career suggestions history"""
    if current_user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403

    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT career_path, confidence_score, reasons, generated_at FROM career_suggestions WHERE student_id = %s ORDER BY generated_at DESC",
            (user_id,)
        )
        suggestions = cursor.fetchall()

        return jsonify(suggestions), 200

    except Exception as e:
        return jsonify({'error': f'Failed to get suggestions: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/reload-models', methods=['POST'])
def reload_models_endpoint():
    """Reload ML models from disk"""
    try:
        success = load_ml_models()
        if success:
            return jsonify({
                'message': 'Models reloaded successfully',
                'model_loaded': model_loaded
            }), 200
        else:
            return jsonify({
                'error': 'Failed to reload models',
                'model_loaded': model_loaded
            }), 500
    except Exception as e:
        return jsonify({'error': f'Model reload failed: {str(e)}'}), 500

@app.route('/api/train-model', methods=['POST'])
@admin_required
def train_model_endpoint(current_user_id):
    """Train the ML model (admin only)"""
    try:
        # Import the training function
        from train_model import train_enhanced_model

        # Train the model
        trained_model, trained_scaler, trained_label_encoder, trained_major_encoder = train_enhanced_model()

        # Reload the models from disk
        success = load_ml_models()

        if success:
            return jsonify({'message': 'Model trained and loaded successfully'}), 200
        else:
            return jsonify({'error': 'Model trained but failed to load'}), 500

    except Exception as e:
        return jsonify({'error': f'Model training failed: {str(e)}'}), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get general statistics about the system"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get user count
        cursor.execute("SELECT COUNT(*) as user_count FROM students")
        user_count = cursor.fetchone()['user_count']

        # Get prediction count
        cursor.execute("SELECT COUNT(*) as prediction_count FROM career_suggestions")
        prediction_count = cursor.fetchone()['prediction_count']

        # Get most popular career paths
        cursor.execute(
            "SELECT career_path, COUNT(*) as count FROM career_suggestions GROUP BY career_path ORDER BY count DESC LIMIT 5"
        )
        popular_careers = cursor.fetchall()

        # Get major distribution
        cursor.execute(
            "SELECT major, COUNT(*) as count FROM students GROUP BY major ORDER BY count DESC"
        )
        major_distribution = cursor.fetchall()

        return jsonify({
            'user_count': user_count,
            'prediction_count': prediction_count,
            'popular_careers': popular_careers,
            'major_distribution': major_distribution,
            'model_status': 'loaded' if model_loaded else 'not_loaded'
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to get statistics: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

# Admin Dashboard API Endpoints

@app.route('/api/admin/users', methods=['GET'])
@admin_required
def get_all_users(current_user_id):
    """Get all users for admin dashboard"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get all users with basic info
        cursor.execute("""
            SELECT id, name, email, percentage, major, graduation_year, created_at, is_admin
            FROM students
            ORDER BY created_at DESC
        """)
        users = cursor.fetchall()

        # Get user statistics
        cursor.execute("SELECT COUNT(*) as total_users FROM students")
        total_users = cursor.fetchone()['total_users']

        cursor.execute("SELECT COUNT(*) as admin_users FROM students WHERE is_admin = 1")
        admin_users = cursor.fetchone()['admin_users']

        return jsonify({
            'users': users,
            'statistics': {
                'total_users': total_users,
                'admin_users': admin_users,
                'regular_users': total_users - admin_users
            }
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to get users: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/admin/system-stats', methods=['GET'])
@admin_required
def get_system_stats(current_user_id):
    """Get comprehensive system statistics for admin dashboard"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # User statistics
        cursor.execute("SELECT COUNT(*) as total_users FROM students")
        total_users = cursor.fetchone()['total_users']

        cursor.execute("SELECT COUNT(*) as predictions_made FROM career_suggestions")
        predictions_made = cursor.fetchone()['predictions_made']

        # Recent activity
        cursor.execute("""
            SELECT DATE(created_at) as date, COUNT(*) as registrations
            FROM students
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 30
        """)
        recent_registrations = cursor.fetchall()

        # Popular majors
        cursor.execute("""
            SELECT major, COUNT(*) as count
            FROM students
            GROUP BY major
            ORDER BY count DESC
            LIMIT 10
        """)
        popular_majors = cursor.fetchall()

        # Model performance metrics
        model_metrics = {
            'model_loaded': model_loaded,
            'model_type': 'Random Forest Classifier' if model_loaded else 'Not Available',
            'last_trained': 'Recently' if model_loaded else 'Never'
        }

        return jsonify({
            'user_stats': {
                'total_users': total_users,
                'predictions_made': predictions_made
            },
            'recent_activity': recent_registrations,
            'popular_majors': popular_majors,
            'model_metrics': model_metrics
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to get system stats: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/admin/model-metrics', methods=['GET'])
@admin_required
def get_model_metrics(current_user_id):
    """Get detailed model performance metrics"""
    try:
        if not model_loaded:
            return jsonify({'error': 'Model not loaded'}), 503

        # Get feature importance if available
        feature_importance = []
        try:
            import os
            feature_importance_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'feature_importance.csv')
            if os.path.exists(feature_importance_path):
                import pandas as pd
                df = pd.read_csv(feature_importance_path)
                feature_importance = df.to_dict('records')
        except Exception as e:
            print(f"Could not load feature importance: {e}")

        # Mock metrics for demonstration (in real implementation, these would be stored during training)
        metrics = {
            'accuracy': 0.85,
            'training_samples': 3000,
            'feature_count': len(feature_importance) if feature_importance else 15,
            'class_count': len(label_encoder.classes_) if model_loaded else 8,
            'feature_importance': feature_importance[:10] if feature_importance else []
        }

        return jsonify(metrics), 200

    except Exception as e:
        return jsonify({'error': f'Failed to get model metrics: {str(e)}'}), 500

@app.route('/api/admin/system-logs', methods=['GET'])
@admin_required
def get_system_logs(current_user_id):
    """Get system activity logs"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = conn.cursor(dictionary=True)

        # Get recent career suggestions as activity logs
        cursor.execute("""
            SELECT
                cs.generated_at as timestamp,
                'info' as level,
                CONCAT('Career prediction generated for user ', cs.student_id, ': ', cs.career_path) as message,
                cs.student_id as user_id
            FROM career_suggestions cs
            ORDER BY cs.generated_at DESC
            LIMIT 50
        """)
        prediction_logs = cursor.fetchall()

        # Get recent user registrations as logs
        cursor.execute("""
            SELECT
                s.created_at as timestamp,
                'info' as level,
                CONCAT('New user registered: ', s.name, ' (', s.email, ')') as message,
                s.id as user_id
            FROM students s
            ORDER BY s.created_at DESC
            LIMIT 20
        """)
        registration_logs = cursor.fetchall()

        # Combine and sort logs
        all_logs = prediction_logs + registration_logs
        all_logs.sort(key=lambda x: x['timestamp'], reverse=True)

        return jsonify({'logs': all_logs[:50]}), 200

    except Exception as e:
        return jsonify({'error': f'Failed to get system logs: {str(e)}'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

@app.route('/api/admin/upload-dataset', methods=['POST'])
@admin_required
def upload_dataset(current_user_id):
    """Upload training dataset for model retraining"""
    try:
        if 'dataset' not in request.files:
            return jsonify({'error': 'No dataset file provided'}), 400

        file = request.files['dataset']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not file.filename.endswith('.csv'):
            return jsonify({'error': 'Only CSV files are supported'}), 400

        # Save the uploaded file
        import os
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        file_path = os.path.join(data_dir, 'uploaded_dataset.csv')
        file.save(file_path)

        # Validate the CSV structure (basic validation)
        try:
            import pandas as pd
            df = pd.read_csv(file_path)

            # Check if required columns exist (basic validation)
            required_columns = ['major', 'percentage', 'career_path']
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                return jsonify({
                    'error': f'Missing required columns: {", ".join(missing_columns)}'
                }), 400

            return jsonify({
                'message': 'Dataset uploaded successfully',
                'rows': len(df),
                'columns': list(df.columns)
            }), 200

        except Exception as e:
            return jsonify({'error': f'Invalid CSV format: {str(e)}'}), 400

    except Exception as e:
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.getenv('API_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    app.run(debug=debug, port=port, host='0.0.0.0')