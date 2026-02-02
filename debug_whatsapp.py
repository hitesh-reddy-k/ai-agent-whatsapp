"""
WhatsApp Integration Debug Script
Tests webhook and provides diagnostic information
"""
import requests
import json


def test_webhook_locally():
    """Simulate a Twilio webhook call"""
    print("🔍 WhatsApp Integration Diagnostics\n")
    print("=" * 60)
    
    # Test 1: Server Health
    print("\n1️⃣ Testing Server Health...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        print(f"   ✅ Server is running!")
        print(f"   Status: {response.json()}")
    except Exception as e:
        print(f"   ❌ Server not responding: {e}")
        print("   👉 Run: python run.py")
        return
    
    # Test 2: Test Endpoint
    print("\n2️⃣ Testing AI Response...")
    try:
        response = requests.post(
            "http://localhost:8000/test",
            params={"message": "Hello"}
        )
        result = response.json()
        print(f"   ✅ AI is working!")
        print(f"   Response: {result['response'][:50]}...")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Webhook Simulation
    print("\n3️⃣ Simulating Twilio Webhook...")
    try:
        webhook_data = {
            "From": "whatsapp:+1234567890",
            "Body": "Test message from WhatsApp",
            "To": "whatsapp:+17246134938",
            "ProfileName": "Test User",
            "NumMedia": "0"
        }
        
        response = requests.post(
            "http://localhost:8000/webhook",
            data=webhook_data,
            timeout=30
        )
        
        print(f"   ✅ Webhook responded!")
        print(f"   Status Code: {response.status_code}")
        print(f"   Content-Type: {response.headers.get('content-type')}")
        print(f"   Response Preview:\n{response.text[:200]}...")
        
        if "<?xml" in response.text or "MessagingResponse" in response.text:
            print("   ✅ TwiML response looks good!")
        else:
            print("   ⚠️ Response doesn't look like TwiML")
            
    except Exception as e:
        print(f"   ❌ Webhook error: {e}")
    
    # Test 4: ngrok Status
    print("\n4️⃣ Checking ngrok Status...")
    try:
        response = requests.get("http://localhost:4040/api/tunnels", timeout=3)
        tunnels = response.json().get("tunnels", [])
        if tunnels:
            for tunnel in tunnels:
                if "8000" in tunnel.get("config", {}).get("addr", ""):
                    public_url = tunnel.get("public_url", "")
                    print(f"   ✅ ngrok is running!")
                    print(f"   Public URL: {public_url}")
                    print(f"   👉 Use this in Twilio: {public_url}/webhook")
        else:
            print("   ⚠️ ngrok not detected")
            print("   👉 Run: ngrok http 8000")
    except Exception:
        print("   ⚠️ ngrok not running or not accessible")
        print("   👉 Run: ngrok http 8000")
    
    print("\n" + "=" * 60)
    print("\n📋 TROUBLESHOOTING CHECKLIST:")
    print("   ☐ Server running (python run.py)")
    print("   ☐ ngrok running (ngrok http 8000)")
    print("   ☐ Twilio webhook URL set to: https://YOUR-URL/webhook")
    print("   ☐ Webhook method is POST")
    print("   ☐ Joined Twilio sandbox (sent join code)")
    print("   ☐ Messaging from correct number")
    print("\n💡 Check server terminal for incoming request logs!")
    print()


if __name__ == "__main__":
    test_webhook_locally()
