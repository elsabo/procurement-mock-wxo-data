"""
QR Code generator utility for vouchers
"""
import qrcode
import io
import base64
from datetime import datetime


def generate_qr_code(voucher_id, user_id=None):
    """
    Generate a unique QR code string for a voucher
    
    Args:
        voucher_id: The voucher ID
        user_id: Optional user ID
        
    Returns:
        str: Unique QR code string
    """
    timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    qr_string = f"VCH-{timestamp}-{voucher_id:06d}"
    
    if user_id:
        qr_string += f"-U{user_id}"
    
    return qr_string


def generate_qr_image(data, version=1, box_size=10, border=4):
    """
    Generate QR code image from data
    
    Args:
        data: Data to encode in QR code
        version: QR code version (1-40)
        box_size: Size of each box in pixels
        border: Border size in boxes
        
    Returns:
        str: Base64 encoded PNG image
    """
    # Create QR code instance
    qr = qrcode.QRCode(
        version=version,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=box_size,
        border=border,
    )
    
    # Add data
    qr.add_data(data)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    return f"data:image/png;base64,{img_base64}"


def validate_qr_code(qr_code):
    """
    Validate QR code format
    
    Args:
        qr_code: QR code string to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not qr_code or not isinstance(qr_code, str):
        return False
    
    # Check if it starts with VCH-
    if not qr_code.startswith('VCH-'):
        return False
    
    # Check minimum length
    if len(qr_code) < 20:
        return False
    
    return True

# Built by Sabo with the help of Bob 
