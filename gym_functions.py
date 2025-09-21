# Gym Functions for Voice Agent
import json
from datetime import datetime, timedelta

# In-memory databases (in production, use real databases)
bookings_database = {}
next_booking_id = 1

# Sample gym classes and trainers
gym_classes = {
    "yoga": {
        "name": "Yoga Flow",
        "instructor": "Sarah Johnson",
        "duration": 60,
        "capacity": 20,
        "times": ["7:00 AM", "12:00 PM", "6:00 PM"],
        "description": "A flowing yoga class suitable for all levels focusing on flexibility and mindfulness"
    },
    "hiit": {
        "name": "HIIT Training",
        "instructor": "Mike Rodriguez", 
        "duration": 45,
        "capacity": 15,
        "times": ["6:00 AM", "5:30 PM", "7:00 PM"],
        "description": "High-intensity interval training to boost cardiovascular fitness and burn calories"
    },
    "pilates": {
        "name": "Pilates Core",
        "instructor": "Emma Wilson",
        "duration": 50,
        "capacity": 12,
        "times": ["8:00 AM", "1:00 PM", "7:30 PM"],
        "description": "Core strengthening and body alignment through controlled movements"
    },
    "spinning": {
        "name": "Spin Class",
        "instructor": "David Chen",
        "duration": 45,
        "capacity": 25,
        "times": ["6:30 AM", "12:30 PM", "6:30 PM"],
        "description": "High-energy cycling workout with music and varied intensity"
    },
    "strength": {
        "name": "Strength Training",
        "instructor": "Lisa Martinez",
        "duration": 60,
        "capacity": 10,
        "times": ["7:30 AM", "2:00 PM", "8:00 PM"],
        "description": "Weight training and resistance exercises for muscle building and toning"
    }
}

personal_trainers = {
    "mike": {
        "name": "Mike Rodriguez",
        "specialty": "HIIT and Weight Loss",
        "experience": "8 years",
        "rate_per_session": 75,
        "available_times": ["9:00 AM", "11:00 AM", "2:00 PM", "4:00 PM", "6:00 PM"]
    },
    "sarah": {
        "name": "Sarah Johnson", 
        "specialty": "Yoga and Flexibility",
        "experience": "6 years",
        "rate_per_session": 65,
        "available_times": ["10:00 AM", "1:00 PM", "3:00 PM", "5:00 PM"]
    },
    "emma": {
        "name": "Emma Wilson",
        "specialty": "Pilates and Core Training", 
        "experience": "5 years",
        "rate_per_session": 70,
        "available_times": ["9:30 AM", "11:30 AM", "2:30 PM", "4:30 PM"]
    }
}

def get_class_info(class_name):
    """Get information about a specific gym class"""
    class_key = class_name.lower().strip()
    
    if class_key in gym_classes:
        class_info = gym_classes[class_key]
        return {
            "name": class_info["name"],
            "instructor": class_info["instructor"], 
            "duration": f"{class_info['duration']} minutes",
            "capacity": class_info["capacity"],
            "available_times": class_info["times"],
            "description": class_info["description"]
        }
    else:
        return {"error": f"Class '{class_name}' not found. Available classes: {', '.join(gym_classes.keys())}"}

def get_trainer_info(trainer_name):
    """Get information about a personal trainer"""
    trainer_key = trainer_name.lower().strip()
    
    if trainer_key in personal_trainers:
        trainer = personal_trainers[trainer_key]
        return {
            "name": trainer["name"],
            "specialty": trainer["specialty"],
            "experience": trainer["experience"], 
            "rate": f"${trainer['rate_per_session']} per session",
            "available_times": trainer["available_times"]
        }
    else:
        return {"error": f"Trainer '{trainer_name}' not found. Available trainers: {', '.join(personal_trainers.keys())}"}

def book_class(member_name, class_name, preferred_time):
    """Book a gym class for a member"""
    global next_booking_id
    
    class_key = class_name.lower().strip()
    
    if class_key not in gym_classes:
        return {"error": f"Class '{class_name}' not found. Available classes: {', '.join(gym_classes.keys())}"}
    
    class_info = gym_classes[class_key]
    
    if preferred_time not in class_info["times"]:
        return {"error": f"Time '{preferred_time}' not available for {class_info['name']}. Available times: {', '.join(class_info['times'])}"}
    
    # Create booking
    booking_id = next_booking_id
    next_booking_id += 1
    
    booking = {
        "booking_id": booking_id,
        "member_name": member_name,
        "service_type": "class",
        "class_name": class_info["name"],
        "instructor": class_info["instructor"],
        "time": preferred_time,
        "duration": class_info["duration"],
        "status": "confirmed",
        "booking_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    bookings_database[booking_id] = booking
    
    return {
        "message": f"Class booked successfully!",
        "booking_id": booking_id,
        "member_name": member_name,
        "class": class_info["name"],
        "instructor": class_info["instructor"], 
        "time": preferred_time,
        "duration": f"{class_info['duration']} minutes",
        "status": "confirmed"
    }

def book_personal_training(member_name, trainer_name, preferred_time):
    """Book a personal training session"""
    global next_booking_id
    
    trainer_key = trainer_name.lower().strip()
    
    if trainer_key not in personal_trainers:
        return {"error": f"Trainer '{trainer_name}' not found. Available trainers: {', '.join(personal_trainers.keys())}"}
    
    trainer = personal_trainers[trainer_key]
    
    if preferred_time not in trainer["available_times"]:
        return {"error": f"Time '{preferred_time}' not available for {trainer['name']}. Available times: {', '.join(trainer['available_times'])}"}
    
    # Create booking
    booking_id = next_booking_id
    next_booking_id += 1
    
    booking = {
        "booking_id": booking_id,
        "member_name": member_name,
        "service_type": "personal_training",
        "trainer_name": trainer["name"],
        "trainer_specialty": trainer["specialty"],
        "time": preferred_time,
        "rate": trainer["rate_per_session"],
        "status": "confirmed",
        "booking_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    bookings_database[booking_id] = booking
    
    return {
        "message": f"Personal training session booked successfully!",
        "booking_id": booking_id,
        "member_name": member_name,
        "trainer": trainer["name"],
        "specialty": trainer["specialty"],
        "time": preferred_time,
        "rate": f"${trainer['rate_per_session']}",
        "status": "confirmed"
    }

def lookup_booking(booking_id):
    """Look up a booking by ID"""
    try:
        booking_id = int(booking_id)
    except ValueError:
        return {"error": "Please provide a valid booking ID number"}
    
    if booking_id in bookings_database:
        booking = bookings_database[booking_id]
        return {
            "booking_found": True,
            "booking_id": booking["booking_id"],
            "member_name": booking["member_name"],
            "service_type": booking["service_type"],
            "details": booking,
            "status": booking["status"]
        }
    else:
        return {"error": f"Booking ID {booking_id} not found"}

# Function mapping for the voice agent
function_map = {
    "get_class_info": get_class_info,
    "get_trainer_info": get_trainer_info, 
    "book_class": book_class,
    "book_personal_training": book_personal_training,
    "lookup_booking": lookup_booking
}