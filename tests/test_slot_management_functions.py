import unittest
from unittest.mock import patch, mock_open, MagicMock
import json
import os

from slot_management import (
    merge_slots,
    fetch_all_slots_from_calendar,
    load_slots,
    save_slots,
    sync_slots,
    view_slots
)

class TestCommonFunctions(unittest.TestCase):
    """
    Unit tests for common functions:
    - merge_slots: merges local and remote calendar slots without duplicates.
    - fetch_all_slots_from_calendar: fetches and parses Google Calendar slots.
    - load_slots: loads slots from a JSON file.
    - save_slots: saves slots to a JSON file.
    - sync_slots: triggers sync pull or push.
    - view_slots: filters and returns slots from local or Google source.
    """

    def test_merge_slots(self):
        local_slots = [
            {"id": "1", "volunteer": "local_volunteer", "start": "start1", "end": "end1", "booked_by": None, "status": "available"}
        ]
        remote_slots = [
            {
                "id": "2",
                "description": "Volunteer: remote_volunteer\nStudent: remote_student",
                "start": {"dateTime": "start2"},
                "end": {"dateTime": "end2"}
            }
        ]

        merged = merge_slots(local_slots, remote_slots)
        self.assertEqual(len(merged), 2)
        remote_slot = next(s for s in merged if s['id'] == "2")
        self.assertEqual(remote_slot['volunteer'], "remote_volunteer")
        self.assertEqual(remote_slot['booked_by'], "remote_student")
        self.assertEqual(remote_slot['status'], "booked")

    @patch('slot_management.get_calendar_service')
    def test_fetch_all_slots_from_calendar(self, mock_get_service):
        # Mock Google Calendar API response
        mock_service = MagicMock()
        mock_get_service.return_value = mock_service
        mock_events_list = MagicMock()
        mock_service.events.return_value.list.return_value.execute.return_value = {
            "items": [
                {
                    "id": "evt1",
                    "start": {"dateTime": "2025-06-20T10:00:00Z"},
                    "end": {"dateTime": "2025-06-20T11:00:00Z"},
                    "description": "Volunteer: vol1\nStudent: stud1"
                },
                {
                    "id": "evt2",
                    "start": {"dateTime": "2025-06-21T10:00:00Z"},
                    "end": {"dateTime": "2025-06-21T11:00:00Z"},
                    "description": "Volunteer: vol2"
                }
            ]
        }

        slots = fetch_all_slots_from_calendar()
        self.assertEqual(len(slots), 2)
        self.assertEqual(slots[0]['volunteer'], "vol1")
        self.assertEqual(slots[0]['booked_by'], "stud1")
        self.assertEqual(slots[0]['status'], "booked")
        self.assertEqual(slots[1]['volunteer'], "vol2")
        self.assertIsNone(slots[1]['booked_by'])
        self.assertEqual(slots[1]['status'], "available")

    @patch('slot_management.os.path.exists')
    @patch('builtins.open', new_callable=mock_open, read_data='[{"id":"1"}]')
    def test_load_slots_file_exists(self, mock_file, mock_exists):
        mock_exists.return_value = True
        slots = load_slots()
        self.assertIsInstance(slots, list)
        self.assertEqual(slots[0]['id'], "1")

    @patch('slot_management.os.path.exists')
    def test_load_slots_file_not_exists(self, mock_exists):
        mock_exists.return_value = False
        slots = load_slots()
        self.assertEqual(slots, [])

    @patch('builtins.open', new_callable=mock_open)
    def test_save_slots(self, mock_file):
        slots = [{"id": "1"}]
        save_slots(slots)
        mock_file().write.assert_called()  # Check that write was called

    @patch('slot_management.sync_pull_to_local')
    @patch('slot_management.sync_push_to_google')
    def test_sync_slots(self, mock_push, mock_pull):
        sync_slots("pull")
        mock_pull.assert_called_once()
        sync_slots("push")
        mock_push.assert_called_once()

    @patch('slot_management.load_slots')
    def test_view_slots_local_free(self, mock_load):
        mock_load.return_value = [
            {"status": "available"},
            {"status": "booked"}
        ]
        result = view_slots("free")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['status'], "available")

    @patch('slot_management.load_slots')
    def test_view_slots_local_mine(self, mock_load):
        mock_load.return_value = [
            {"volunteer": "user@example.com", "booked_by": None},
            {"volunteer": "other@example.com", "booked_by": "user@example.com"},
            {"volunteer": "other@example.com", "booked_by": None}
        ]
        result = view_slots("mine", user_email="user@example.com")
        self.assertEqual(len(result), 2)

    @patch('slot_management.fetch_open_google_slots')
    def test_view_slots_google_free(self, mock_fetch_open):
        mock_fetch_open.return_value = ["google_slot"]
        result = view_slots("free", source="google")
        self.assertEqual(result, ["google_slot"])

@patch("slot_management.GoogleCalendar.is_free", return_value=False)
@patch("slot_management.load_slots")
def test_view_slots_google_not_free(self, mock_load_slots, mock_is_free):
    mock_load_slots.return_value = [
        {
            'id': 'p13888d39oqlttpln54evmvn9g',
            'volunteer': 'christopherkola99@gmail.com',
            'start': '2025-07-02T13:00:00+02:00',
            'end': '2025-07-02T14:00:00+02:00',
            'booked_by': None,
            'status': 'available'
        },
        {
            'id': 'bm7517ji46vk1drdt9s37l6egc',
            'volunteer': 'gontse@wethinkcode.co.za',
            'start': '2025-07-06T12:00:00+02:00',
            'end': '2025-07-06T13:00:00+02:00',
            'booked_by': 'helen@wethinkcode.com',
            'status': 'booked'
        }
    ]

    result = view_slots("student@gmail.com")  # or however you call your function
    self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
