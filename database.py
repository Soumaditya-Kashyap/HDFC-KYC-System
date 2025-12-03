"""
Smart KYC Optimization Engine - Database Models
================================================
Real database with SQLite for storing KYC applications, documents, and verification records.
"""

import sqlite3
import os
from datetime import datetime
import json

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'kyc_database.db')

def get_db_connection():
    """Get database connection with row factory for dict-like access"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize the database with all required tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # =====================================================
    # TABLE 1: Users - Customer registration data
    # =====================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            surname TEXT NOT NULL,
            dob TEXT,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'pending'
        )
    ''')
    
    # =====================================================
    # TABLE 2: KYC Applications - Main KYC tracking
    # =====================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS kyc_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            application_number TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'in_progress',
            current_step TEXT DEFAULT 'registration',
            aadhaar_verified INTEGER DEFAULT 0,
            pan_verified INTEGER DEFAULT 0,
            face_verified INTEGER DEFAULT 0,
            photo_verified INTEGER DEFAULT 0,
            reject_count INTEGER DEFAULT 0,
            face_mismatch_count INTEGER DEFAULT 0,
            doc_fail_count INTEGER DEFAULT 0,
            video_kyc_required INTEGER DEFAULT 0,
            video_kyc_completed INTEGER DEFAULT 0,
            video_kyc_scheduled_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            rejection_reason TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # =====================================================
    # TABLE 3: Aadhaar Records - For verification
    # =====================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS aadhaar_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aadhaar_number TEXT UNIQUE NOT NULL,
            name TEXT,
            dob TEXT,
            gender TEXT,
            address TEXT,
            is_used INTEGER DEFAULT 0
        )
    ''')
    
    # =====================================================
    # TABLE 4: PAN Records - For verification
    # =====================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pan_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pan_number TEXT UNIQUE NOT NULL,
            name TEXT,
            surname_initial TEXT,
            is_used INTEGER DEFAULT 0
        )
    ''')
    
    # =====================================================
    # TABLE 5: Document Uploads - Store document info
    # =====================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            document_type TEXT NOT NULL,
            file_path TEXT NOT NULL,
            extracted_text TEXT,
            extracted_number TEXT,
            verification_status TEXT DEFAULT 'pending',
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            verified_at TIMESTAMP,
            FOREIGN KEY (application_id) REFERENCES kyc_applications(id)
        )
    ''')
    
    # =====================================================
    # TABLE 6: Verification Logs - Audit trail
    # =====================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS verification_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (application_id) REFERENCES kyc_applications(id)
        )
    ''')
    
    # =====================================================
    # TABLE 7: Face Verification - Store face match results
    # =====================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS face_verification (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            document_photo_path TEXT,
            selfie_photo_path TEXT,
            match_score REAL,
            is_matched INTEGER DEFAULT 0,
            verified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (application_id) REFERENCES kyc_applications(id)
        )
    ''')
    
    # =====================================================
    # TABLE 8: Video KYC Sessions - For failed verification fallback
    # =====================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS video_kyc_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            session_id TEXT UNIQUE NOT NULL,
            agent_id TEXT,
            agent_name TEXT,
            scheduled_at TIMESTAMP,
            started_at TIMESTAMP,
            ended_at TIMESTAMP,
            status TEXT DEFAULT 'pending',
            recording_path TEXT,
            verification_result TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (application_id) REFERENCES kyc_applications(id)
        )
    ''')
    
    # Add columns to existing tables if not present (for migration)
    try:
        cursor.execute('ALTER TABLE kyc_applications ADD COLUMN reject_count INTEGER DEFAULT 0')
    except: pass
    try:
        cursor.execute('ALTER TABLE kyc_applications ADD COLUMN face_mismatch_count INTEGER DEFAULT 0')
    except: pass
    try:
        cursor.execute('ALTER TABLE kyc_applications ADD COLUMN doc_fail_count INTEGER DEFAULT 0')
    except: pass
    try:
        cursor.execute('ALTER TABLE kyc_applications ADD COLUMN video_kyc_required INTEGER DEFAULT 0')
    except: pass
    try:
        cursor.execute('ALTER TABLE kyc_applications ADD COLUMN video_kyc_completed INTEGER DEFAULT 0')
    except: pass
    try:
        cursor.execute('ALTER TABLE kyc_applications ADD COLUMN video_kyc_scheduled_at TIMESTAMP')
    except: pass
    
    # Add password column to users table for authentication
    try:
        cursor.execute('ALTER TABLE users ADD COLUMN password_hash TEXT')
    except: pass
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")

def load_sample_aadhaar_data():
    """Load sample Aadhaar numbers from CSV into database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if already loaded
    cursor.execute("SELECT COUNT(*) FROM aadhaar_records")
    if cursor.fetchone()[0] > 0:
        print("ℹ️ Aadhaar data already loaded")
        conn.close()
        return
    
    csv_path = os.path.join(os.path.dirname(__file__), 'Sample-Adhaar-Number.csv')
    
    try:
        with open(csv_path, 'r') as f:
            lines = f.readlines()
        
        count = 0
        for line in lines:
            # Clean the Aadhaar number - remove spaces and dashes
            aadhaar = line.strip().replace('-', '').replace(' ', '')
            
            if len(aadhaar) == 12 and aadhaar.isdigit():
                try:
                    cursor.execute('''
                        INSERT INTO aadhaar_records (aadhaar_number, name, dob, gender, address)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (aadhaar, f'Sample User {count+1}', '1990-01-01', 'M', 'Sample Address'))
                    count += 1
                except sqlite3.IntegrityError:
                    pass  # Skip duplicates
        
        conn.commit()
        print(f"✅ Loaded {count} Aadhaar records")
        
    except FileNotFoundError:
        print("⚠️ Aadhaar CSV not found")
    
    conn.close()

def load_sample_pan_data():
    """Load sample PAN numbers from CSV into database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if already loaded
    cursor.execute("SELECT COUNT(*) FROM pan_records")
    if cursor.fetchone()[0] > 0:
        print("ℹ️ PAN data already loaded")
        conn.close()
        return
    
    csv_path = os.path.join(os.path.dirname(__file__), 'Sample-Pan-Number.csv')
    
    try:
        with open(csv_path, 'r') as f:
            lines = f.readlines()
        
        count = 0
        for line in lines:
            pan = line.strip().upper()
            
            # Validate PAN format: 5 letters + 4 digits + 1 letter
            if len(pan) == 10 and pan[:5].isalpha() and pan[5:9].isdigit() and pan[9].isalpha():
                # 5th letter is surname initial
                surname_initial = pan[4]
                try:
                    cursor.execute('''
                        INSERT INTO pan_records (pan_number, name, surname_initial)
                        VALUES (?, ?, ?)
                    ''', (pan, f'PAN User {count+1}', surname_initial))
                    count += 1
                except sqlite3.IntegrityError:
                    pass  # Skip duplicates
        
        conn.commit()
        print(f"✅ Loaded {count} PAN records")
        
    except FileNotFoundError:
        print("⚠️ PAN CSV not found")
    
    conn.close()

def generate_application_number():
    """Generate unique application number"""
    import random
    import string
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"KYC-{timestamp}-{random_part}"

# =====================================================
# Database Helper Functions
# =====================================================

def create_user(name, mobile, email, dob=None, address=None):
    """Create a new user and return user_id"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Extract surname (first word of name)
    surname = name.split()[0] if name else ''
    
    try:
        cursor.execute('''
            INSERT INTO users (full_name, email, phone, surname, dob, address)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, email, mobile, surname.upper(), dob, address))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        # If email exists, try to get the user
        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        result = cursor.fetchone()
        conn.close()
        if result:
            return result[0]
        return None

def create_kyc_application(user_id):
    """Create a new KYC application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    app_number = generate_application_number()
    
    cursor.execute('''
        INSERT INTO kyc_applications (user_id, application_number)
        VALUES (?, ?)
    ''', (user_id, app_number))
    
    conn.commit()
    conn.close()
    
    return app_number  # Return the application number as the ID

def get_application_by_id(app_id):
    """Get application details"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.*, u.full_name, u.email, u.phone, u.surname
        FROM kyc_applications a
        JOIN users u ON a.user_id = u.id
        WHERE a.id = ?
    ''', (app_id,))
    
    result = cursor.fetchone()
    conn.close()
    
    return dict(result) if result else None

def update_application_status(app_id, **kwargs):
    """Update application with any fields"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Build dynamic update query
    updates = []
    values = []
    for key, value in kwargs.items():
        updates.append(f"{key} = ?")
        values.append(value)
    
    values.append(app_id)
    
    cursor.execute(f'''
        UPDATE kyc_applications
        SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', values)
    
    conn.commit()
    conn.close()

def verify_aadhaar_in_db(aadhaar_number):
    """Check if Aadhaar exists in database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Clean the number
    clean_aadhaar = aadhaar_number.replace('-', '').replace(' ', '')
    
    cursor.execute('SELECT * FROM aadhaar_records WHERE aadhaar_number = ?', (clean_aadhaar,))
    result = cursor.fetchone()
    conn.close()
    
    return dict(result) if result else None

def verify_pan_in_db(pan_number, surname_initial=None):
    """Check if PAN exists and optionally verify surname initial"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    clean_pan = pan_number.upper().strip()
    
    cursor.execute('SELECT * FROM pan_records WHERE pan_number = ?', (clean_pan,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        record = dict(result)
        # If surname_initial provided, verify it matches 5th character
        if surname_initial:
            if clean_pan[4].upper() == surname_initial.upper():
                return record, True  # PAN found and surname matches
            else:
                return record, False  # PAN found but surname doesn't match
        return record, True
    
    return None, False

def save_document(application_id, document_type, file_path, extracted_text=None, extracted_number=None):
    """Save document record - handles both application_number and internal id"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Convert application_number to internal ID if needed
    if isinstance(application_id, str) and application_id.startswith('KYC-'):
        cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (application_id,))
        result = cursor.fetchone()
        if result:
            internal_id = result[0]
        else:
            conn.close()
            return None
    else:
        try:
            internal_id = int(application_id)
        except (ValueError, TypeError):
            cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (str(application_id),))
            result = cursor.fetchone()
            internal_id = result[0] if result else None
            if not internal_id:
                conn.close()
                return None
    
    cursor.execute('''
        INSERT INTO documents (application_id, document_type, file_path, extracted_text, extracted_number)
        VALUES (?, ?, ?, ?, ?)
    ''', (internal_id, document_type, file_path, extracted_text, extracted_number))
    
    conn.commit()
    doc_id = cursor.lastrowid
    conn.close()
    
    return doc_id

def log_verification(application_id, action, details, status):
    """Log verification action for audit trail"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO verification_logs (application_id, action, details, status)
        VALUES (?, ?, ?, ?)
    ''', (application_id, action, details, status))
    
    conn.commit()
    conn.close()

def get_all_applications():
    """Get all KYC applications for admin dashboard"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.*, u.full_name, u.email, u.phone
        FROM kyc_applications a
        JOIN users u ON a.user_id = u.id
        ORDER BY a.created_at DESC
    ''')
    
    results = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in results]

def get_application_documents(app_id):
    """Get all documents for an application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM documents WHERE application_id = ?', (app_id,))
    results = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in results]

def get_verification_logs(app_id):
    """Get verification logs for an application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM verification_logs WHERE application_id = ? ORDER BY created_at DESC', (app_id,))
    results = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in results]

def check_duplicate_aadhaar(aadhaar_number):
    """Check if Aadhaar is already used in another KYC application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    clean_aadhaar = aadhaar_number.replace('-', '').replace(' ', '')
    
    cursor.execute('''
        SELECT d.*, a.status, a.application_number
        FROM documents d
        JOIN kyc_applications a ON d.application_id = a.id
        WHERE d.document_type = 'aadhaar' AND d.extracted_number = ?
    ''', (clean_aadhaar,))
    
    result = cursor.fetchone()
    conn.close()
    
    return dict(result) if result else None

def check_duplicate_pan(pan_number):
    """Check if PAN is already used in another KYC application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    clean_pan = pan_number.upper().strip()
    
    cursor.execute('''
        SELECT d.*, a.status, a.application_number
        FROM documents d
        JOIN kyc_applications a ON d.application_id = a.id
        WHERE d.document_type = 'pan' AND d.extracted_number = ?
    ''', (clean_pan,))
    
    result = cursor.fetchone()
    conn.close()
    
    return dict(result) if result else None

def get_stats():
    """Get dashboard statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stats = {}
    
    # Total applications
    cursor.execute("SELECT COUNT(*) FROM kyc_applications")
    stats['total_applications'] = cursor.fetchone()[0]
    
    # By status
    cursor.execute("SELECT status, COUNT(*) FROM kyc_applications GROUP BY status")
    stats['by_status'] = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Total Aadhaar records
    cursor.execute("SELECT COUNT(*) FROM aadhaar_records")
    stats['total_aadhaar'] = cursor.fetchone()[0]
    
    # Total PAN records
    cursor.execute("SELECT COUNT(*) FROM pan_records")
    stats['total_pan'] = cursor.fetchone()[0]
    
    conn.close()
    return stats

# =====================================================
# Additional Functions Required by app.py
# =====================================================

def get_user_by_mobile(mobile):
    """Get user by mobile number"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE phone = ?', (mobile,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def update_kyc_status(app_id, status):
    """Update KYC application status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE kyc_applications 
        SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE application_number = ? OR id = ?
    ''', (status, app_id, app_id if isinstance(app_id, int) else -1))
    conn.commit()
    conn.close()

def create_verification_log(app_id, action, status, details):
    """Create a verification log entry - handles both application_number and internal id"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Convert application_number to internal ID if needed
    if isinstance(app_id, str) and app_id.startswith('KYC-'):
        cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (app_id,))
        result = cursor.fetchone()
        internal_id = result[0] if result else app_id
    else:
        try:
            internal_id = int(app_id)
        except (ValueError, TypeError):
            cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (str(app_id),))
            result = cursor.fetchone()
            internal_id = result[0] if result else app_id
    
    cursor.execute('''
        INSERT INTO verification_logs (application_id, action, status, details)
        VALUES (?, ?, ?, ?)
    ''', (internal_id, action, status, details))
    conn.commit()
    conn.close()

def get_application_details(app_id):
    """Get full application details including user info"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Try to convert to integer for ID lookup
    try:
        int_id = int(app_id)
    except (ValueError, TypeError):
        int_id = -1
    
    cursor.execute('''
        SELECT a.*, u.full_name as name, u.email, u.phone as mobile, u.dob, u.surname
        FROM kyc_applications a
        JOIN users u ON a.user_id = u.id
        WHERE a.application_number = ? OR a.id = ?
    ''', (str(app_id), int_id))
    result = cursor.fetchone()
    conn.close()
    if result:
        d = dict(result)
        d['app_id'] = d.get('id')  # Keep actual ID
        d['created_at'] = d.get('created_at', 'N/A')
        return d
    return None

def get_documents_by_application(app_id):
    """Get all documents for an application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Try to convert to integer for ID lookup
    try:
        int_id = int(app_id)
    except (ValueError, TypeError):
        int_id = -1
    
    cursor.execute('''
        SELECT d.*, a.application_number FROM documents d
        JOIN kyc_applications a ON d.application_id = a.id
        WHERE a.application_number = ? OR a.id = ?
    ''', (str(app_id), int_id))
    results = cursor.fetchall()
    conn.close()
    docs = []
    for row in results:
        d = dict(row)
        d['doc_type'] = d.get('document_type', 'unknown')
        d['doc_number'] = d.get('extracted_number', 'N/A')
        docs.append(d)
    return docs

def is_aadhaar_duplicate(aadhaar_number):
    """Check if Aadhaar is already registered"""
    clean = aadhaar_number.replace('-', '').replace(' ', '')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*) FROM documents 
        WHERE document_type = 'aadhaar' AND extracted_number = ?
    ''', (clean,))
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0

def is_pan_duplicate(pan_number):
    """Check if PAN is already registered"""
    clean = pan_number.upper().strip()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*) FROM documents 
        WHERE document_type = 'pan' AND extracted_number = ?
    ''', (clean,))
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0

def add_aadhaar_record(aadhaar_number, name, verified=False):
    """Add a new Aadhaar record to database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    clean = aadhaar_number.replace('-', '').replace(' ', '')
    try:
        cursor.execute('''
            INSERT OR IGNORE INTO aadhaar_records (aadhaar_number, name, is_used)
            VALUES (?, ?, ?)
        ''', (clean, name, 1 if verified else 0))
        conn.commit()
    except:
        pass
    conn.close()

def add_pan_record(pan_number, name, verified=False):
    """Add a new PAN record to database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    clean = pan_number.upper().strip()
    try:
        cursor.execute('''
            INSERT OR IGNORE INTO pan_records (pan_number, name, surname_initial, is_used)
            VALUES (?, ?, ?, ?)
        ''', (clean, name, clean[4] if len(clean) >= 5 else '', 1 if verified else 0))
        conn.commit()
    except:
        pass
    conn.close()

def get_aadhaar_by_number(aadhaar_number):
    """Get Aadhaar record by number"""
    clean = aadhaar_number.replace('-', '').replace(' ', '')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM aadhaar_records WHERE aadhaar_number = ?', (clean,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def get_pan_by_number(pan_number):
    """Get PAN record by number"""
    clean = pan_number.upper().strip()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM pan_records WHERE pan_number = ?', (clean,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def save_face_verification(app_id, aadhaar_image_path, selfie_image_path, confidence_score, is_match):
    """Save face verification result"""
    conn = get_db_connection()
    cursor = conn.cursor()
    # Get the numeric application id
    cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (app_id,))
    result = cursor.fetchone()
    numeric_id = result[0] if result else app_id
    
    cursor.execute('''
        INSERT INTO face_verification (application_id, document_photo_path, selfie_photo_path, match_score, is_matched)
        VALUES (?, ?, ?, ?, ?)
    ''', (numeric_id, aadhaar_image_path, selfie_image_path, confidence_score, 1 if is_match else 0))
    conn.commit()
    conn.close()

def load_sample_data():
    """Load all sample data"""
    load_sample_aadhaar_data()
    load_sample_pan_data()

def get_statistics():
    """Get dashboard statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stats = {'total': 0, 'approved': 0, 'pending': 0, 'rejected': 0, 'submitted': 0}
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications")
    stats['total'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE status = 'approved'")
    stats['approved'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE status = 'rejected'")
    stats['rejected'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE status = 'submitted'")
    stats['submitted'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE status NOT IN ('approved', 'rejected', 'submitted')")
    stats['pending'] = cursor.fetchone()[0]
    
    conn.close()
    return stats


def get_analytics_data():
    """Get comprehensive analytics data for dashboard"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    analytics = {}
    
    # Basic stats
    cursor.execute("SELECT COUNT(*) FROM kyc_applications")
    analytics['total_applications'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE status = 'approved'")
    analytics['approved'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE status = 'rejected'")
    analytics['rejected'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE status = 'submitted'")
    analytics['pending_review'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE status = 'in_progress'")
    analytics['in_progress'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE video_kyc_required = 1")
    analytics['video_kyc_required'] = cursor.fetchone()[0]
    
    # Calculate rates
    total = analytics['total_applications'] or 1
    analytics['approval_rate'] = round((analytics['approved'] / total) * 100, 1)
    analytics['rejection_rate'] = round((analytics['rejected'] / total) * 100, 1)
    analytics['completion_rate'] = round(((analytics['approved'] + analytics['rejected']) / total) * 100, 1)
    
    # Applications by date (last 7 days)
    cursor.execute('''
        SELECT DATE(created_at) as date, COUNT(*) as count 
        FROM kyc_applications 
        WHERE created_at >= DATE('now', '-7 days')
        GROUP BY DATE(created_at)
        ORDER BY date
    ''')
    daily_apps = cursor.fetchall()
    analytics['daily_applications'] = [{'date': row[0], 'count': row[1]} for row in daily_apps]
    
    # Status breakdown for pie chart
    cursor.execute('''
        SELECT status, COUNT(*) as count 
        FROM kyc_applications 
        GROUP BY status
    ''')
    status_breakdown = cursor.fetchall()
    analytics['status_breakdown'] = [{'status': row[0], 'count': row[1]} for row in status_breakdown]
    
    # Verification success rates
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE aadhaar_verified = 1")
    analytics['aadhaar_verified'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE pan_verified = 1")
    analytics['pan_verified'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE face_verified = 1")
    analytics['face_verified'] = cursor.fetchone()[0]
    
    # Recent activity (last 10 logs)
    cursor.execute('''
        SELECT v.*, a.application_number 
        FROM verification_logs v
        LEFT JOIN kyc_applications a ON v.application_id = a.id
        ORDER BY v.created_at DESC 
        LIMIT 10
    ''')
    recent_logs = cursor.fetchall()
    analytics['recent_activity'] = [dict(row) for row in recent_logs]
    
    # Average processing time (for completed applications)
    cursor.execute('''
        SELECT AVG(julianday(updated_at) - julianday(created_at)) as avg_days
        FROM kyc_applications 
        WHERE status IN ('approved', 'rejected')
    ''')
    avg_time = cursor.fetchone()[0]
    analytics['avg_processing_days'] = round(avg_time, 2) if avg_time else 0
    
    # Today's stats
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE DATE(created_at) = DATE('now')")
    analytics['today_applications'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM kyc_applications WHERE DATE(updated_at) = DATE('now') AND status = 'approved'")
    analytics['today_approved'] = cursor.fetchone()[0]
    
    # User count
    cursor.execute("SELECT COUNT(*) FROM users")
    analytics['total_users'] = cursor.fetchone()[0]
    
    conn.close()
    return analytics

def approve_application(app_id):
    """Approve a KYC application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE kyc_applications 
        SET status = 'approved', updated_at = CURRENT_TIMESTAMP 
        WHERE application_number = ? OR id = ?
    ''', (app_id, int(app_id) if str(app_id).isdigit() else -1))
    conn.commit()
    conn.close()
    return True

def reject_application(app_id, reason='No reason provided'):
    """Reject a KYC application with reason - tracks retry count"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get current reject count
    cursor.execute('''
        SELECT reject_count, application_number FROM kyc_applications 
        WHERE application_number = ? OR id = ?
    ''', (app_id, int(app_id) if str(app_id).isdigit() else -1))
    result = cursor.fetchone()
    
    if not result:
        conn.close()
        return {'success': False, 'error': 'Application not found'}
    
    current_count = result[0] or 0
    new_count = current_count + 1
    app_number = result[1]
    
    # Check if this is the 3rd rejection - require Video KYC
    if new_count >= 3:
        cursor.execute('''
            UPDATE kyc_applications 
            SET status = 'video_kyc_required', 
                rejection_reason = ?, 
                reject_count = ?,
                video_kyc_required = 1,
                updated_at = CURRENT_TIMESTAMP 
            WHERE application_number = ? OR id = ?
        ''', (reason, new_count, app_id, int(app_id) if str(app_id).isdigit() else -1))
        conn.commit()
        conn.close()
        return {
            'success': True, 
            'reject_count': new_count,
            'video_kyc_required': True,
            'message': 'Maximum rejections reached. Video KYC required.'
        }
    else:
        cursor.execute('''
            UPDATE kyc_applications 
            SET status = 'rejected', 
                rejection_reason = ?, 
                reject_count = ?,
                updated_at = CURRENT_TIMESTAMP 
            WHERE application_number = ? OR id = ?
        ''', (reason, new_count, app_id, int(app_id) if str(app_id).isdigit() else -1))
        conn.commit()
        conn.close()
        return {
            'success': True,
            'reject_count': new_count,
            'video_kyc_required': False,
            'retries_left': 3 - new_count,
            'message': f'Application rejected. {3 - new_count} retries remaining.'
        }

def increment_face_mismatch(app_id):
    """Increment face mismatch counter - triggers video KYC after 3 failures"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT face_mismatch_count FROM kyc_applications 
        WHERE application_number = ? OR id = ?
    ''', (app_id, int(app_id) if str(app_id).isdigit() else -1))
    result = cursor.fetchone()
    
    if not result:
        conn.close()
        return {'success': False, 'error': 'Application not found'}
    
    current_count = result[0] or 0
    new_count = current_count + 1
    
    if new_count >= 3:
        cursor.execute('''
            UPDATE kyc_applications 
            SET face_mismatch_count = ?,
                video_kyc_required = 1,
                status = 'video_kyc_required',
                updated_at = CURRENT_TIMESTAMP 
            WHERE application_number = ? OR id = ?
        ''', (new_count, app_id, int(app_id) if str(app_id).isdigit() else -1))
        conn.commit()
        conn.close()
        return {
            'success': True,
            'count': new_count,
            'video_kyc_required': True,
            'message': 'Face verification failed 3 times. Video KYC required.'
        }
    else:
        cursor.execute('''
            UPDATE kyc_applications 
            SET face_mismatch_count = ?,
                updated_at = CURRENT_TIMESTAMP 
            WHERE application_number = ? OR id = ?
        ''', (new_count, app_id, int(app_id) if str(app_id).isdigit() else -1))
        conn.commit()
        conn.close()
        return {
            'success': True,
            'count': new_count,
            'video_kyc_required': False,
            'retries_left': 3 - new_count,
            'message': f'Face mismatch. {3 - new_count} retries remaining.'
        }

def increment_doc_fail(app_id):
    """Increment document verification failure counter"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT doc_fail_count FROM kyc_applications 
        WHERE application_number = ? OR id = ?
    ''', (app_id, int(app_id) if str(app_id).isdigit() else -1))
    result = cursor.fetchone()
    
    if not result:
        conn.close()
        return {'success': False, 'error': 'Application not found'}
    
    current_count = result[0] or 0
    new_count = current_count + 1
    
    if new_count >= 3:
        cursor.execute('''
            UPDATE kyc_applications 
            SET doc_fail_count = ?,
                video_kyc_required = 1,
                status = 'video_kyc_required',
                updated_at = CURRENT_TIMESTAMP 
            WHERE application_number = ? OR id = ?
        ''', (new_count, app_id, int(app_id) if str(app_id).isdigit() else -1))
        conn.commit()
        conn.close()
        return {
            'success': True,
            'count': new_count,
            'video_kyc_required': True,
            'message': 'Document verification failed 3 times. Video KYC required.'
        }
    else:
        cursor.execute('''
            UPDATE kyc_applications 
            SET doc_fail_count = ?,
                updated_at = CURRENT_TIMESTAMP 
            WHERE application_number = ? OR id = ?
        ''', (new_count, app_id, int(app_id) if str(app_id).isdigit() else -1))
        conn.commit()
        conn.close()
        return {
            'success': True,
            'count': new_count,
            'video_kyc_required': False,
            'retries_left': 3 - new_count
        }

def create_video_kyc_session(app_id):
    """Create a new video KYC session"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get numeric application id
    cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (app_id,))
    result = cursor.fetchone()
    numeric_id = result[0] if result else None
    
    if not numeric_id:
        conn.close()
        return None
    
    import uuid
    session_id = f"VKY-{uuid.uuid4().hex[:8].upper()}"
    
    cursor.execute('''
        INSERT INTO video_kyc_sessions (application_id, session_id, status)
        VALUES (?, ?, 'pending')
    ''', (numeric_id, session_id))
    
    # Update application status
    cursor.execute('''
        UPDATE kyc_applications 
        SET video_kyc_required = 1, status = 'video_kyc_required'
        WHERE id = ?
    ''', (numeric_id,))
    
    conn.commit()
    conn.close()
    return session_id

def complete_video_kyc(session_id, result='approved', notes=''):
    """Complete a video KYC session"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE video_kyc_sessions 
        SET status = 'completed', verification_result = ?, notes = ?, ended_at = CURRENT_TIMESTAMP
        WHERE session_id = ?
    ''', (result, notes, session_id))
    
    # Get application id
    cursor.execute('SELECT application_id FROM video_kyc_sessions WHERE session_id = ?', (session_id,))
    app_result = cursor.fetchone()
    
    if app_result:
        app_id = app_result[0]
        new_status = 'approved' if result == 'approved' else 'rejected'
        cursor.execute('''
            UPDATE kyc_applications 
            SET status = ?, video_kyc_completed = 1, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (new_status, app_id))
    
    conn.commit()
    conn.close()
    return True

def get_video_kyc_session(app_id):
    """Get video KYC session for an application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (app_id,))
    result = cursor.fetchone()
    numeric_id = result[0] if result else -1
    
    cursor.execute('''
        SELECT * FROM video_kyc_sessions 
        WHERE application_id = ? 
        ORDER BY created_at DESC LIMIT 1
    ''', (numeric_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def get_retry_info(app_id):
    """Get retry counts for an application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT reject_count, face_mismatch_count, doc_fail_count, video_kyc_required
        FROM kyc_applications 
        WHERE application_number = ? OR id = ?
    ''', (app_id, int(app_id) if str(app_id).isdigit() else -1))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {
            'reject_count': result[0] or 0,
            'face_mismatch_count': result[1] or 0,
            'doc_fail_count': result[2] or 0,
            'video_kyc_required': bool(result[3])
        }
    return None

def get_verification_logs_by_app(app_id):
    """Get verification logs for an application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Handle both application_number and integer ID
    try:
        numeric_id = int(app_id)
    except (ValueError, TypeError):
        cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (str(app_id),))
        result = cursor.fetchone()
        numeric_id = result[0] if result else -1
    
    cursor.execute('''
        SELECT * FROM verification_logs 
        WHERE application_id = ? 
        ORDER BY created_at DESC
    ''', (numeric_id,))
    results = cursor.fetchall()
    conn.close()
    return [dict(row) for row in results]

def get_face_verification_by_app(app_id):
    """Get face verification result for an application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Handle both application_number and integer ID
    try:
        numeric_id = int(app_id)
    except (ValueError, TypeError):
        cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (str(app_id),))
        result = cursor.fetchone()
        numeric_id = result[0] if result else -1
    
    cursor.execute('SELECT * FROM face_verification WHERE application_id = ?', (numeric_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def get_full_application_details(app_id):
    """Get complete application details with all related data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get application with user info
    cursor.execute('''
        SELECT 
            a.id as app_db_id,
            a.application_number,
            a.status,
            a.current_step,
            a.aadhaar_verified,
            a.pan_verified,
            a.face_verified,
            a.created_at,
            a.updated_at,
            a.rejection_reason,
            u.full_name as name,
            u.email,
            u.phone as mobile,
            u.dob,
            u.surname
        FROM kyc_applications a
        JOIN users u ON a.user_id = u.id
        WHERE a.application_number = ? OR a.id = ?
    ''', (app_id, int(app_id) if str(app_id).isdigit() else -1))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        app_data = dict(result)
        app_data['id'] = app_data.get('application_number', str(app_data.get('app_db_id', '')))
        return app_data
    return None


# =====================================================
# USER AUTHENTICATION FUNCTIONS
# =====================================================

def create_user_with_password(full_name, email, phone, surname, password_hash, dob=None, address=None):
    """Create a new user with password for login"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO users (full_name, email, phone, surname, password_hash, dob, address)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (full_name, email, phone, surname, password_hash, dob, address))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return {'success': True, 'user_id': user_id}
    except sqlite3.IntegrityError:
        conn.close()
        return {'success': False, 'error': 'Email already registered'}

def get_user_by_email(email):
    """Get user by email for login"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def update_user_password(user_id, password_hash):
    """Update user password"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE users SET password_hash = ? WHERE id = ?
    ''', (password_hash, user_id))
    conn.commit()
    conn.close()

def get_user_kyc_applications(user_id):
    """Get all KYC applications for a user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM kyc_applications 
        WHERE user_id = ?
        ORDER BY created_at DESC
    ''', (user_id,))
    results = cursor.fetchall()
    conn.close()
    return [dict(row) for row in results]

def get_latest_user_application(user_id):
    """Get the latest KYC application for a user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM kyc_applications 
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 1
    ''', (user_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def can_user_start_new_kyc(user_id):
    """Check if user can start a new KYC application"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check for approved application
    cursor.execute('''
        SELECT COUNT(*) FROM kyc_applications 
        WHERE user_id = ? AND status = 'approved'
    ''', (user_id,))
    if cursor.fetchone()[0] > 0:
        conn.close()
        return {'can_start': False, 'reason': 'You already have an approved KYC'}
    
    # Check for in-progress or pending application
    cursor.execute('''
        SELECT id, application_number, status, current_step FROM kyc_applications 
        WHERE user_id = ? AND status IN ('in_progress', 'pending_review', 'submitted')
        ORDER BY created_at DESC LIMIT 1
    ''', (user_id,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {
            'can_start': False, 
            'reason': 'You have an application in progress',
            'existing_app': dict(result)
        }
    
    return {'can_start': True}

def get_user_kyc_status(user_id):
    """Get comprehensive KYC status for user dashboard"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get latest application
    cursor.execute('''
        SELECT * FROM kyc_applications 
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 1
    ''', (user_id,))
    app = cursor.fetchone()
    
    if not app:
        conn.close()
        return {
            'has_application': False,
            'status': 'not_started',
            'message': 'Start your KYC verification'
        }
    
    app_dict = dict(app)
    status = app_dict['status']
    
    # Calculate retries remaining
    reject_count = app_dict.get('reject_count', 0) or 0
    retries_remaining = max(0, 3 - reject_count)
    
    status_info = {
        'has_application': True,
        'application_id': app_dict['application_number'],
        'app_db_id': app_dict['id'],
        'status': status,
        'current_step': app_dict.get('current_step', 'registration'),
        'aadhaar_verified': app_dict.get('aadhaar_verified', 0),
        'pan_verified': app_dict.get('pan_verified', 0),
        'face_verified': app_dict.get('face_verified', 0),
        'reject_count': reject_count,
        'retries_remaining': retries_remaining,
        'video_kyc_required': app_dict.get('video_kyc_required', 0),
        'video_kyc_completed': app_dict.get('video_kyc_completed', 0),
        'rejection_reason': app_dict.get('rejection_reason'),
        'created_at': app_dict.get('created_at'),
        'updated_at': app_dict.get('updated_at')
    }
    
    # Add status message
    if status == 'approved':
        status_info['message'] = '✅ KYC Approved! You can now access all banking services.'
        status_info['can_resume'] = False
    elif status == 'rejected':
        if retries_remaining > 0:
            status_info['message'] = f'❌ KYC Rejected. {retries_remaining} attempts remaining. Please re-submit.'
            status_info['can_resume'] = True
        else:
            status_info['message'] = '❌ Maximum attempts reached. Video KYC required.'
            status_info['can_resume'] = False
    elif status == 'video_kyc_required':
        status_info['message'] = '📹 Please complete Video KYC verification.'
        status_info['can_resume'] = False
    elif status == 'submitted' or status == 'pending_review':
        status_info['message'] = '⏳ KYC submitted. Waiting for admin review.'
        status_info['can_resume'] = False
    elif status == 'in_progress':
        step = app_dict.get('current_step', 'registration')
        status_info['message'] = f'🔄 KYC in progress. Current step: {step}'
        status_info['can_resume'] = True
    else:
        status_info['message'] = 'Continue your KYC verification'
        status_info['can_resume'] = True
    
    conn.close()
    return status_info


def migrate_documents_to_internal_ids():
    """Fix documents that were saved with application_number instead of internal id"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get all documents with non-numeric application_id (these are application_numbers)
    cursor.execute('SELECT id, application_id FROM documents')
    docs = cursor.fetchall()
    
    fixed_count = 0
    for doc in docs:
        doc_id = doc[0]
        app_id_value = doc[1]
        
        # Check if it's a string application_number
        if isinstance(app_id_value, str) or (isinstance(app_id_value, int) == False):
            try:
                # Check if it's actually an application_number
                cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (str(app_id_value),))
                result = cursor.fetchone()
                if result:
                    internal_id = result[0]
                    cursor.execute('UPDATE documents SET application_id = ? WHERE id = ?', (internal_id, doc_id))
                    fixed_count += 1
            except:
                pass
    
    # Also fix verification_logs
    cursor.execute('SELECT id, application_id FROM verification_logs')
    logs = cursor.fetchall()
    
    for log in logs:
        log_id = log[0]
        app_id_value = log[1]
        
        if isinstance(app_id_value, str) or (isinstance(app_id_value, int) == False):
            try:
                cursor.execute('SELECT id FROM kyc_applications WHERE application_number = ?', (str(app_id_value),))
                result = cursor.fetchone()
                if result:
                    internal_id = result[0]
                    cursor.execute('UPDATE verification_logs SET application_id = ? WHERE id = ?', (internal_id, log_id))
                    fixed_count += 1
            except:
                pass
    
    conn.commit()
    conn.close()
    print(f"✅ Migrated {fixed_count} records to use internal IDs")
    return fixed_count


# Initialize when module is imported
if __name__ == "__main__":
    init_database()
    migrate_documents_to_internal_ids()
    load_sample_aadhaar_data()
    load_sample_pan_data()
