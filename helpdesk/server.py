# Smart IT Support and Helpdesk System
# Developed by Abdalmahmoud Adil Alnoor Suliman
# عبدالمحمود عادل النور سليمان
"""REST API and static live demo server, Python standard library only."""
import json
import mimetypes
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from .core import Helpdesk, classify, DEVELOPER, DEVELOPER_AR

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "live-demo")


def make_handler(service):
    class Handler(BaseHTTPRequestHandler):
        server_version = "SmartHelpdesk/1.0"

        def log_message(self, *args):
            pass

        def send_json(self, data, status=200):
            body = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Developer", DEVELOPER)
            self.end_headers()
            self.wfile.write(body)

        def body_json(self):
            length = int(self.headers.get("Content-Length") or 0)
            if not length:
                return {}
            return json.loads(self.rfile.read(length).decode() or "{}")

        def current_user(self):
            auth = self.headers.get("Authorization", "")
            token = auth[7:] if auth.startswith("Bearer ") else ""
            return service.user_for_token(token), token

        def require(self, roles=None):
            user, token = self.current_user()
            if not user:
                self.send_json({"error": "login required"}, 401); return None
            if roles and user["role"] not in roles:
                self.send_json({"error": "permission denied"}, 403); return None
            return user

        def do_GET(self):
            parsed = urlparse(self.path)
            path, query = parsed.path, {k: v[0] for k, v in parse_qs(parsed.query).items()}
            try:
                if path == "/api/health":
                    return self.send_json({"status": "ok", "developer": DEVELOPER, "developerAr": DEVELOPER_AR})
                if path == "/api/me":
                    user = self.require()
                    if user: return self.send_json({"user": user})
                    return
                if path == "/api/tickets":
                    user = self.require()
                    if user: return self.send_json({"tickets": service.list_tickets(
                        user, query.get("status"), query.get("category"), query.get("priority"), query.get("search"))})
                    return
                m = re.match(r"^/api/tickets/(\d+)$", path)
                if m:
                    user = self.require()
                    if not user: return
                    ticket = service.get_ticket(int(m.group(1)))
                    if user["role"] == "customer" and ticket["requester_id"] != user["id"]:
                        return self.send_json({"error": "permission denied"}, 403)
                    return self.send_json({"ticket": ticket})
                if path == "/api/kb":
                    return self.send_json({"articles": service.search_kb(query.get("search", ""))})
                if path == "/api/suggest":
                    text = query.get("text", "")
                    return self.send_json({"suggestion": classify(text), "articles": service.suggest_kb(text)})
                if path == "/api/notifications":
                    user = self.require()
                    if user: return self.send_json({"notifications": service.notifications(user["id"])})
                    return
                if path == "/api/analytics":
                    user = self.require(("agent", "admin"))
                    if user: return self.send_json({"analytics": service.analytics()})
                    return
                if path == "/api/users":
                    user = self.require(("agent", "admin"))
                    if user: return self.send_json({"users": service.list_users(query.get("role"))})
                    return
                return self.serve_static(path)
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, 400)

        def do_POST(self):
            path = urlparse(self.path).path
            try:
                data = self.body_json()
                if path == "/api/auth/register":
                    user = service.create_user(data.get("name"), data.get("email"), data.get("password"), "customer")
                    return self.send_json({"user": user}, 201)
                if path == "/api/auth/login":
                    return self.send_json(service.login(data.get("email"), data.get("password")))
                if path == "/api/auth/logout":
                    _, token = self.current_user(); service.logout(token)
                    return self.send_json({"ok": True})
                if path == "/api/tickets":
                    user = self.require()
                    if not user: return
                    ticket = service.create_ticket(user["id"], data.get("title"), data.get("description"),
                                                   data.get("category"), data.get("priority"), data.get("attachments"))
                    return self.send_json({"ticket": ticket}, 201)
                m = re.match(r"^/api/tickets/(\d+)/(status|assign|auto-assign|comments|rate|attachments)$", path)
                if m:
                    user = self.require()
                    if not user: return
                    tid, action = int(m.group(1)), m.group(2)
                    ticket = service.get_ticket(tid)
                    if user["role"] == "customer" and ticket["requester_id"] != user["id"]:
                        return self.send_json({"error": "permission denied"}, 403)
                    if action == "status":
                        if user["role"] == "customer" and data.get("status") not in ("closed", "open"):
                            return self.send_json({"error": "permission denied"}, 403)
                        return self.send_json({"ticket": service.update_status(tid, data.get("status"), user)})
                    if action == "assign":
                        if user["role"] not in ("agent", "admin"):
                            return self.send_json({"error": "permission denied"}, 403)
                        return self.send_json({"ticket": service.assign(tid, int(data.get("assigneeId")))})
                    if action == "auto-assign":
                        if user["role"] not in ("agent", "admin"):
                            return self.send_json({"error": "permission denied"}, 403)
                        return self.send_json({"ticket": service.auto_assign(tid)})
                    if action == "comments":
                        return self.send_json({"comment": service.add_comment(
                            tid, user["id"], data.get("body"), bool(data.get("internal")))}, 201)
                    if action == "rate":
                        return self.send_json({"ticket": service.rate(tid, int(data.get("rating")), data.get("comment", ""))})
                    if action == "attachments":
                        return self.send_json({"attachment": service.add_attachment(
                            tid, data.get("filename"), data.get("sizeBytes", 0), data.get("contentType", ""))}, 201)
                m = re.match(r"^/api/kb/(\d+)/helpful$", path)
                if m:
                    return self.send_json({"article": service.mark_helpful(int(m.group(1)))})
                if path == "/api/kb":
                    user = self.require(("agent", "admin"))
                    if not user: return
                    return self.send_json({"article": service.add_kb(
                        data.get("titleEn"), data.get("titleAr"), data.get("bodyEn"),
                        data.get("bodyAr"), data.get("category", "other"), data.get("tags", ""))}, 201)
                if path == "/api/notifications/read":
                    user = self.require()
                    if user:
                        service.mark_notifications_read(user["id"]); return self.send_json({"ok": True})
                    return
                return self.send_json({"error": "not found"}, 404)
            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                return self.send_json({"error": str(exc)}, 400)

        def serve_static(self, path):
            name = "index.html" if path in ("/", "") else path.lstrip("/")
            if ".." in name or name not in ("index.html", "app.js", "style.css"):
                return self.send_json({"error": "not found"}, 404)
            full = os.path.join(STATIC, name)
            if not os.path.exists(full):
                return self.send_json({"error": "live demo not found"}, 404)
            with open(full, "rb") as fh:
                data = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(full)[0] or "text/plain")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    return Handler


def serve(host="127.0.0.1", port=8765, db_path="helpdesk.db"):
    service = Helpdesk(db_path)
    server = ThreadingHTTPServer((host, port), make_handler(service))
    print(f"Smart IT Support by {DEVELOPER}")
    print(f"Open http://{host}:{port}  Demo admin admin@demo.local / Admin123!")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
