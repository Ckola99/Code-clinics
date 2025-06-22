
import unittest
from unittest.mock import patch, MagicMock
from booking_slot import book_slot

class TestBookSlot(unittest.TestCase):
    """
    Tests for book_slot function:
    - Should book a free slot both locally and in Google Calendar.
    - Should reject already booked slots.
    - Should handle offline fallback properly.
    """

    @patch('booking_slot.get_calendar_service')
    @patch('booking_slot.save_slots')
    @patch('booking_slot.load_slots')
    def test_book_slot_success(self, mock_load, mock_save, mock_get_service):
        mock_load.return_value = [{
            "id": "abc", "volunteer": "vol1", "booked_by": None, "status": "available"
        }]
        mock_service = MagicMock()
        mock_get = MagicMock()
        mock_get.execute.return_value = {
            "summary": "Code Clinic Session",
            "description": "Volunteer: vol1"
        }
        mock_service.events.return_value.get.return_value = mock_get
        mock_service.events.return_value.update.return_value.execute.return_value = {}
        mock_get_service.return_value = mock_service

        result = book_slot("abc", "student@example.com")
        self.assertIn("✅ Slot booked successfully", result)

    @patch('booking_slot.load_slots')
    def test_book_slot_not_found(self, mock_load):
        mock_load.return_value = []
        result = book_slot("not_exist", "student@example.com")
        self.assertEqual(result, "❌ Slot not found")

    @patch('booking_slot.load_slots')
    def test_book_slot_already_booked(self, mock_load):
        mock_load.return_value = [{
            "id": "abc", "volunteer": "vol1", "booked_by": "someone", "status": "booked"
        }]
        result = book_slot("abc", "student@example.com")
        self.assertEqual(result, "❌ Slot already booked")

    @patch('booking_slot.get_calendar_service')
    @patch('booking_slot.save_slots')
    @patch('booking_slot.load_slots')
    def test_book_slot_offline_fallback(self, mock_load, mock_save, mock_get_service):
        mock_load.return_value = [{
            "id": "abc", "volunteer": "vol1", "booked_by": None, "status": "available"
        }]
        mock_service = MagicMock()
        mock_service.events.return_value.get.side_effect = Exception("offline")
        mock_get_service.return_value = mock_service

        result = book_slot("abc", "student@example.com")
        self.assertIn("📦 Booking saved locally", result)

if __name__ == '__main__':
    unittest.main()

