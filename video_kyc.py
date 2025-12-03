"""
Video KYC Module for HDFC Bank Digital KYC System
Handles video KYC sessions scheduling, management, and WebRTC coordination
"""

import uuid
import random
import string
from datetime import datetime, timedelta

# In-memory storage for active sessions (in production, use Redis or database)
active_sessions = {}
scheduled_sessions = {}

def generate_session_id():
    """Generate a unique session ID for Video KYC"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"VKYC-{timestamp}-{random_part}"

def generate_meeting_code():
    """Generate a short meeting code for easy sharing"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def get_available_time_slots():
    """Get available time slots for the next 24 hours"""
    slots = []
    now = datetime.now()
    
    # Round up to the next 30-minute slot
    minutes = 30 - (now.minute % 30)
    start_time = now + timedelta(minutes=minutes)
    start_time = start_time.replace(second=0, microsecond=0)
    
    # Generate slots for the next 24 hours (every 30 minutes)
    for i in range(48):  # 48 slots in 24 hours
        slot_time = start_time + timedelta(minutes=30 * i)
        
        # Only show slots between 9 AM and 9 PM
        if 9 <= slot_time.hour < 21:
            slots.append({
                'datetime': slot_time.isoformat(),
                'display': slot_time.strftime('%d %b %Y, %I:%M %p'),
                'date': slot_time.strftime('%Y-%m-%d'),
                'time': slot_time.strftime('%H:%M')
            })
    
    return slots

def schedule_video_kyc(application_id, user_id, scheduled_datetime, user_name=None, user_email=None):
    """Schedule a Video KYC session"""
    session_id = generate_session_id()
    meeting_code = generate_meeting_code()
    
    session = {
        'session_id': session_id,
        'meeting_code': meeting_code,
        'application_id': application_id,
        'user_id': user_id,
        'user_name': user_name,
        'user_email': user_email,
        'scheduled_datetime': scheduled_datetime,
        'status': 'scheduled',  # scheduled, waiting, in_progress, completed, cancelled, missed
        'created_at': datetime.now().isoformat(),
        'admin_id': None,
        'admin_name': None,
        'started_at': None,
        'ended_at': None,
        'duration': None,
        'notes': None,
        'verification_result': None,  # approved, rejected, reschedule
        'failure_reason': None
    }
    
    scheduled_sessions[session_id] = session
    return session

def get_session_by_id(session_id):
    """Get a session by its ID"""
    return scheduled_sessions.get(session_id)

def get_session_by_meeting_code(meeting_code):
    """Get a session by its meeting code"""
    for session in scheduled_sessions.values():
        if session['meeting_code'] == meeting_code:
            return session
    return None

def get_sessions_by_application(application_id):
    """Get all sessions for an application"""
    return [s for s in scheduled_sessions.values() if s['application_id'] == application_id]

def get_sessions_by_user(user_id):
    """Get all sessions for a user"""
    return [s for s in scheduled_sessions.values() if s['user_id'] == user_id]

def get_pending_sessions():
    """Get all pending/scheduled sessions for admin"""
    now = datetime.now()
    pending = []
    
    for session in scheduled_sessions.values():
        if session['status'] in ['scheduled', 'waiting']:
            scheduled_time = datetime.fromisoformat(session['scheduled_datetime'])
            # Include sessions that are within 15 minutes of their scheduled time or waiting
            if session['status'] == 'waiting' or abs((scheduled_time - now).total_seconds()) <= 900:
                pending.append(session)
    
    # Sort by scheduled time
    pending.sort(key=lambda x: x['scheduled_datetime'])
    return pending

def get_all_scheduled_sessions():
    """Get all scheduled sessions for admin dashboard"""
    sessions = list(scheduled_sessions.values())
    sessions.sort(key=lambda x: x['scheduled_datetime'], reverse=True)
    return sessions

def user_join_session(session_id):
    """User joins the video KYC session"""
    session = scheduled_sessions.get(session_id)
    if not session:
        return None, "Session not found"
    
    if session['status'] == 'cancelled':
        return None, "Session has been cancelled"
    
    if session['status'] == 'completed':
        return None, "Session has already been completed"
    
    # Check if within the session window (15 minutes before to 30 minutes after)
    scheduled_time = datetime.fromisoformat(session['scheduled_datetime'])
    now = datetime.now()
    time_diff = (scheduled_time - now).total_seconds()
    
    if time_diff > 900:  # More than 15 minutes early
        return None, f"Session hasn't started yet. Please join at {scheduled_time.strftime('%I:%M %p')}"
    
    if time_diff < -1800:  # More than 30 minutes late
        session['status'] = 'missed'
        return None, "Session time has passed. Please reschedule."
    
    # Mark user as waiting
    session['status'] = 'waiting'
    session['user_joined_at'] = datetime.now().isoformat()
    
    return session, None

def admin_join_session(session_id, admin_id, admin_name):
    """Admin joins the video KYC session"""
    session = scheduled_sessions.get(session_id)
    if not session:
        return None, "Session not found"
    
    if session['status'] not in ['scheduled', 'waiting']:
        return None, f"Cannot join session with status: {session['status']}"
    
    session['status'] = 'in_progress'
    session['admin_id'] = admin_id
    session['admin_name'] = admin_name
    session['started_at'] = datetime.now().isoformat()
    
    return session, None

def complete_session(session_id, verification_result, notes=None, failure_reason=None):
    """Complete a video KYC session"""
    session = scheduled_sessions.get(session_id)
    if not session:
        return None, "Session not found"
    
    session['status'] = 'completed'
    session['ended_at'] = datetime.now().isoformat()
    session['verification_result'] = verification_result
    session['notes'] = notes
    session['failure_reason'] = failure_reason
    
    # Calculate duration
    if session['started_at']:
        started = datetime.fromisoformat(session['started_at'])
        ended = datetime.fromisoformat(session['ended_at'])
        session['duration'] = int((ended - started).total_seconds())
    
    return session, None

def cancel_session(session_id, reason=None):
    """Cancel a scheduled session"""
    session = scheduled_sessions.get(session_id)
    if not session:
        return None, "Session not found"
    
    if session['status'] in ['completed', 'in_progress']:
        return None, f"Cannot cancel session with status: {session['status']}"
    
    session['status'] = 'cancelled'
    session['failure_reason'] = reason or "Cancelled by user"
    
    return session, None

def reschedule_session(session_id, new_datetime):
    """Reschedule a session"""
    old_session = scheduled_sessions.get(session_id)
    if not old_session:
        return None, "Session not found"
    
    if old_session['status'] in ['completed', 'in_progress']:
        return None, f"Cannot reschedule session with status: {old_session['status']}"
    
    # Cancel old session
    old_session['status'] = 'cancelled'
    old_session['failure_reason'] = 'Rescheduled'
    
    # Create new session
    new_session = schedule_video_kyc(
        old_session['application_id'],
        old_session['user_id'],
        new_datetime,
        old_session['user_name'],
        old_session['user_email']
    )
    
    return new_session, None

def check_verification_failures(application_id, verification_type, db_cursor=None):
    """
    Check if an application has had 3 or more failures in any verification type
    Returns True if Video KYC should be triggered
    """
    # This will be called from the main app to check failure counts
    # The actual counting will be done using the database
    pass

def get_session_stats():
    """Get statistics about video KYC sessions"""
    stats = {
        'total': len(scheduled_sessions),
        'scheduled': 0,
        'waiting': 0,
        'in_progress': 0,
        'completed': 0,
        'cancelled': 0,
        'missed': 0,
        'approved': 0,
        'rejected': 0
    }
    
    for session in scheduled_sessions.values():
        stats[session['status']] = stats.get(session['status'], 0) + 1
        if session['verification_result'] == 'approved':
            stats['approved'] += 1
        elif session['verification_result'] == 'rejected':
            stats['rejected'] += 1
    
    return stats

# Initialize with some test data for demo purposes
def init_demo_sessions():
    """Initialize demo sessions for testing"""
    pass  # Will be populated when users schedule sessions

print("✅ Video KYC module loaded successfully!")
