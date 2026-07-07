"""
Input validation utilities
"""
import re
from datetime import date, datetime


def validate_email(email):
    """
    Validate email format
    
    Args:
        email: Email string to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone):
    """
    Validate phone number format
    
    Args:
        phone: Phone string to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not phone:
        return False
    
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)\+]', '', phone)
    
    # Check if it contains only digits and has reasonable length
    return cleaned.isdigit() and 7 <= len(cleaned) <= 15


def validate_date_range(start_date, end_date):
    """
    Validate that end_date is after start_date
    
    Args:
        start_date: Start date
        end_date: End date
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not start_date:
        return False
    
    if end_date and start_date > end_date:
        return False
    
    return True


def validate_positive_number(value):
    """
    Validate that a number is positive
    
    Args:
        value: Number to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        num = float(value)
        return num > 0
    except (TypeError, ValueError):
        return False


def validate_non_negative_number(value):
    """
    Validate that a number is non-negative
    
    Args:
        value: Number to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        num = float(value)
        return num >= 0
    except (TypeError, ValueError):
        return False


def validate_required_fields(data, required_fields):
    """
    Validate that all required fields are present and not empty
    
    Args:
        data: Dictionary of data
        required_fields: List of required field names
        
    Returns:
        tuple: (bool, list) - (is_valid, missing_fields)
    """
    missing = []
    
    for field in required_fields:
        if field not in data or data[field] is None or data[field] == '':
            missing.append(field)
    
    return len(missing) == 0, missing


def validate_choice(value, choices):
    """
    Validate that value is in allowed choices
    
    Args:
        value: Value to validate
        choices: List of allowed values
        
    Returns:
        bool: True if valid, False otherwise
    """
    return value in choices


def sanitize_string(value, max_length=None):
    """
    Sanitize string input
    
    Args:
        value: String to sanitize
        max_length: Maximum allowed length
        
    Returns:
        str: Sanitized string
    """
    if not value:
        return ''
    
    # Convert to string and strip whitespace
    sanitized = str(value).strip()
    
    # Truncate if needed
    if max_length and len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized


def validate_internal_code(code):
    """
    Validate internal material code format
    
    Args:
        code: Code string to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not code:
        return False
    
    # Check format: MAT-XXX-YYY (alphanumeric with hyphens)
    pattern = r'^[A-Z]{3}-\d{3}-[A-Z]{3}$'
    return bool(re.match(pattern, code.upper()))

# Built by Sabo with the help of Bob 
