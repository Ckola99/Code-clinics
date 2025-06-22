import unittest
from unittest.mock import patch, mock_open, MagicMock
import os
from slot_management import (
    sync_offline_bookings,
    merge_slots,
    fetch_all_slots_from_calendar,
    load_slots,
    save_slots,
    sync_slots,
    view_slots,
    cancel_slot
)


class TestCommonFunctions(unittest.TestCase):
    # Existing Tests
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
        mock_service = MagicMock()
        mock_get_service.return_value = mock_service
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
        mock_file().write.assert_called()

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

    @patch('slot_management.send_email')
    @patch('slot_management.save_slots')
    @patch('slot_management.load_slots')
    @patch('slot_management.get_calendar_service')
    def test_sync_offline_bookings_successful_and_conflict(self, mock_get_service, mock_load, mock_save, mock_email):
        mock_slot_conflict = {
            "id": "slot1",
            "booked_by": "student1@example.com",
            "start": "2025-06-23T10:00:00",
            "status": "booked",
            "sync_pending": True
        }
        mock_slot_success = {
            "id": "slot2",
            "booked_by": "student2@example.com",
            "start": "2025-06-24T12:00:00",
            "status": "booked",
            "sync_pending": True
        }

        mock_load.return_value = [mock_slot_conflict.copy(), mock_slot_success.copy()]
        mock_service = MagicMock()
        mock_get_service.return_value = mock_service

        mock_service.events().get().execute.side_effect = [
            {"description": "Volunteer: someone\nStudent: someone_else"},
            {"description": "Volunteer: someone", "summary": "Code Clinic Session"}
        ]
        mock_service.events().update().execute.return_value = True

        result = sync_offline_bookings()
        self.assertEqual(mock_email.call_count, 2)
        mock_email.assert_any_call("student1@example.com", "Booking Failed", unittest.mock.ANY)
        mock_email.assert_any_call("student2@example.com", "Booking Confirmed", unittest.mock.ANY)
        mock_save.assert_called_once()
        self.assertEqual(result, "🔄 Synced 2 bookings")

    # New: cancel_slot tests
    @patch("slot_management.get_calendar_service")
    @patch("slot_management.save_slots")
    @patch("slot_management.load_slots")
    def test_volunteer_cancels_slot(self, mock_load, mock_save, mock_service):
        mock_slot = {
            "id": "abc123",
            "volunteer": "volunteer@example.com",
            "booked_by": "student@example.com",
            "status": "booked"
        }
        mock_load.return_value = [mock_slot]
        mock_service.return_value.events.return_value.delete.return_value.execute.return_value = {}

        response = cancel_slot("abc123", "volunteer@example.com")
        self.assertEqual(response, "✅ Slot canceled and removed")
        mock_service.return_value.events.return_value.delete.assert_called_once()
        mock_save.assert_called_once()

    @patch("slot_management.get_calendar_service")
    @patch("slot_management.save_slots")
    @patch("slot_management.load_slots")
    def test_student_cancels_slot(self, mock_load, mock_save, mock_service):
        mock_slot = {
            "id": "abc123",
            "volunteer": "volunteer@example.com",
            "booked_by": "student@example.com",
            "status": "booked"
        }
        mock_load.return_value = [mock_slot]
        mock_service.return_value.events.return_value.get.return_value.execute.return_value = {
            "summary": "Code Clinic Session",
            "description": "Volunteer: volunteer@example.com"
        }
        mock_service.return_value.events.return_value.update.return_value.execute.return_value = {}

        response = cancel_slot("abc123", "student@example.com")
        self.assertEqual(response, "✅ Booking canceled")
        self.assertIsNone(mock_slot["booked_by"])
        self.assertEqual(mock_slot["status"], "available")
        mock_save.assert_called_once()

    @patch("slot_management.load_slots")
    def test_cancel_slot_not_found(self, mock_load):
        mock_load.return_value = []
        response = cancel_slot("not-there", "anyone@example.com")
        self.assertEqual(response, "❌ Slot not found")
