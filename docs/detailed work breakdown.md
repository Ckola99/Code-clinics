# 🩺 Code Clinic Booking System — Feature & Responsibility Breakdown

## 🧩 Modules and Feature Breakdown

---

## 1. **Authentication & Role Recognition**
**👤 Assigned to: Dev 1 (Auth & Permissions)**

- [ ] Create `users.json` to store user credentials, roles, and info.
- [ ] Implement login via CLI: `./clinic login --user <email> --password <pwd>`.
- [ ] Identify roles: student vs volunteer.
- [ ] Basic session management (in-memory or session file).
- [ ] Restrict command access based on user role.

---

## 2. **CLI Menu & Interface**
**🧪 Assigned to: Dev 4 (CLI + Testing)**

- [ ] Design CLI menu structure for each user role.
- [ ] Implement command routing and navigation logic.
- [ ] Add help command: `--help` to each top-level command.
- [ ] Output to STDOUT (optionally log to file).
- [ ] Simulate CLI flow using unit tests (e.g. `unittest.mock`).

---

## 3. **Slot Viewing and Filtering**
**📅 Assigned to: Dev 2 (Booking Logic) & Dev 3 (Dashboard)**

- [ ] Maintain `slots.json` with fields: `id`, `date`, `time`, `status`, `volunteer`, `student`, `event_id`.
- [ ] View all/free/booked slots via CLI:
  - `./clinic view --all`
  - `./clinic view --free`
  - `./clinic view --mine`
- [ ] Add date/time and status filters.
- [ ] Sync and show current state from Google Calendar.

---

## 4. **Booking System (Students)**
**📚 Assigned to: Dev 2 (Booking Logic)**

- [ ] CLI command: `./clinic book --slot-id <id>`.
- [ ] Check for slot availability and user validity.
- [ ] Add booking to `slots.json` and Google Calendar.
- [ ] Confirm success or handle errors.

---

## 5. **Volunteering System (Volunteers)**
**💬 Assigned to: Dev 2 (Booking Logic)**

- [ ] CLI command: `./clinic volunteer --slot-id <id>`.
- [ ] Prevent duplicate volunteering.
- [ ] Update both `slots.json` and Google Calendar.
- [ ] Display confirmation.

---

## 6. **Booking Cancellation**
**❌ Assigned to: Dev 3 (Dashboard) & Dev 1 (Auth)**

- [ ] CLI command: `./clinic cancel --slot-id <id>`.
- [ ] Validate if user owns the booking.
- [ ] Remove from Google Calendar and `slots.json`.
- [ ] Print confirmation or error.

---

## 7. **Dashboard Views**
**📊 Assigned to: Dev 3 (Dashboard)**

- [ ] CLI: `./clinic dashboard`
  - Show upcoming slots.
  - Show volunteer/student history.
  - Filter by role.
- [ ] Clean output to STDOUT or file.

---

## 8. **Admin Commands (Data Cleanup)**
**🛠 Assigned to: Christopher (Lead) & Dev 4 (Assist)**

- [ ] `./clinic clean --invalid`: Remove orphaned or invalid slots.
- [ ] `./clinic sync`: Sync local files with Google Calendar.
- [ ] Output results and write logs.

---

## 9. **Google Calendar Integration**
**📆 Assigned to: Dev 2 (Booking Logic)**

- [ ] Setup service account access to:
  - Shared Code Clinic calendar
  - User personal calendar (OAuth/token)
- [ ] Implement:
  - Create events
  - Delete events
  - Fetch slot availability
- [ ] Save calendar `event_id` in `slots.json`.

---

## 10. **Logging and Data Persistence**
**📁 Assigned to: Dev 4**

- [ ] Store logs in `logs/cli.log`.
- [ ] JSON files for:
  - `slots.json`
  - `users.json`
  - `events.json`
- [ ] Maintain clean, extendable structures.

---

## 11. **Testing Suite**
**🧪 Assigned to: All (Dev 4 leads)**

- [ ] Unit tests for:
  - Authentication
  - Booking and cancellation
  - CLI command parsing
- [ ] Use `pytest` or `unittest`.
- [ ] Mock Google Calendar API.
- [ ] Collect test coverage reports.

---

## ✅ Iteration 0 Goals

- [ ] Create GitLab repo & setup protected branches
- [ ] Create `slots.json` and `users.json` structures
- [ ] Build CLI scaffold & initial menu tree
- [ ] Test basic Google Calendar API call
- [ ] Implement sample commands: `login`, `view-slots`

---

## 📅 Iteration Plan

| Iteration | Focus                                                                 |
|-----------|------------------------------------------------------------------------|
| Iteration 0 | Planning, diagramming, Git + initial boilerplate, test Google API     |
| Iteration 1 | Auth system + CLI layout + basic view slots                           |
| Iteration 2 | Bookings, volunteering + syncing with Google Calendar                 |
| Iteration 3 | Dashboard + Cancel booking + admin cleanup                            |
| Iteration 4 | Polishing, bug fixing, testing coverage, final documentation          |

---

