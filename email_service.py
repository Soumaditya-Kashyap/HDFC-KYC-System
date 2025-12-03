"""
Email Notification Service for HDFC Digital KYC System
Sends email notifications on KYC status changes
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime

# Email Configuration - Uses environment variables or defaults
EMAIL_CONFIG = {
    'smtp_server': os.environ.get('SMTP_SERVER', 'smtp.gmail.com'),
    'smtp_port': int(os.environ.get('SMTP_PORT', 587)),
    'sender_email': os.environ.get('SENDER_EMAIL', 'hdfc.kyc.demo@gmail.com'),
    'sender_password': os.environ.get('SENDER_PASSWORD', ''),  # App password for Gmail
    'sender_name': 'HDFC Bank Digital KYC'
}

# Track if email is configured
EMAIL_ENABLED = bool(EMAIL_CONFIG['sender_password'])

def get_email_status():
    """Check email service status"""
    return {
        'enabled': EMAIL_ENABLED,
        'smtp_server': EMAIL_CONFIG['smtp_server'],
        'sender_email': EMAIL_CONFIG['sender_email'] if EMAIL_ENABLED else 'Not configured',
        'message': 'Email notifications active' if EMAIL_ENABLED else 'Set SENDER_PASSWORD environment variable to enable'
    }


def send_email(to_email, subject, html_content, text_content=None):
    """
    Send an email notification
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        html_content: HTML body of the email
        text_content: Plain text fallback (optional)
    
    Returns:
        dict with success status and message
    """
    if not EMAIL_ENABLED:
        print(f"📧 [SIMULATION] Email to {to_email}: {subject}")
        return {
            'success': True,
            'simulated': True,
            'message': 'Email simulated (SMTP not configured)'
        }
    
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{EMAIL_CONFIG['sender_name']} <{EMAIL_CONFIG['sender_email']}>"
        msg['To'] = to_email
        
        # Add plain text version
        if text_content:
            part1 = MIMEText(text_content, 'plain')
            msg.attach(part1)
        
        # Add HTML version
        part2 = MIMEText(html_content, 'html')
        msg.attach(part2)
        
        # Send email
        with smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port']) as server:
            server.starttls()
            server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
            server.sendmail(EMAIL_CONFIG['sender_email'], to_email, msg.as_string())
        
        print(f"✅ Email sent to {to_email}: {subject}")
        return {'success': True, 'message': 'Email sent successfully'}
        
    except Exception as e:
        print(f"❌ Email failed: {e}")
        return {'success': False, 'error': str(e)}


# ==================== EMAIL TEMPLATES ====================

def get_base_template(content, title="HDFC Bank Digital KYC"):
    """Base HTML email template with HDFC branding"""
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; background-color: #f5f7fa;">
        <table width="100%" cellpadding="0" cellspacing="0" style="max-width: 600px; margin: 0 auto; background-color: #ffffff;">
            <!-- Header -->
            <tr>
                <td style="background: linear-gradient(135deg, #004c8f 0%, #002855 100%); padding: 30px; text-align: center;">
                    <h1 style="color: #ffffff; margin: 0; font-size: 24px;">
                        🏦 HDFC Bank
                    </h1>
                    <p style="color: #ffffff; margin: 10px 0 0 0; font-size: 14px;">
                        Digital KYC System
                    </p>
                </td>
            </tr>
            
            <!-- Content -->
            <tr>
                <td style="padding: 40px 30px;">
                    {content}
                </td>
            </tr>
            
            <!-- Footer -->
            <tr>
                <td style="background-color: #f8f9fa; padding: 25px 30px; text-align: center; border-top: 1px solid #e9ecef;">
                    <p style="margin: 0 0 10px 0; color: #666; font-size: 12px;">
                        This is an automated message from HDFC Bank Digital KYC System.
                    </p>
                    <p style="margin: 0; color: #999; font-size: 11px;">
                        © 2025 HDFC Bank Ltd. All rights reserved.
                    </p>
                    <p style="margin: 10px 0 0 0; color: #999; font-size: 11px;">
                        For support, contact: kyc.support@hdfcbank.com | 1800-XXX-XXXX
                    </p>
                </td>
            </tr>
        </table>
    </body>
    </html>
    '''


def send_registration_email(to_email, name, application_id):
    """Send email when user registers for KYC"""
    content = f'''
    <h2 style="color: #004c8f; margin: 0 0 20px 0;">Welcome, {name}! 👋</h2>
    
    <p style="color: #333; line-height: 1.6; margin: 0 0 20px 0;">
        Thank you for starting your Digital KYC process with HDFC Bank. 
        Your application has been registered successfully.
    </p>
    
    <div style="background-color: #e7f3ff; border-left: 4px solid #004c8f; padding: 20px; margin: 20px 0; border-radius: 0 8px 8px 0;">
        <p style="margin: 0 0 10px 0; color: #666;">Application ID:</p>
        <p style="margin: 0; font-size: 20px; font-weight: bold; color: #004c8f; font-family: monospace;">
            {application_id}
        </p>
    </div>
    
    <h3 style="color: #004c8f; margin: 30px 0 15px 0;">Next Steps:</h3>
    <ol style="color: #333; line-height: 1.8; padding-left: 20px;">
        <li>📄 Upload your Aadhaar Card</li>
        <li>💳 Upload your PAN Card</li>
        <li>🤳 Take a Live Selfie for face verification</li>
        <li>✅ Review and Submit</li>
    </ol>
    
    <div style="text-align: center; margin: 30px 0;">
        <a href="http://127.0.0.1:5000/aadhaar" style="background-color: #004c8f; color: #ffffff; padding: 15px 40px; text-decoration: none; border-radius: 50px; font-weight: bold; display: inline-block;">
            Continue KYC Process →
        </a>
    </div>
    
    <p style="color: #666; font-size: 14px; margin-top: 30px;">
        <strong>Note:</strong> Complete your KYC within 24 hours to avoid re-verification.
    </p>
    '''
    
    subject = f"🏦 KYC Registration Successful - {application_id}"
    html = get_base_template(content)
    text = f"Welcome {name}! Your KYC application {application_id} has been registered. Please complete the verification process."
    
    return send_email(to_email, subject, html, text)


def send_document_verified_email(to_email, name, doc_type, application_id):
    """Send email when a document is verified"""
    doc_names = {
        'aadhaar': 'Aadhaar Card',
        'pan': 'PAN Card',
        'selfie': 'Live Selfie'
    }
    doc_name = doc_names.get(doc_type, doc_type.upper())
    
    content = f'''
    <h2 style="color: #28a745; margin: 0 0 20px 0;">✅ {doc_name} Verified!</h2>
    
    <p style="color: #333; line-height: 1.6;">
        Hi {name},
    </p>
    
    <p style="color: #333; line-height: 1.6;">
        Great news! Your <strong>{doc_name}</strong> has been successfully verified 
        for application <strong>{application_id}</strong>.
    </p>
    
    <div style="background-color: #d4edda; padding: 20px; border-radius: 10px; margin: 20px 0; text-align: center;">
        <span style="font-size: 40px;">✓</span>
        <p style="margin: 10px 0 0 0; color: #155724; font-weight: bold;">{doc_name} Verified</p>
    </div>
    
    <p style="color: #666; font-size: 14px;">
        Please continue with the remaining verification steps to complete your KYC.
    </p>
    '''
    
    subject = f"✅ {doc_name} Verified - KYC Application {application_id}"
    html = get_base_template(content)
    
    return send_email(to_email, subject, html)


def send_kyc_submitted_email(to_email, name, application_id):
    """Send email when KYC is submitted for review"""
    content = f'''
    <h2 style="color: #004c8f; margin: 0 0 20px 0;">📋 KYC Application Submitted</h2>
    
    <p style="color: #333; line-height: 1.6;">
        Dear {name},
    </p>
    
    <p style="color: #333; line-height: 1.6;">
        Your Digital KYC application has been successfully submitted for review.
    </p>
    
    <div style="background-color: #cce5ff; border-left: 4px solid #004085; padding: 20px; margin: 20px 0; border-radius: 0 8px 8px 0;">
        <p style="margin: 0 0 5px 0; color: #666; font-size: 14px;">Application ID:</p>
        <p style="margin: 0; font-size: 18px; font-weight: bold; color: #004085; font-family: monospace;">
            {application_id}
        </p>
        <p style="margin: 15px 0 0 0; color: #004085;">
            <strong>Status:</strong> Under Review
        </p>
    </div>
    
    <h3 style="color: #004c8f; margin: 30px 0 15px 0;">What happens next?</h3>
    <ul style="color: #333; line-height: 1.8; padding-left: 20px;">
        <li>Our team will review your documents</li>
        <li>Verification typically takes 24-48 hours</li>
        <li>You'll receive an email once verified</li>
    </ul>
    
    <p style="color: #666; font-size: 14px; margin-top: 30px;">
        You can track your application status anytime by logging in to your account.
    </p>
    '''
    
    subject = f"📋 KYC Application Submitted - {application_id}"
    html = get_base_template(content)
    
    return send_email(to_email, subject, html)


def send_kyc_approved_email(to_email, name, application_id):
    """Send email when KYC is approved"""
    content = f'''
    <div style="text-align: center; margin-bottom: 30px;">
        <span style="font-size: 60px;">🎉</span>
    </div>
    
    <h2 style="color: #28a745; margin: 0 0 20px 0; text-align: center;">
        Congratulations! KYC Approved
    </h2>
    
    <p style="color: #333; line-height: 1.6;">
        Dear {name},
    </p>
    
    <p style="color: #333; line-height: 1.6;">
        We are pleased to inform you that your Digital KYC verification has been 
        <strong style="color: #28a745;">APPROVED</strong>.
    </p>
    
    <div style="background-color: #d4edda; padding: 25px; border-radius: 15px; margin: 25px 0; text-align: center;">
        <p style="margin: 0 0 10px 0; color: #155724; font-size: 14px;">Application ID</p>
        <p style="margin: 0 0 15px 0; font-size: 18px; font-weight: bold; color: #155724; font-family: monospace;">
            {application_id}
        </p>
        <p style="margin: 0; padding: 10px 20px; background-color: #28a745; color: white; border-radius: 25px; display: inline-block; font-weight: bold;">
            ✓ VERIFIED
        </p>
    </div>
    
    <h3 style="color: #004c8f; margin: 30px 0 15px 0;">What's Next?</h3>
    <ul style="color: #333; line-height: 1.8; padding-left: 20px;">
        <li>Your account is now fully verified</li>
        <li>You can access all banking services</li>
        <li>Download your KYC certificate from your account</li>
    </ul>
    
    <div style="text-align: center; margin: 30px 0;">
        <a href="http://127.0.0.1:5000/" style="background-color: #28a745; color: #ffffff; padding: 15px 40px; text-decoration: none; border-radius: 50px; font-weight: bold; display: inline-block;">
            Access Your Account →
        </a>
    </div>
    
    <p style="color: #666; font-size: 14px; margin-top: 30px;">
        Thank you for choosing HDFC Bank. We value your trust in us.
    </p>
    '''
    
    subject = f"🎉 KYC Approved! - {application_id}"
    html = get_base_template(content)
    text = f"Congratulations {name}! Your KYC application {application_id} has been approved."
    
    return send_email(to_email, subject, html, text)


def send_kyc_rejected_email(to_email, name, application_id, reason, retries_left=0):
    """Send email when KYC is rejected"""
    retry_section = ""
    if retries_left > 0:
        retry_section = f'''
        <div style="background-color: #fff3cd; padding: 20px; border-radius: 10px; margin: 20px 0;">
            <p style="margin: 0; color: #856404;">
                <strong>⚠️ You have {retries_left} attempt(s) remaining.</strong><br>
                Please review the rejection reason and re-submit corrected documents.
            </p>
        </div>
        
        <div style="text-align: center; margin: 25px 0;">
            <a href="http://127.0.0.1:5000/" style="background-color: #ffc107; color: #333; padding: 15px 40px; text-decoration: none; border-radius: 50px; font-weight: bold; display: inline-block;">
                Retry KYC Process →
            </a>
        </div>
        '''
    else:
        retry_section = '''
        <div style="background-color: #f8d7da; padding: 20px; border-radius: 10px; margin: 20px 0;">
            <p style="margin: 0; color: #721c24;">
                <strong>📹 Video KYC Required</strong><br>
                You have exhausted all retry attempts. Please complete Video KYC for manual verification.
            </p>
        </div>
        
        <div style="text-align: center; margin: 25px 0;">
            <a href="http://127.0.0.1:5000/video-kyc" style="background-color: #dc3545; color: #ffffff; padding: 15px 40px; text-decoration: none; border-radius: 50px; font-weight: bold; display: inline-block;">
                Schedule Video KYC →
            </a>
        </div>
        '''
    
    content = f'''
    <h2 style="color: #dc3545; margin: 0 0 20px 0;">❌ KYC Application Rejected</h2>
    
    <p style="color: #333; line-height: 1.6;">
        Dear {name},
    </p>
    
    <p style="color: #333; line-height: 1.6;">
        We regret to inform you that your Digital KYC application could not be approved at this time.
    </p>
    
    <div style="background-color: #f8d7da; border-left: 4px solid #dc3545; padding: 20px; margin: 20px 0; border-radius: 0 8px 8px 0;">
        <p style="margin: 0 0 5px 0; color: #666; font-size: 14px;">Application ID:</p>
        <p style="margin: 0 0 15px 0; font-size: 16px; font-weight: bold; color: #721c24; font-family: monospace;">
            {application_id}
        </p>
        <p style="margin: 0 0 5px 0; color: #666; font-size: 14px;">Reason for Rejection:</p>
        <p style="margin: 0; color: #721c24; font-weight: 500;">
            {reason}
        </p>
    </div>
    
    {retry_section}
    
    <p style="color: #666; font-size: 14px; margin-top: 30px;">
        If you believe this is an error, please contact our support team.
    </p>
    '''
    
    subject = f"❌ KYC Application Rejected - {application_id}"
    html = get_base_template(content)
    
    return send_email(to_email, subject, html)


def send_video_kyc_scheduled_email(to_email, name, application_id, session_id, scheduled_time):
    """Send email when Video KYC is scheduled"""
    content = f'''
    <h2 style="color: #004c8f; margin: 0 0 20px 0;">📹 Video KYC Scheduled</h2>
    
    <p style="color: #333; line-height: 1.6;">
        Dear {name},
    </p>
    
    <p style="color: #333; line-height: 1.6;">
        Your Video KYC session has been scheduled. Please be available at the scheduled time.
    </p>
    
    <div style="background-color: #e7f3ff; padding: 25px; border-radius: 15px; margin: 25px 0; text-align: center;">
        <p style="margin: 0 0 5px 0; color: #666; font-size: 14px;">Session ID</p>
        <p style="margin: 0 0 15px 0; font-size: 18px; font-weight: bold; color: #004c8f; font-family: monospace;">
            {session_id}
        </p>
        <p style="margin: 0 0 5px 0; color: #666; font-size: 14px;">Scheduled Time</p>
        <p style="margin: 0; font-size: 20px; font-weight: bold; color: #004c8f;">
            📅 {scheduled_time}
        </p>
    </div>
    
    <h3 style="color: #004c8f; margin: 30px 0 15px 0;">Please Keep Ready:</h3>
    <ul style="color: #333; line-height: 1.8; padding-left: 20px;">
        <li>Original Aadhaar Card</li>
        <li>Original PAN Card</li>
        <li>Stable internet connection</li>
        <li>Good lighting and quiet environment</li>
    </ul>
    
    <div style="text-align: center; margin: 30px 0;">
        <a href="http://127.0.0.1:5000/video-kyc" style="background-color: #004c8f; color: #ffffff; padding: 15px 40px; text-decoration: none; border-radius: 50px; font-weight: bold; display: inline-block;">
            Join Video KYC →
        </a>
    </div>
    '''
    
    subject = f"📹 Video KYC Scheduled - {session_id}"
    html = get_base_template(content)
    
    return send_email(to_email, subject, html)


# Test function
if __name__ == "__main__":
    print("=" * 50)
    print("📧 Email Service Status")
    print("=" * 50)
    status = get_email_status()
    for key, value in status.items():
        print(f"  {key}: {value}")
    print("=" * 50)
    
    # Test simulation
    result = send_registration_email(
        "test@example.com", 
        "John Doe", 
        "KYC-20251204-ABC123"
    )
    print(f"\nTest Result: {result}")
