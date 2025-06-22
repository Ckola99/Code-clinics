import unittest
from unittest.mock import patch, mock_open, MagicMock
from datetime import datetime
from creating_slots import create_slot

class TestCreateSlot(unittest.TestCase):
    """
    Tests for create_slot function:
    - It should add a new slot locally and to Google Calendar.
    - It should correctly handle exceptions and return error messages.
    """

    @patch('creating_slots.get_calendar_service')
    @patch('creating_slots.load_slots')
    @patch('creating_slots.save_slots')
    def test_create_slot_success(self, mock_save, mock_load, mock_get_service):
        mock_load.return_value = []
        mock_service = MagicMock()
        mock_event_insert = MagicMock()
        mock_event_insert.execute.return_value = {'id': '123'}
        mock_service.events.return_value.insert.return_value = mock_event_insert
        mock_get_service.return_value = mock_service

        result = create_slot("volunteer@example.com", "2025-06-20T10:00:00", 60)
        self.assertIn("✅ Slot created successfully", result)
        mock_save.assert_called_once()

    @patch('creating_slots.get_calendar_service')
    @patch('creating_slots.load_slots')
    @patch('creating_slots.save_slots')
    def test_create_slot_failure(self, mock_save, mock_load, mock_get_service):
        mock_load.return_value = []
        mock_service = MagicMock()
        mock_service.events.return_value.insert.side_effect = Exception("Calendar error")
        mock_get_service.return_value = mock_service

        result = create_slot("volunteer@example.com", "2025-06-20T10:00:00", 60)
        self.assertIn("❌ Error creating slot", result)

if __name__ == '__main__':
    unittest.main()
