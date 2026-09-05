import re

def validate_email(email):
    """
    Validate email format.
    Returns True if valid, False otherwise.
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username):
    """
    Validate username format (alphanumeric and underscores only).
    Username must be 3-20 characters.
    Returns True if valid, False otherwise.
    """
    pattern = r'^[a-zA-Z0-9_]{3,20}$'
    return re.match(pattern, username) is not None

def validate_rating(rating):
    """
    Validate rating is between 0-10.
    Returns True if valid, False otherwise.
    """
    try:
        rating = float(rating)
        return 0 <= rating <= 10
    except (TypeError, ValueError):
        return False
