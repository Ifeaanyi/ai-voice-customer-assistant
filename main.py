# AI Voice Agent for Gym Assistant
import asyncio
import base64
import json
import websockets
import os
from dotenv import load_dotenv
from gym_functions import function_map

# Load environment variables
load_dotenv()

async def sts_connect():
    """Connect to Deepgram WebSocket"""
    api_key = os.getenv("DEEPGRAM_API_KEY")
    if not api_key:
        raise Exception("DEEPGRAM_API_KEY not found")
    
    sts_ws = websockets.connect(
        "wss://agent.deepgram.com/v1/agent/converse",
        subprotocols=["token", api_key]
    )
    
    return sts_ws

def load_config():
    """Load configuration from config.json"""
    with open("config.json", "r") as f:
        return json.load(f)

async def handle_barge_in(decoded, twilio_ws, stream_id):
    """Handle user interruption while AI is speaking"""
    if decoded.get("type") == "user_started_speaking":
        clear_message = {
            "event": "clear",
            "streamSid": stream_id
        }
        await twilio_ws.send(json.dumps(clear_message))

async def handle_text_message(decoded, twilio_ws, sts_ws, stream_id):
    """Handle text messages from Deepgram"""
    # Handle barge-in first
    await handle_barge_in(decoded, twilio_ws, stream_id)
    
    # Handle function calling
    if decoded.get("type") == "function_call_request":
        await handle_function_call_request(decoded, sts_ws)

async def handle_function_call_request(decoded, sts_ws):
    """Handle function call requests from Deepgram"""
    try:
        for function_call in decoded.get("functions", []):
            func_name = function_call.get("name")
            func_id = function_call.get("id")
            arguments = json.loads(function_call.get("arguments", "{}"))
            
            print(f"Function call: {func_name}, ID: {func_id}, Arguments: {arguments}")
            
            # Execute the function
            result = execute_function_call(func_name, arguments)
            
            # Create response
            function_result = create_function_call_response(func_id, func_name, result)
            
            # Send result back to Deepgram
            await sts_ws.send(json.dumps(function_result))
            
            print(f"Sent function result: {function_result}")
            
    except Exception as e:
        print(f"Error calling function: {e}")
        
        # Send error response
        error_result = create_function_call_response(
            func_id if 'func_id' in locals() else "unknown",
            func_name if 'func_name' in locals() else "unknown", 
            f"Function call failed: {str(e)}"
        )
        await sts_ws.send(json.dumps(error_result))

def execute_function_call(func_name, arguments):
    """Execute a function call and return the result"""
    if func_name in function_map:
        result = function_map[func_name](**arguments)
        print(f"Function call result: {result}")
        return result
    else:
        result = f"Error: Unknown function {func_name}"
        print(result)
        return result

def create_function_call_response(func_id, func_name, result):
    """Create a properly formatted function call response"""
    return {
        "type": "function_call_response",
        "id": func_id,
        "name": func_name,
        "content": json.dumps(result)
    }

async def sts_sender(sts_ws, audio_queue):
    """Send audio from queue to Deepgram"""
    print("STS sender started")
    while True:
        chunk = await audio_queue.get()
        await sts_ws.send(chunk)

async def sts_receiver(sts_ws, twilio_ws, stream_id_queue):
    """Receive messages from Deepgram and handle them"""
    print("STS receiver started")
    
    stream_id = await stream_id_queue.get()
    
    async for message in sts_ws:
        if isinstance(message, str):
            # Handle text messages (function calls, barge-in, etc.)
            decoded = json.loads(message)
            print(f"Received message: {message}")
            await handle_text_message(decoded, twilio_ws, sts_ws, stream_id)
            continue
        
        # Handle audio messages
        raw_mulaw = message
        
        # Create media message for Twilio
        media_message = {
            "event": "media",
            "streamSid": stream_id,
            "media": {
                "payload": base64.b64encode(raw_mulaw).decode("ascii")
            }
        }
        
        await twilio_ws.send(json.dumps(media_message))

async def twilio_receiver(twilio_ws, audio_queue, stream_id_queue):
    """Receive audio and events from Twilio"""
    buffer_size = 20 * 160
    in_buffer = bytearray(b"")
    
    async for message in twilio_ws:
        try:
            data = json.loads(message)
            event = data.get("event")
            
            if event == "start":
                start = data.get("start", {})
                stream_id = start.get("streamSid")
                print(f"Got stream ID: {stream_id}")
                stream_id_queue.put_nowait(stream_id)
                
            elif event == "connected":
                continue
                
            elif event == "media":
                media = data.get("media", {})
                chunk = base64.b64decode(media.get("payload", ""))
                
                if media.get("track") == "inbound":
                    in_buffer.extend(chunk)
                    
            elif event == "stop":
                break
                
            # Process buffer when it reaches the desired size
            while len(in_buffer) >= buffer_size:
                chunk = in_buffer[:buffer_size]
                audio_queue.put_nowait(chunk)
                in_buffer = in_buffer[buffer_size:]
                
        except Exception:
            break

async def twilio_handler(twilio_ws):
    """Handle Twilio WebSocket connection"""
    audio_queue = asyncio.Queue()
    stream_id_queue = asyncio.Queue()
    
    # Connect to Deepgram
    async with await sts_connect() as sts_ws:
        # Send configuration to Deepgram
        config_message = load_config()
        config_json = json.dumps(config_message, indent=2)
        print("=== SENDING CONFIG TO DEEPGRAM ===")
        print(config_json)
        print("=== END CONFIG ===")
        await sts_ws.send(config_json)
        
        # Start all async tasks
        await asyncio.wait([
            asyncio.ensure_future(sts_sender(sts_ws, audio_queue)),
            asyncio.ensure_future(sts_receiver(sts_ws, twilio_ws, stream_id_queue)),
            asyncio.ensure_future(twilio_receiver(twilio_ws, audio_queue, stream_id_queue))
        ])
        
    await twilio_ws.close()

async def main():
    """Start the WebSocket server"""
    # Simple handler that just processes all connections as Twilio
    await websockets.serve(twilio_handler, "localhost", 5000)
    print("Started server on localhost:5000")
    await asyncio.Future()  # Run forever

if __name__ == "__main__":
    asyncio.run(main())