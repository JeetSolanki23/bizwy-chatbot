"""
Flask API Routes
RESTful endpoints for chatbot interactions
"""
from flask import Blueprint, request
from pydantic import ValidationError
from app.models.chat import ChatRequest
from app.services.chatbot_service import ChatbotService
from app.utils.responses import success_response, error_response
from app.utils.exceptions import ChatbotException, SessionNotFoundException
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Create blueprint
chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/api/v1/chatbot')

# Global service instance (initialized in app factory)
chatbot_service: ChatbotService = None


def init_routes(service: ChatbotService):
    """Initialize routes with service instance"""
    global chatbot_service
    chatbot_service = service


@chatbot_bp.route('/health', methods=['GET'])
async def health_check():
    """Health check endpoint"""
    return success_response(
        data={"status": "healthy", "service": "chatbot-ai-server"},
        message="Service is running"
    )


@chatbot_bp.route('/sessions', methods=['POST'])
async def create_session():
    """
    Create a new chat session
    
    Request Body (optional):
        {
            "user_id": "string"
        }
    
    Response:
        {
            "success": true,
            "data": {
                "session_id": "uuid"
            }
        }
    """
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id')
        
        session_id = await chatbot_service.create_session(user_id)
        
        return success_response(
            data={"session_id": session_id},
            message="Session created successfully",
            status_code=201
        )
    except Exception as e:
        logger.error(f"Error creating session: {e}", exc_info=True)
        return error_response("Failed to create session", status_code=500)


@chatbot_bp.route('/sessions/<session_id>', methods=['GET'])
async def get_session(session_id: str):
    """
    Get session details
    
    Response:
        {
            "success": true,
            "data": {
                "session_id": "uuid",
                "message_count": 10,
                "created_at": "timestamp",
                "updated_at": "timestamp"
            }
        }
    """
    try:
        context = await chatbot_service.get_session(session_id)
        
        return success_response(
            data={
                "session_id": context.session_id,
                "user_id": context.user_id,
                "message_count": len(context.messages),
                "metadata": context.metadata,
                "created_at": context.created_at.isoformat(),
                "updated_at": context.updated_at.isoformat()
            }
        )
    except SessionNotFoundException as e:
        return error_response(e.message, status_code=e.status_code)
    except Exception as e:
        logger.error(f"Error retrieving session: {e}", exc_info=True)
        return error_response("Failed to retrieve session", status_code=500)


@chatbot_bp.route('/sessions/<session_id>', methods=['DELETE'])
async def delete_session(session_id: str):
    """
    Delete a chat session
    
    Response:
        {
            "success": true,
            "message": "Session deleted successfully"
        }
    """
    try:
        result = await chatbot_service.delete_session(session_id)
        
        if result:
            return success_response(
                data={"session_id": session_id},
                message="Session deleted successfully"
            )
        else:
            return error_response("Session not found", status_code=404)
            
    except Exception as e:
        logger.error(f"Error deleting session: {e}", exc_info=True)
        return error_response("Failed to delete session", status_code=500)


@chatbot_bp.route('/sessions/<session_id>/clear', methods=['POST'])
async def clear_session_history(session_id: str):
    """
    Clear conversation history for a session
    
    Response:
        {
            "success": true,
            "message": "Session history cleared"
        }
    """
    try:
        await chatbot_service.clear_session_history(session_id)
        
        return success_response(
            data={"session_id": session_id},
            message="Session history cleared successfully"
        )
    except SessionNotFoundException as e:
        return error_response(e.message, status_code=e.status_code)
    except Exception as e:
        logger.error(f"Error clearing session history: {e}", exc_info=True)
        return error_response("Failed to clear session history", status_code=500)


@chatbot_bp.route('/chat', methods=['POST'])
async def chat():
    """
    Send a message and get AI response
    
    Request Body:
        {
            "session_id": "uuid" (optional on first message),
            "message": "string",
            "user_id": "string" (optional),
            "metadata": {} (optional)
        }
    
    Response:
        {
            "success": true,
            "data": {
                "session_id": "uuid",
                "message": "AI response",
                "timestamp": "ISO timestamp",
                "metadata": {
                    "session_created": true/false
                }
            }
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return error_response("Request body is required", status_code=400)
        
        # Validate request
        try:
            chat_request = ChatRequest(**data)
        except ValidationError as e:
            return error_response(
                "Invalid request data",
                status_code=400,
                details=e.errors()
            )
        
        # Process message
        response = await chatbot_service.process_message(chat_request)
        
        return success_response(
            data=response.model_dump()
        )
        
    except ChatbotException as e:
        return error_response(e.message, status_code=e.status_code, details=e.details)
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        return error_response(
            "An error occurred while processing your message",
            status_code=500
        )


@chatbot_bp.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return error_response("Resource not found", status_code=404)


@chatbot_bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}", exc_info=True)
    return error_response("Internal server error", status_code=500)
