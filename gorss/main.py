import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from database import db

# create the app
app = Flask(__name__)
# setup a secret key, required by sessions
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "gorss-secret-key-2025"

# configure the database, relative to the app instance folder
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL") or "sqlite:///gorss_users.db"
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# initialize the app with the extension, flask-sqlalchemy >= 3.0.x
db.init_app(app)

# Import models at module level
import models  # noqa: F401

with app.app_context():
    # Create all database tables
    db.create_all()


# Routes to serve static HTML files
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

# API endpoints for user authentication
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        fullname = data.get('fullname')
        email = data.get('email')
        password = data.get('password')
        
        if not all([fullname, email, password]):
            return jsonify({'error': 'All fields are required'}), 400
            
        # Check if user already exists
        existing_user = models.User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 400
            
        # Create new user
        hashed_password = generate_password_hash(password)
        new_user = models.User(
            fullname=fullname,
            email=email,
            password_hash=hashed_password
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        session['user_id'] = new_user.id
        session['user_email'] = new_user.email
        
        return jsonify({
            'success': True,
            'message': 'Registration successful',
            'user': {
                'id': new_user.id,
                'fullname': new_user.fullname,
                'email': new_user.email
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not all([email, password]):
            return jsonify({'error': 'Email and password are required'}), 400
            
        # Find user by email
        user = models.User.query.filter_by(email=email).first()
        
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({'error': 'Invalid email or password'}), 401
            
        session['user_id'] = user.id
        session['user_email'] = user.email
        
        # Check for existing applications to determine redirect
        hire_app = models.HireApplication.query.filter_by(user_id=user.id).first()
        join_app = models.JoinApplication.query.filter_by(user_id=user.id).first()
        
        redirect_to = None
        if hire_app and join_app:
            # User has both applications - default to hire dashboard
            redirect_to = 'dashboardhire.html'
        elif hire_app:
            redirect_to = 'dashboardhire.html'
        elif join_app:
            redirect_to = 'dashboardjoin.html'
        else:
            redirect_to = 'welcome.html'
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'fullname': user.fullname,
                'email': user.email
            },
            'redirect_to': redirect_to,
            'has_hire_application': hire_app is not None,
            'has_join_application': join_app is not None
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@app.route('/api/user', methods=['GET'])
def get_user():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
        
    user = models.User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
        
    return jsonify({
        'user': {
            'id': user.id,
            'fullname': user.fullname,
            'email': user.email
        }
    })

# Application submission endpoints
@app.route('/api/applications/hire', methods=['POST'])
def submit_hire_application():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        user_id = session['user_id']
        
        # Check if user already has a hire application
        existing_app = models.HireApplication.query.filter_by(user_id=user_id).first()
        if existing_app:
            # Update existing application
            existing_app.company_name = data.get('companyName')
            existing_app.business_domain = data.get('businessDomain')
            existing_app.contact_person = data.get('contactPerson')
            existing_app.role = data.get('role')
            existing_app.contact_number = data.get('contactNumber')
            existing_app.full_location = data.get('fullLocation')
            existing_app.pin_code = data.get('pinCode')
            existing_app.manpower_type = data.get('manpowerType')
            existing_app.manpower_count = int(data.get('manpowerCount'))
            existing_app.duration = data.get('duration')
            existing_app.duration_value = int(data.get('durationValue'))
            existing_app.appointment_date = data.get('appointmentDate')
            existing_app.appointment_time = data.get('appointmentTime')
            existing_app.appointment_venue = data.get('appointmentVenue')
            existing_app.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Application updated successfully',
                'application': existing_app.to_dict()
            })
        else:
            # Create new application
            new_application = models.HireApplication(
                user_id=user_id,
                company_name=data.get('companyName'),
                business_domain=data.get('businessDomain'),
                contact_person=data.get('contactPerson'),
                role=data.get('role'),
                contact_number=data.get('contactNumber'),
                full_location=data.get('fullLocation'),
                pin_code=data.get('pinCode'),
                manpower_type=data.get('manpowerType'),
                manpower_count=int(data.get('manpowerCount')),
                duration=data.get('duration'),
                duration_value=int(data.get('durationValue')),
                appointment_date=data.get('appointmentDate'),
                appointment_time=data.get('appointmentTime'),
                appointment_venue=data.get('appointmentVenue')
            )
            
            db.session.add(new_application)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Application submitted successfully',
                'application': new_application.to_dict()
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/applications/join', methods=['POST'])
def submit_join_application():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        user_id = session['user_id']
        
        # Check if user already has a join application
        existing_app = models.JoinApplication.query.filter_by(user_id=user_id).first()
        if existing_app:
            # Update existing application
            existing_app.photo = data.get('photo')
            existing_app.full_name = data.get('fullName')
            existing_app.date_of_birth = data.get('dob')
            existing_app.nationality = data.get('nationality')
            existing_app.mobile_number = data.get('mobileNumber')
            existing_app.gender = data.get('gender')
            existing_app.full_address = data.get('address', {}).get('fullAddress', '')
            existing_app.pin_code = data.get('address', {}).get('pinCode', '')
            existing_app.father_name = data.get('fatherName')
            existing_app.mother_name = data.get('motherName')
            existing_app.class_10_qualified = data.get('class10')
            existing_app.class_12_qualified = data.get('class12')
            existing_app.degree_diploma = data.get('degreeDiploma')
            existing_app.english_proficiency = data.get('englishProficiency')
            existing_app.english_level = data.get('englishLevel')
            existing_app.work_experience = data.get('workExperience')
            existing_app.work_experience_years = int(data.get('workExperienceYears', 0)) if data.get('workExperienceYears') else None
            existing_app.job_fields = data.get('jobField', [])
            existing_app.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Application updated successfully',
                'application': existing_app.to_dict()
            })
        else:
            # Create new application
            new_application = models.JoinApplication(
                user_id=user_id,
                photo=data.get('photo'),
                full_name=data.get('fullName'),
                date_of_birth=data.get('dob'),
                nationality=data.get('nationality'),
                mobile_number=data.get('mobileNumber'),
                gender=data.get('gender'),
                full_address=data.get('address', {}).get('fullAddress', ''),
                pin_code=data.get('address', {}).get('pinCode', ''),
                father_name=data.get('fatherName'),
                mother_name=data.get('motherName'),
                class_10_qualified=data.get('class10'),
                class_12_qualified=data.get('class12'),
                degree_diploma=data.get('degreeDiploma'),
                english_proficiency=data.get('englishProficiency'),
                english_level=data.get('englishLevel'),
                work_experience=data.get('workExperience'),
                work_experience_years=int(data.get('workExperienceYears', 0)) if data.get('workExperienceYears') else None,
                job_fields=data.get('jobField', [])
            )
            
            db.session.add(new_application)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Application submitted successfully',
                'application': new_application.to_dict()
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Application retrieval endpoints
@app.route('/api/applications/status', methods=['GET'])
def get_application_status():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user_id = session['user_id']
    
    hire_app = models.HireApplication.query.filter_by(user_id=user_id).first()
    join_app = models.JoinApplication.query.filter_by(user_id=user_id).first()
    
    return jsonify({
        'has_hire_application': hire_app is not None,
        'has_join_application': join_app is not None,
        'hire_application': hire_app.to_dict() if hire_app else None,
        'join_application': join_app.to_dict() if join_app else None
    })

@app.route('/api/applications/hire', methods=['GET'])
def get_hire_application():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user_id = session['user_id']
    application = models.HireApplication.query.filter_by(user_id=user_id).first()
    
    if not application:
        return jsonify({'error': 'No hire application found'}), 404
    
    return jsonify({
        'success': True,
        'application': application.to_dict()
    })

@app.route('/api/applications/join', methods=['GET'])
def get_join_application():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user_id = session['user_id']
    application = models.JoinApplication.query.filter_by(user_id=user_id).first()
    
    if not application:
        return jsonify({'error': 'No join application found'}), 404
    
    return jsonify({
        'success': True,
        'application': application.to_dict()
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)