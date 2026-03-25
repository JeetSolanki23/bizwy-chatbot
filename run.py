"""
Quick start script to run the chatbot server
"""
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Check for .env file
env_file = project_root / '.env'
if not env_file.exists():
    print("❌ Error: .env file not found!")
    print("📝 Please copy .env.example to .env and configure it:")
    print("   cp .env.example .env")
    sys.exit(1)

# Import and run app
try:
    from app import create_app
    from config import settings
    
    print("🚀 Starting Bizwy Chatbot AI Server...")
    print(f"📍 Server: http://{settings.flask_host}:{settings.flask_port}")
    print(f"🔧 Environment: {settings.flask_env}")
    print("💾 Session Store: in-memory")
    print(f"🤖 AI Model: {settings.openai_model}")
    print("-" * 60)
    
    app = create_app()
    app.run(
        host=settings.flask_host,
        port=settings.flask_port,
        debug=settings.flask_debug
    )
    
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("📦 Please install dependencies:")
    print("   pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
