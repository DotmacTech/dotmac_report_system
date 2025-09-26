from datetime import datetime

def format_duration(seconds):
    """Format duration in seconds to human readable format"""
    if not seconds:
        return "N/A"
    
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    remaining_seconds = seconds % 60
    
    if hours > 0:
        return f"{hours}h {minutes}m {remaining_seconds}s"
    elif minutes > 0:
        return f"{minutes}m {remaining_seconds}s"
    else:
        return f"{remaining_seconds}s"

def parse_date_range(start_date_str, end_date_str):
    """Parse date range strings"""
    start_date = None
    end_date = None
    
    if start_date_str:
        try:
            start_date = datetime.fromisoformat(start_date_str)
        except ValueError:
            pass
    
    if end_date_str:
        try:
            end_date = datetime.fromisoformat(end_date_str)
        except ValueError:
            pass
    
    return start_date, end_date

def validate_webhook_payload(payload):
    """Validate webhook payload structure"""
    required_fields = ['conversation_id', 'status']
    
    for field in required_fields:
        if field not in payload:
            return False, f"Missing required field: {field}"
    
    if payload['status'] not in ['open', 'resolved']:
        return False, "Invalid status value"
    
    return True, None