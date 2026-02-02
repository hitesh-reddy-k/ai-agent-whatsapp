
from fastapi import FastAPI, Request, Form, HTTPException, Response
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
import logging

from app.config import HOST, PORT, OLLAMA_MODEL
from app.ollama_client import ollama_client
from app.conversation import conversation_manager
from app.whatsapp import create_twiml_response

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting WhatsApp Bot Server...")
    logger.info(f"Using Ollama model: {OLLAMA_MODEL}")
    
    # Check Ollama health
    if await ollama_client.check_health():
        logger.info("✓ Ollama server is healthy and model is available")
    else:
        logger.warning("⚠ Ollama server or model not available. Make sure Ollama is running.")
    
    yield
    
    # Shutdown
    logger.info("Shutting down WhatsApp Bot Server...")


app = FastAPI(
    title="WhatsApp AI Bot",
    description="WhatsApp bot powered by Ollama DeepSeek model",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with status page."""
    ollama_healthy = await ollama_client.check_health()
    status_color = "green" if ollama_healthy else "red"
    status_text = "Connected" if ollama_healthy else "Disconnected"
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>WhatsApp AI Bot</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }}
            .status {{ padding: 10px 20px; border-radius: 5px; display: inline-block; }}
            .green {{ background: #d4edda; color: #155724; }}
            .red {{ background: #f8d7da; color: #721c24; }}
            code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }}
        </style>
    </head>
    <body>
        <h1>🤖 WhatsApp AI Bot</h1>
        <p>Powered by <strong>Ollama DeepSeek</strong></p>
        
        <h2>Status</h2>
        <p>Ollama: <span class="status {status_color}">{status_text}</span></p>
        <p>Model: <code>{OLLAMA_MODEL}</code></p>
        
        <h2>Endpoints</h2>
        <ul>
            <li><code>GET /</code> - This status page</li>
            <li><code>POST /webhook</code> - Twilio WhatsApp webhook</li>
            <li><code>GET /health</code> - Health check endpoint</li>
        </ul>
        
        <h2>Setup Instructions</h2>
        <ol>
            <li>Make sure Ollama is running with DeepSeek model</li>
            <li>Configure Twilio WhatsApp Sandbox</li>
            <li>Set webhook URL to <code>https://abc123def456.ngrok.io/webhook</code></li>
            <li>Use ngrok for local testing: <code>ngrok http 8000</code></li>
        </ol>
    </body>
    </html>
    """


@app.get("/health")
async def health_check():
    ollama_healthy = await ollama_client.check_health()
    return {
        "status": "healthy" if ollama_healthy else "degraded",
        "ollama": "connected" if ollama_healthy else "disconnected",
        "model": OLLAMA_MODEL
    }


@app.post("/webhook")
async def whatsapp_webhook(
    request: Request,
    From: str = Form(...),
    Body: str = Form(...),
    To: str = Form(None),
    ProfileName: str = Form(None),
    NumMedia: str = Form("0"),
):
   
    user_id = From  # WhatsApp number as user identifier
    message = Body.strip()
    
    logger.info(f"Received message from {ProfileName or user_id}: {message[:50]}...")
    
    # Handle special commands
    if message.lower() in ["clear", "reset", "new chat", "/clear", "/reset"]:
        conversation_manager.clear_history(user_id)
        return Response(create_twiml_response("🔄 Conversation cleared! Let's start fresh."), media_type="application/xml")
    
    if message.lower() in ["help", "/help"]:
        help_text = """🤖 *WhatsApp AI Bot*

I'm powered by DeepSeek AI. Just send me any message and I'll respond!

*Commands:*
• /clear or /reset - Start a new conversation
• /help - Show this help message

Just type your question or message and I'll do my best to help!"""
        return Response(create_twiml_response(help_text), media_type="application/xml")
    
    if int(NumMedia) > 0:
        return Response(create_twiml_response("Sorry, I can only process text messages at the moment. Please send a text message."), media_type="application/xml")
    
    conversation_manager.add_message(user_id, "user", message)
    
    history = conversation_manager.get_history(user_id)
    
    try:
        ai_response = await ollama_client.chat(history)
        
        # Clean up the response (remove thinking tags if present)
        ai_response = clean_response(ai_response)
        
        # Add AI response to history
        conversation_manager.add_message(user_id, "assistant", ai_response)
        
        logger.info(f"Sending response to {user_id}: {ai_response[:50]}...")
        
        return Response(create_twiml_response(ai_response), media_type="application/xml")
        
    except Exception as e:
        logger.error(f"Error generating response: {e}")
        return Response(create_twiml_response("Sorry, I encountered an error. Please try again."), media_type="application/xml")


def clean_response(response: str) -> str:
    import re
    
    # Remove <think>...</think> blocks
    response = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL)
    
    # Remove any remaining XML-like tags
    response = re.sub(r'<[^>]+>', '', response)
    
    # Clean up whitespace
    response = re.sub(r'\n{3,}', '\n\n', response)
    response = response.strip()
    
    return response


@app.post("/test")
async def test_message(message: str):
    try:
        response = await ollama_client.chat([{"role": "user", "content": message}])
        return {
            "input": message,
            "response": clean_response(response),
            "model": OLLAMA_MODEL
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)
