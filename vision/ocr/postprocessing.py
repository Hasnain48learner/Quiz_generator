import re

def clean_plate_text(text: str) -> str:
    """
    Cleans raw OCR text:
    - Removes spaces and special characters.
    - Uppercase.
    """
    if not text:
        return ""
        
    cleaned = re.sub(r'[^A-Za-z0-9]', '', text).upper()
    return cleaned

def validate_plate_format(text: str) -> bool:
    if len(text) < 4 or len(text) > 8:
        return False
    return True
