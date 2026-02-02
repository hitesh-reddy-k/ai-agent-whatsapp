"""
Test script for WhatsApp Bot endpoints
"""
import asyncio
import httpx


async def test_endpoints():
    """Test all bot endpoints"""
    base_url = "http://localhost:8000"
    
    print("🧪 Testing WhatsApp Bot Endpoints\n")
    print("=" * 60)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Test 1: Health Check
        print("\n1️⃣ Testing /health endpoint...")
        try:
            response = await client.get(f"{base_url}/health")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.json()}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Test 2: Simple Message
        print("\n2️⃣ Testing /test endpoint with simple message...")
        try:
            response = await client.post(f"{base_url}/test?message=Hello")
            print(f"   Status: {response.status_code}")
            result = response.json()
            print(f"   Input: {result['input']}")
            print(f"   Response: {result['response']}")
            print(f"   Model: {result['model']}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Test 3: Complex Message
        print("\n3️⃣ Testing with a complex question...")
        try:
            response = await client.post(
                f"{base_url}/test",
                params={"message": "What is the capital of France?"}
            )
            print(f"   Status: {response.status_code}")
            result = response.json()
            print(f"   Response: {result['response']}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Test 4: Webhook Simulation
        print("\n4️⃣ Testing /webhook endpoint (Twilio simulation)...")
        try:
            webhook_data = {
                "From": "whatsapp:+1234567890",
                "Body": "Hi there!",
                "To": "whatsapp:+14155238886",
                "ProfileName": "Test User",
                "NumMedia": "0"
            }
            response = await client.post(
                f"{base_url}/webhook",
                data=webhook_data
            )
            print(f"   Status: {response.status_code}")
            print(f"   Response (TwiML):\n{response.text[:200]}...")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!\n")


if __name__ == "__main__":
    asyncio.run(test_endpoints())
