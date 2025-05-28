import json
import os

def booking_slot(booking):
    #checking if files exists, loading them, or start on an empty list
    file_path = 'data/booking.json'

    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            bookings = json.load(f)
    else:
        bookings = []

    bookings.append(booking)

    #saves updated bookings to file
    with open(file_path, 'w') as f:
        json.dump(bookings, f, indent=2)
        
