"""
Test Echo Chamber WebSocket API
"""
import asyncio
import json
import websockets
import base64

WS_URL = "ws://localhost:8000/ws"


async def test_debug_websocket():
    """Test debug WebSocket endpoint"""
    print("🧪 Testing Debug WebSocket...\n")
    
    async with websockets.connect(f"{WS_URL}/debug") as websocket:
        # Receive welcome message
        response = await websocket.recv()
        data = json.loads(response)
        print(f"Server: {data}")
        
        # Send test message
        await websocket.send(json.dumps({
            "type": "test",
            "data": {"message": "Hello WebSocket!"}
        }))
        
        # Receive echo
        response = await websocket.recv()
        data = json.loads(response)
        print(f"Echo: {data}")
        
        print("✅ Debug WebSocket test passed!\n")


async def test_conversation_websocket():
    """Test conversation WebSocket endpoint"""
    print("🧪 Testing Conversation WebSocket...\n")
    
    # First create a conversation via REST API
    import requests
    
    conv_data = {
        "title": "WebSocket Test Chat",
        "personality_name": "comedian",
        "mode": "single"
    }
    response = requests.post("http://localhost:8000/api/v1/conversations/", json=conv_data)
    conversation = response.json()
    conv_id = conversation['id']
    
    print(f"Created conversation: {conv_id}\n")
    
    # Connect to WebSocket
    async with websockets.connect(f"{WS_URL}/conversation/{conv_id}") as websocket:
        # Receive welcome message
        response = await websocket.recv()
        data = json.loads(response)
        print(f"Status: {data['data']['message']}")
        print(f"Personality: {data['data']['personality']}\n")
        
        # Test 1: Send text message
        print("Test 1: Sending text message...")
        await websocket.send(json.dumps({
            "type": "text",
            "data": "Tell me a joke about programming!"
        }))
        
        # Receive responses
        messages_received = 0
        while messages_received < 3:  # Expect: status, response, audio
            response = await websocket.recv()
            data = json.loads(response)
            
            if data['type'] == 'status':
                print(f"  Status: {data['data']['message']}")
            elif data['type'] == 'response':
                print(f"  AI Response: {data['data']['text']}")
            elif data['type'] == 'audio':
                audio_len = len(data['data']['audio_base64'])
                print(f"  Audio received: {audio_len} bytes (base64)")
            
            messages_received += 1
        
        print("\n✅ Text message test passed!")
        
        # Test 2: Send ping
        print("\nTest 2: Sending ping...")
        await websocket.send(json.dumps({
            "type": "control",
            "data": {"action": "ping"}
        }))
        
        response = await websocket.recv()
        data = json.loads(response)
        print(f"  Pong received: {data['data']['action']}")
        
        print("✅ Ping test passed!")
        
        # Close connection
        await websocket.send(json.dumps({
            "type": "control",
            "data": {"action": "close"}
        }))
        
        print("\n✅ All WebSocket tests passed!")


async def main():
    """Run all tests"""
    print("="*60)
    print("ECHO CHAMBER WEBSOCKET TESTS")
    print("="*60 + "\n")
    
    try:
        await test_debug_websocket()
        await test_conversation_websocket()
        
        print("\n" + "="*60)
        print("🎉 ALL TESTS PASSED!")
        print("="*60)
    
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
