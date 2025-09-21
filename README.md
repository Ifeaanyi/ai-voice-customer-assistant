# AI Gym Assistant Voice Agent

A voice-enabled AI assistant that can help gym members with class scheduling, personal training bookings, and fitness inquiries over the phone.

## Features

- **Class Information**: Get details about yoga, HIIT, pilates, spinning, and strength training classes
- **Personal Training**: Book sessions with specialized trainers
- **Booking Management**: Look up and manage existing bookings
- **Phone Integration**: Call a phone number to interact with the AI assistant

## Setup Instructions

### 1. Dependencies
```bash
pip install -r requirements.txt
```

### 2. Environment Variables
Create a `.env` file with:
```
DEEPGRAM_API_KEY=your_deepgram_api_key
OPENAI_API_KEY=your_openai_api_key
```

### 3. Ngrok Setup
1. Download and install Ngrok from https://ngrok.com
2. Set up your auth token: `ngrok authtoken YOUR_TOKEN`
3. Start tunnel: `ngrok http 5000`
4. Copy the HTTPS URL (e.g., https://abc123.ngrok.io)

### 4. Twilio Setup
1. Create Twilio account and buy a phone number
2. Create a TwiML Bin with this content:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say>This call may be monitored or recorded.</Say>
    <Stream url="wss://YOUR_NGROK_URL/twilio" />
</Response>
```
3. Configure your phone number to use the TwiML Bin

### 5. Run the Server
```bash
python main.py
```

## Available Functions

- `get_class_info(class_name)` - Get class schedules and details
- `get_trainer_info(trainer_name)` - Get trainer information
- `book_class(member_name, class_name, preferred_time)` - Book a class
- `book_personal_training(member_name, trainer_name, preferred_time)` - Book training
- `lookup_booking(booking_id)` - Check booking status

## Testing

1. Make sure Ngrok is running and the server is started
2. Call your Twilio phone number
3. Try commands like:
   - "Tell me about yoga classes"
   - "I want to book a HIIT class"
   - "Can I schedule personal training with Mike?"
   - "Look up booking number 1"

## File Structure

```
voice-agent/
├── main.py                 # Main server code
├── gym_functions.py        # Gym-specific functions
├── config.json            # Deepgram configuration
├── .env                   # Environment variables
├── requirements.txt       # Dependencies
└── README.md              # This file
```