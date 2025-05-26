import unittest
import os
import json
from booking_slot import *

class TestBookSlot(unittest.TestCase):
    def setUp(self):
        # clearing the file before each test
        self.file = 'data/booking.json'
        if os.path.exists(self.file):
            os.remove(self.file)

    def test_saves_booking_slots(self):
        booking = {
            'student': 'test@example.com',
            'slot': '2025-05-30 10:00',
            'volunteer': 'mentor@example.com'
        }

        booking_slot(booking)

        # checks if file was created and booking was saved
        with open(self.file, 'r') as f:
            data = json.load(f)

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['student'], 'test@example.com')

if __name__ == '__main__':
    unittest.main()
