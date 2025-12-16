## Quick orientation for AI coding agents

This small repo is a Django-based video/meeting demo (SignSpeak Meet). The goal of these notes is to get an AI coding agent productive quickly by highlighting the project's structure, conventions, and concrete examples to edit or extend.

Key facts (high value, concrete):
- This is a Django project (root `manage.py`, settings at `meet_clone/settings.py`).
- Custom user model: `users.models.CustomUser` is used (see `AUTH_USER_MODEL = 'users.CustomUser'` in `meet_clone/settings.py`). The app uses email as the username field: `USERNAME_FIELD = 'email'` and no `username` field.
- Phone-login flow: `users.views.phone_login` will create a new `CustomUser` with a temporary email and call `user.set_unusable_password()` — expect accounts created for phone logins to have no usable password.

Realtime & media stack:
- Channels/ASGI are enabled in `meet_clone/asgi.py` using `AuthMiddlewareStack`, so WebSocket `scope['user']` is the Django user (session cookie is used for auth on websockets).
- WebSocket consumers live in `video_app/consumers.py`. Important patterns:
  - Meeting websocket: messages use types like `webrtc_offer`, `webrtc_answer`, `ice_candidate`, and user join/leave events. Consumers rely on `self.scope['user']` for identity.
  - Chat websocket saves messages via `database_sync_to_async` to `ChatMessage`.
- Front-end JS that interacts with websockets and WebRTC: `static/css/js/main.js` (initializes `SignSpeakMeet`, opens `ws://.../ws/meeting/<room_id>/` and `ws://.../ws/chat/<room_id>/`). Use these exact endpoints when editing consumers or routing.

Meeting and join-request flow (where to change behavior):
- Meeting creation and join logic: `video_app.views.create_meeting`, `join_meeting`, `meeting_room`.
- Approval flow: `video_app.views.handle_join_request` (POST endpoint used by UI buttons). The UI polls `/video/get-pending-requests/<room_id>/` (see `video_app.views.get_pending_requests`) every ~3s from `templates/video_app/meeting_room.html`.

Where to look for UI pieces:
- Main meeting UI: `templates/video_app/meeting_room.html` (contains JS that updates pending requests, request handling, and hooks to the global `signSpeakApp`).
- Login and registration: `templates/registration/login.html`, `templates/users/register.html` and `users.views.register` / `users.forms.CustomUserCreationForm`.

Project-specific conventions and gotchas (do not assume defaults):
- Email-first authentication: everywhere you'll see `user.email` used as identifier (not `user.username`). When generating or validating login/register flows, use `email` consistently.
- Phone-login creates a DB user but with unusable password and a temp email; handle this when adding password-reset or external auth flows.
- WebSocket auth is via session cookie + Channels `AuthMiddlewareStack`. When debugging websocket auth issues, verify session cookie presence and switch to `daphne` or an ASGI server rather than `runserver` in production.

Common edits an agent may need to make (examples):
- Add a new websocket message type: modify `video_app/consumers.py` (handler name must match `'type'` key) and update `static/css/js/main.js` to send/handle the message.
- Change how join requests are notified: edit `video_app/views.get_pending_requests` for the API shape and update the client-side `checkMeetingPendingRequests()` in `templates/video_app/meeting_room.html`.
- Change auth identifier: if switching from email to phone, update `users.models.CustomUser` (USERNAME_FIELD) and all places using `user.email`.

Dev & runtime notes (how to run/debug):
- Local dev server: use the project root and run `python manage.py runserver` for quick HTTP dev. For websocket testing, use an ASGI server (Channels works under `runserver` for development but prefer `daphne`/`uvicorn` for more realistic testing).
- Database: default is SQLite at `db.sqlite3` (see `meet_clone/settings.py`). Migrations live under each app's `migrations/` folder.

Examples (copy-paste targets):
- Reference to custom user model: `AUTH_USER_MODEL = 'users.CustomUser'` (edit in `meet_clone/settings.py` if renaming)
- Phone-login user creation: in `users.views.phone_login` the code uses `user.set_unusable_password()` and `email=f"{phone_number}@temp.com"` — change both if you change the phone-login UX.
- WebSocket URL used by client: `ws://${window.location.host}/ws/meeting/${roomId}/` (see `static/css/js/main.js`)

If something is unclear / non-discoverable from code:
- Confirm where authentication/session state is stored in your deployment (DB sessions vs cache). The repo uses Django defaults; if you store auth/session tokens externally, tell the agent explicitly so it doesn't assume DB-backed sessions.

Next step for an AI agent: open these files first for edits: 
 - `meet_clone/settings.py` (auth, static, DB),
 - `users/models.py` and `users/views.py` (auth behavior),
 - `video_app/consumers.py` and `video_app/views.py` (realtime logic),
 - `templates/video_app/meeting_room.html` and `static/css/js/main.js` (client behavior).

Please review and tell me if the repository stores auth/session data outside the DB (your last note suggested it might not be stored in the database) — if so, tell me where and I'll update these instructions immediately.
