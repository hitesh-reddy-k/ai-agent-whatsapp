"""
Entry point for running the WhatsApp Bot server.
"""
import uvicorn
from app.config import HOST, PORT

if __name__ == "__main__":
    print("Starting WhatsApp AI Bot Server")
    print(f"Server running at http://{HOST}:{PORT}")
    print("Webhook URL: http://your-domain.com/webhook")
    print("\n For local testing, use: ngrok http 8000")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host=HOST,
        port=PORT,
        reload=True,
        log_level="info"
    )
