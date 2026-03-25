"""
Flask Application Factory
Main application setup and initialization
"""
from flask import Flask
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from config import settings
from app.utils.logger import setup_logging, get_logger
from app.infrastructure.session import create_session_store
from app.infrastructure.api.platform_client import PlatformAPIClient
from app.services.chatbot_service import ChatbotService
from app.routes.chatbot_routes import chatbot_bp, init_routes

logger = get_logger(__name__)


def create_app() -> Flask:
    """
    Application factory for Flask app
    
    Returns:
        Configured Flask application
    """
    # Setup logging first
    setup_logging()
    
    # Create Flask app
    app = Flask(__name__)
    app.config['SECRET_KEY'] = settings.secret_key
    
    # CORS configuration
    CORS(app, origins=settings.cors_origins_list)
    
    # Rate limiting
    if settings.rate_limit_enabled:
        limiter = Limiter(
            app=app,
            key_func=get_remote_address,
            default_limits=[f"{settings.rate_limit_per_minute} per minute"],
            storage_uri="memory://"
        )
        logger.info(f"Rate limiting enabled: {settings.rate_limit_per_minute} req/min")
    
    # Initialize infrastructure
    session_store = create_session_store()
    platform_client = PlatformAPIClient()
    
    # Initialize service
    chatbot_service = ChatbotService(
        session_store=session_store,
        platform_client=platform_client
    )
    
    # Initialize routes with service
    init_routes(chatbot_service)
    
    # Register blueprints
    app.register_blueprint(chatbot_bp)
    
    # Root endpoint
    @app.route('/')
    def index():
        return {
            "service": "Bizwy Chatbot AI Server",
            "version": "1.0.0",
            "status": "running",
            "endpoints": {
                "health": "/api/v1/chatbot/health",
                "chat": "/api/v1/chatbot/chat",
                "sessions": "/api/v1/chatbot/sessions"
            }
        }
    
    # Cleanup on shutdown
    @app.teardown_appcontext
    async def cleanup(exception=None):
        """Cleanup resources on shutdown"""
        if exception:
            logger.error(f"Application error: {exception}")
        try:
            await platform_client.close()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    logger.info("Application initialized successfully")
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host=settings.flask_host,
        port=settings.flask_port,
        debug=settings.flask_debug
    )
