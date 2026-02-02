
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
from app.config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER


def get_twilio_client() -> Client:
    return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def send_whatsapp_message(to: str, body: str) -> bool:
   
    try:
        client = get_twilio_client()
        message = client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            body=body,
            to=to
        )
        return message.sid is not None
    except Exception as e:
        print(f"Error sending WhatsApp message: {e}")
        return False


def create_twiml_response(message: str) -> str:
  
    response = MessagingResponse()
    
    max_length = 1500
    
    if len(message) <= max_length:
        response.message(message)
    else:
        # Split into multiple messages
        chunks = [message[i:i+max_length] for i in range(0, len(message), max_length)]
        for chunk in chunks:
            response.message(chunk)
    
    return str(response)
