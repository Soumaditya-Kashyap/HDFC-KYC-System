"""
OCR Processing Module for HDFC Digital KYC System
Extracts text from Aadhaar and PAN card images using Tesseract OCR
"""

import re
import os
import base64
from io import BytesIO

try:
    import pytesseract
    from PIL import Image, ImageEnhance, ImageFilter
    import cv2
    import numpy as np
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️ OCR libraries not fully installed. Install: pip install pytesseract pillow opencv-python")

# Configure Tesseract path for Windows
TESSERACT_PATHS = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    r'C:\Tesseract-OCR\tesseract.exe',
]

TESSERACT_INSTALLED = False

if OCR_AVAILABLE:
    for path in TESSERACT_PATHS:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            TESSERACT_INSTALLED = True
            print(f"✅ Tesseract OCR found at: {path}")
            break
    
    if not TESSERACT_INSTALLED:
        print("⚠️ Tesseract OCR not found. Please install from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("   After installation, the default path is: C:\\Program Files\\Tesseract-OCR\\tesseract.exe")


def preprocess_image_for_ocr(image):
    """
    Preprocess image to improve OCR accuracy
    - Convert to grayscale
    - Apply denoising
    - Enhance contrast
    - Apply thresholding
    """
    if not OCR_AVAILABLE:
        return image
    
    # Convert PIL Image to numpy array
    img_array = np.array(image)
    
    # Convert to grayscale if needed
    if len(img_array.shape) == 3:
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    else:
        gray = img_array
    
    # Resize if image is too small
    height, width = gray.shape
    if width < 800:
        scale = 800 / width
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    
    # Apply bilateral filter to reduce noise while keeping edges sharp
    denoised = cv2.bilateralFilter(gray, 11, 17, 17)
    
    # Enhance contrast using CLAHE
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    contrast_enhanced = clahe.apply(denoised)
    
    # Convert back to PIL Image
    return Image.fromarray(contrast_enhanced)


def extract_text_from_image(image_data, is_base64=True):
    """
    Extract text from image using Tesseract OCR with multiple strategies
    
    Args:
        image_data: Base64 encoded image string or file path
        is_base64: Whether the input is base64 encoded
    
    Returns:
        dict with extracted text and confidence
    """
    if not OCR_AVAILABLE:
        return {
            'success': False,
            'error': 'OCR libraries not installed',
            'raw_text': '',
            'confidence': 0
        }
    
    if not TESSERACT_INSTALLED:
        return {
            'success': False,
            'error': 'Tesseract OCR not installed. Please install from https://github.com/UB-Mannheim/tesseract/wiki',
            'raw_text': '',
            'confidence': 0
        }
    
    try:
        # Load image
        if is_base64:
            # Remove data URL prefix if present
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            image_bytes = base64.b64decode(image_data)
            image = Image.open(BytesIO(image_bytes))
        else:
            image = Image.open(image_data)
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Try multiple OCR strategies
        all_text = []
        best_confidence = 0
        
        # Strategy 1: Original image with custom config
        custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz:/.- '
        try:
            text1 = pytesseract.image_to_string(image, config=custom_config)
            all_text.append(text1)
        except:
            pass
        
        # Strategy 2: Preprocessed image
        processed_image = preprocess_image_for_ocr(image)
        try:
            text2 = pytesseract.image_to_string(processed_image, config=custom_config)
            all_text.append(text2)
        except:
            pass
        
        # Strategy 3: Try with different PSM mode (single block)
        try:
            text3 = pytesseract.image_to_string(processed_image, config='--oem 3 --psm 4')
            all_text.append(text3)
        except:
            pass
        
        # Strategy 4: Digits only mode for number extraction
        try:
            text4 = pytesseract.image_to_string(processed_image, config='--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789 ')
            all_text.append(text4)
        except:
            pass
        
        # Combine all extracted text
        raw_text = '\n'.join(all_text)
        
        # Get confidence from the preprocessed image
        try:
            ocr_data = pytesseract.image_to_data(processed_image, output_type=pytesseract.Output.DICT)
            confidences = [int(conf) for conf in ocr_data['conf'] if int(conf) > 0]
            best_confidence = sum(confidences) / len(confidences) if confidences else 0
        except:
            best_confidence = 50  # Default if can't get confidence
        
        return {
            'success': True,
            'raw_text': raw_text.strip(),
            'confidence': round(best_confidence, 2),
            'words': [w for w in raw_text.split() if w.strip()]
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'raw_text': '',
            'confidence': 0
        }


def extract_aadhaar_details(image_data, is_base64=True):
    """
    Extract Aadhaar card details from image
    
    Returns:
        dict with aadhaar_number, name, dob, gender, address
    """
    result = {
        'success': False,
        'aadhaar_number': None,
        'name': None,
        'dob': None,
        'gender': None,
        'address': None,
        'raw_text': '',
        'confidence': 0,
        'error': None
    }
    
    # Extract raw text
    ocr_result = extract_text_from_image(image_data, is_base64)
    
    if not ocr_result['success']:
        result['error'] = ocr_result.get('error', 'OCR failed')
        return result
    
    raw_text = ocr_result['raw_text']
    result['raw_text'] = raw_text
    result['confidence'] = ocr_result['confidence']
    
    print(f"[OCR DEBUG] Raw text extracted:\n{raw_text[:500]}")  # Debug log
    
    # Extract Aadhaar number with multiple patterns
    # Aadhaar is 12 digits, may have spaces, hyphens, or be split across lines
    aadhaar_patterns = [
        r'(\d{4}\s*\d{4}\s*\d{4})',           # With spaces
        r'(\d{4}-\d{4}-\d{4})',                # With hyphens
        r'(\d{4}\s+\d{4}\s+\d{4})',            # With multiple spaces
        r'(\d{12})',                           # Without separator
        r'(\d{4})\s*(\d{4})\s*(\d{4})',        # Capture groups
    ]
    
    # Also look for patterns in cleaned text (remove all non-digits, then find 12-digit sequences)
    digits_only = re.sub(r'\D', '', raw_text)
    
    # Find all 12-digit sequences that start with 2-9
    twelve_digit_matches = re.findall(r'[2-9]\d{11}', digits_only)
    
    # Try standard patterns first
    for pattern in aadhaar_patterns:
        matches = re.findall(pattern, raw_text)
        for match in matches:
            if isinstance(match, tuple):
                aadhaar = ''.join(match)
            else:
                aadhaar = match
            # Clean and validate
            clean_aadhaar = re.sub(r'[\s\-]', '', aadhaar)
            if len(clean_aadhaar) == 12 and clean_aadhaar.isdigit():
                # Check first digit is 2-9 (valid Aadhaar)
                if clean_aadhaar[0] in '23456789':
                    result['aadhaar_number'] = clean_aadhaar
                    print(f"[OCR DEBUG] Found Aadhaar via pattern: {clean_aadhaar}")
                    break
        if result['aadhaar_number']:
            break
    
    # If not found, try the digit-only extraction
    if not result['aadhaar_number'] and twelve_digit_matches:
        result['aadhaar_number'] = twelve_digit_matches[0]
        print(f"[OCR DEBUG] Found Aadhaar via digit extraction: {twelve_digit_matches[0]}")
    
    # Extract DOB (various formats)
    dob_patterns = [
        r'DOB\s*[:\-]?\s*(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})',
        r'Date\s+of\s+Birth\s*[:\-]?\s*(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})',
        r'D[O0]B\s*[:\-]?\s*(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})',
        r'(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})',
        r'Year\s+of\s+Birth\s*[:\-]?\s*(\d{4})'
    ]
    
    for pattern in dob_patterns:
        match = re.search(pattern, raw_text, re.IGNORECASE)
        if match:
            result['dob'] = match.group(1)
            break
    
    # Extract Gender
    gender_match = re.search(r'\b(MALE|FEMALE|male|female|Male|Female|पुरुष|महिला|M|F)\b', raw_text)
    if gender_match:
        gender = gender_match.group(1).upper()
        if gender in ['MALE', 'M', 'पुरुष']:
            result['gender'] = 'MALE'
        elif gender in ['FEMALE', 'F', 'महिला']:
            result['gender'] = 'FEMALE'
    
    # Extract Name (usually after "Name" or on specific lines)
    lines = raw_text.split('\n')
    for i, line in enumerate(lines):
        line = line.strip()
        # Look for name patterns
        if re.match(r'^[A-Z][a-z]+\s+[A-Z][a-z]+', line):
            # Likely a name (First Last format)
            if not any(kw in line.lower() for kw in ['government', 'india', 'aadhaar', 'unique', 'authority', 'dob', 'male', 'female']):
                result['name'] = line
                break
    
    # If we found at least the Aadhaar number, consider it successful
    if result['aadhaar_number']:
        result['success'] = True
    else:
        result['error'] = 'Could not extract Aadhaar number from image. Please ensure the card is clearly visible and try again.'
    
    return result


def extract_pan_details(image_data, is_base64=True):
    """
    Extract PAN card details from image
    
    Returns:
        dict with pan_number, name, father_name, dob
    """
    result = {
        'success': False,
        'pan_number': None,
        'name': None,
        'father_name': None,
        'dob': None,
        'raw_text': '',
        'confidence': 0,
        'error': None
    }
    
    # Extract raw text
    ocr_result = extract_text_from_image(image_data, is_base64)
    
    if not ocr_result['success']:
        result['error'] = ocr_result.get('error', 'OCR failed')
        return result
    
    raw_text = ocr_result['raw_text']
    result['raw_text'] = raw_text
    result['confidence'] = ocr_result['confidence']
    
    # Extract PAN number (format: ABCDE1234F)
    pan_pattern = r'\b([A-Z]{5}\d{4}[A-Z])\b'
    match = re.search(pan_pattern, raw_text.upper())
    if match:
        result['pan_number'] = match.group(1)
    
    # Extract DOB
    dob_patterns = [
        r'(\d{2}[/\-]\d{2}[/\-]\d{4})',
        r'Date\s*of\s*Birth\s*[:\-]?\s*(\d{2}[/\-]\d{2}[/\-]\d{4})'
    ]
    
    for pattern in dob_patterns:
        match = re.search(pattern, raw_text, re.IGNORECASE)
        if match:
            result['dob'] = match.group(1)
            break
    
    # Extract names from lines
    lines = [l.strip() for l in raw_text.split('\n') if l.strip()]
    
    # PAN cards typically have name and father's name in specific positions
    name_candidates = []
    for line in lines:
        # Skip lines with known keywords
        if any(kw in line.upper() for kw in ['INCOME', 'TAX', 'GOVT', 'INDIA', 'PERMANENT', 'ACCOUNT', 'NUMBER', 'SIGNATURE']):
            continue
        # Check if line looks like a name (all caps, multiple words)
        if re.match(r'^[A-Z\s]+$', line) and len(line.split()) >= 2:
            name_candidates.append(line)
    
    if len(name_candidates) >= 1:
        result['name'] = name_candidates[0]
    if len(name_candidates) >= 2:
        result['father_name'] = name_candidates[1]
    
    # If we found at least the PAN number, consider it successful
    if result['pan_number']:
        result['success'] = True
    else:
        result['error'] = 'Could not extract PAN number from image'
    
    return result


def validate_extracted_aadhaar(aadhaar_number):
    """Validate extracted Aadhaar using Verhoeff algorithm"""
    if not aadhaar_number or len(aadhaar_number) != 12:
        return False
    
    # Verhoeff tables
    d = [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
        [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
        [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
        [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
        [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
        [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
        [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
        [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
        [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
    ]
    
    p = [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
        [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
        [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
        [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
        [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
        [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
        [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]
    ]
    
    try:
        c = 0
        reversed_aadhaar = aadhaar_number[::-1]
        for i, digit in enumerate(reversed_aadhaar):
            c = d[c][p[i % 8][int(digit)]]
        return c == 0
    except:
        return False


def validate_extracted_pan(pan_number):
    """Validate extracted PAN format"""
    if not pan_number or len(pan_number) != 10:
        return False
    
    pattern = r'^[A-Z]{5}\d{4}[A-Z]$'
    return bool(re.match(pattern, pan_number))


# Quick test function
def test_ocr():
    """Test OCR functionality"""
    print("\n" + "="*50)
    print("🔍 OCR Module Status Check")
    print("="*50)
    print(f"✅ OCR Libraries: {'Installed' if OCR_AVAILABLE else '❌ Not Installed'}")
    print(f"✅ Tesseract OCR: {'Installed' if TESSERACT_INSTALLED else '❌ Not Found'}")
    
    if not TESSERACT_INSTALLED:
        print("\n📥 To install Tesseract OCR on Windows:")
        print("   1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("   2. Run the installer (tesseract-ocr-w64-setup-xxx.exe)")
        print("   3. Install to default location: C:\\Program Files\\Tesseract-OCR")
        print("   4. Restart the application")
    
    print("="*50)
    return OCR_AVAILABLE and TESSERACT_INSTALLED


if __name__ == "__main__":
    test_ocr()
