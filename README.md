# WhatsApp AI Bot with Ollama DeepSeek

A WhatsApp bot that connects to your local Ollama DeepSeek model. Users can message your WhatsApp number and receive AI-powered responses.

## 🏗️ Architecture

```
User (WhatsApp) → Twilio → Your Server (FastAPI) → Ollama (DeepSeek) → Response
```

## 📋 Prerequisites

1. **Python 3.10+**
2. **Ollama** installed and running with DeepSeek model
3. **Twilio Account** with WhatsApp Sandbox enabled
4. **ngrok** (for local development)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (macOS/Linux)
source .venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Setup Ollama with DeepSeek

```bash
# Make sure Ollama is running
ollama serve

# Pull the DeepSeek model (in another terminal)
ollama pull deepseek-r1:1.5b
```

### 3. Configure Environment

```bash
# Copy example env file
copy .env.example .env   # Windows
cp .env.example .env     # macOS/Linux

# Edit .env with your Twilio credentials
```

### 4. Run the Server

```bash
python run.py
```

### 5. Expose with ngrok (for testing)

```bash
ngrok http 8000
```

Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)

### 6. Configure Twilio WhatsApp Sandbox

1. Go to [Twilio Console](https://console.twilio.com/)
2. Navigate to **Messaging** → **Try it out** → **Send a WhatsApp message**
3. Follow instructions to join the sandbox
4. Set the webhook URL to: `https://your-ngrok-url.ngrok.io/webhook`

## 📁 Project Structure

```
whats-app-bot/
├── app/
│   ├── __init__.py
│   ├── config.py          # Configuration settings
│   ├── main.py             # FastAPI application
│   ├── ollama_client.py    # Ollama API client
│   ├── conversation.py     # Conversation history manager
│   └── whatsapp.py         # Twilio WhatsApp utilities
├── .env                    # Environment variables (create from .env.example)
├── .env.example            # Example environment file
├── requirements.txt        # Python dependencies
├── run.py                  # Server entry point
└── README.md
```

## 🔧 Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `TWILIO_ACCOUNT_SID` | Twilio Account SID | - |
| `TWILIO_AUTH_TOKEN` | Twilio Auth Token | - |
| `TWILIO_WHATSAPP_NUMBER` | Your Twilio WhatsApp number | - |
| `OLLAMA_BASE_URL` | Ollama server URL | `http://localhost:11434` |
| `OLLAMA_MODEL` | Ollama model to use | `deepseek-r1:1.5b` |
| `PORT` | Server port | `8000` |

## 💬 Bot Commands

- `/help` - Show help message
- `/clear` or `/reset` - Clear conversation history

## 🧪 Testing

### Test without WhatsApp

```bash
# Using curl
curl -X POST "http://localhost:8000/test?message=Hello"

# Or visit http://localhost:8000 in your browser
```

### Test with WhatsApp

1. Join your Twilio Sandbox (send the join code via WhatsApp)
2. Send any message to the sandbox number
3. You should receive an AI response!

## 🔒 Production Deployment

For production:

1. Use a proper WSGI server (gunicorn with uvicorn workers)
2. Set up HTTPS with a valid certificate
3. Use environment variables instead of `.env` file
4. Consider adding rate limiting
5. Set up proper logging and monitoring

```bash
# Example production command
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

## 📝 License

MIT License
