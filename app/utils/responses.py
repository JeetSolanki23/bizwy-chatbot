"""
Response Utilities
Standardized API response formatting
"""
from typing import Any, Optional, Dict
from datetime import datetime
from flask import jsonify, Response


def success_response(
    data: Any,
    message: Optional[str] = None,
    status_code: int = 200
) -> Response:
    """
    Create a standardized success response
    
    Args:
        data: Response data
        message: Optional success message
        status_code: HTTP status code
        
    Returns:
        Flask JSON response
    """
    response = {
        "success": True,
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    }
    if message:
        response["message"] = message
    
    return jsonify(response), status_code


def error_response(
    message: str,
    status_code: int = 500,
    details: Optional[Dict[str, Any]] = None
) -> Response:
    """
    Create a standardized error response
    
    Args:
        message: Error message
        status_code: HTTP status code
        details: Optional error details
        
    Returns:
        Flask JSON response
    """
    response = {
        "success": False,
        "error": {
            "message": message,
            "code": status_code,
            "timestamp": datetime.utcnow().isoformat()
        }
    }
    if details:
        response["error"]["details"] = details
    
    return jsonify(response), status_code
