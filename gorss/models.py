from database import db
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship


class User(db.Model):
    """User model for storing user account information"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    fullname = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional profile fields that can be added later
    phone = Column(String(20), nullable=True)
    profession = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)
    
    # Relationships
    hire_applications = relationship("HireApplication", back_populates="user", cascade="all, delete-orphan")
    join_applications = relationship("JoinApplication", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def to_dict(self):
        """Convert user object to dictionary for JSON responses"""
        return {
            'id': self.id,
            'fullname': self.fullname,
            'email': self.email,
            'phone': self.phone,
            'profession': self.profession,
            'bio': self.bio,
            'created_at': self.created_at.isoformat() if self.created_at is not None else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at is not None else None
        }


class HireApplication(db.Model):
    """Model for storing business manpower request applications"""
    __tablename__ = 'hire_applications'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Company Information
    company_name = Column(String(200), nullable=False)
    business_domain = Column(String(200), nullable=False)
    contact_person = Column(String(100), nullable=False)
    role = Column(String(100), nullable=False)
    contact_number = Column(String(20), nullable=False)
    
    # Location
    full_location = Column(Text, nullable=False)
    pin_code = Column(String(10), nullable=False)
    
    # Manpower Requirements
    manpower_type = Column(String(200), nullable=False)
    manpower_count = Column(Integer, nullable=False)
    duration = Column(String(50), nullable=False)  # Days/Weeks/Months/Years
    duration_value = Column(Integer, nullable=False)  # Number of duration units
    
    # Appointment Details
    appointment_date = Column(String(20), nullable=False)  # Date as string
    appointment_time = Column(String(10), nullable=False)  # Time as string
    appointment_venue = Column(Text, nullable=False)
    
    # Status and Timestamps
    status = Column(String(50), default='pending')  # pending, approved, rejected
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = relationship("User", back_populates="hire_applications")
    
    def __repr__(self):
        return f'<HireApplication {self.company_name} by {self.contact_person}>'
    
    def to_dict(self):
        """Convert application object to dictionary for JSON responses"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'company_name': self.company_name,
            'business_domain': self.business_domain,
            'contact_person': self.contact_person,
            'role': self.role,
            'contact_number': self.contact_number,
            'full_location': self.full_location,
            'pin_code': self.pin_code,
            'manpower_type': self.manpower_type,
            'manpower_count': self.manpower_count,
            'duration': self.duration,
            'duration_value': self.duration_value,
            'appointment_date': self.appointment_date,
            'appointment_time': self.appointment_time,
            'appointment_venue': self.appointment_venue,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at is not None else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at is not None else None
        }


class JoinApplication(db.Model):
    """Model for storing job seeker applications"""
    __tablename__ = 'join_applications'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Personal Information
    photo = Column(Text, nullable=True)  # Base64 encoded image
    full_name = Column(String(100), nullable=False)
    date_of_birth = Column(String(20), nullable=False)
    nationality = Column(String(50), nullable=False)
    mobile_number = Column(String(20), nullable=False)
    gender = Column(String(10), nullable=False)
    
    # Address
    full_address = Column(Text, nullable=False)
    pin_code = Column(String(10), nullable=False)
    
    # Family Information
    father_name = Column(String(100), nullable=False)
    mother_name = Column(String(100), nullable=False)
    
    # Education
    class_10_qualified = Column(String(10), nullable=False)  # Yes/No
    class_12_qualified = Column(String(10), nullable=False)  # Yes/No
    degree_diploma = Column(String(10), nullable=False)  # Yes/No
    
    # Skills and Experience
    english_proficiency = Column(String(10), nullable=False)  # Yes/No
    english_level = Column(String(50), nullable=True)  # Little bit/Better
    work_experience = Column(String(10), nullable=False)  # Yes/No
    work_experience_years = Column(Integer, nullable=True)
    job_fields = Column(JSON, nullable=False)  # Array of selected job fields
    
    # Status and Timestamps
    status = Column(String(50), default='pending')  # pending, approved, rejected
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = relationship("User", back_populates="join_applications")
    
    def __repr__(self):
        return f'<JoinApplication {self.full_name}>'
    
    def to_dict(self):
        """Convert application object to dictionary for JSON responses"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'photo': self.photo,
            'full_name': self.full_name,
            'date_of_birth': self.date_of_birth,
            'nationality': self.nationality,
            'mobile_number': self.mobile_number,
            'gender': self.gender,
            'full_address': self.full_address,
            'pin_code': self.pin_code,
            'father_name': self.father_name,
            'mother_name': self.mother_name,
            'class_10_qualified': self.class_10_qualified,
            'class_12_qualified': self.class_12_qualified,
            'degree_diploma': self.degree_diploma,
            'english_proficiency': self.english_proficiency,
            'english_level': self.english_level,
            'work_experience': self.work_experience,
            'work_experience_years': self.work_experience_years,
            'job_fields': self.job_fields,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at is not None else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at is not None else None
        }