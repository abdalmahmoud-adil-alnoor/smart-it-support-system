# Smart IT Support and Helpdesk System
# Developed by Abdalmahmoud Adil Alnoor Suliman
# عبدالمحمود عادل النور سليمان
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from helpdesk.core import Helpdesk, classify, hash_password, verify_password, sla_deadline, DEVELOPER
from helpdesk.server import make_handler
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class BackendTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.svc = Helpdesk(os.path.join(self.tmp.name, "test.db"))
        self.admin = self.svc.login("admin@demo.local", "Admin123!")["user"]
        self.agent = self.svc.login("agent@demo.local", "Agent123!")["user"]
        self.customer = self.svc.login("customer@demo.local", "Customer123!")["user"]

    def tearDown(self):
        self.svc.conn.close()
        self.tmp.cleanup()

    def test01_seed_demo_users_roles(self):
        roles = {u["email"]: u["role"] for u in self.svc.list_users()}
        self.assertEqual(roles["admin@demo.local"], "admin")
        self.assertEqual(roles["agent@demo.local"], "agent")
        self.assertEqual(roles["customer@demo.local"], "customer")

    def test02_password_hashing_not_plaintext(self):
        salt, digest = hash_password("Secret123!")
        self.assertNotIn("Secret123!", digest)
        self.assertTrue(verify_password("Secret123!", salt, digest))
        self.assertFalse(verify_password("wrong", salt, digest))

    def test03_login_rejects_wrong_password(self):
        with self.assertRaises(ValueError):
            self.svc.login("admin@demo.local", "nope-nope")

    def test04_register_and_login_customer(self):
        user = self.svc.create_user("New Person", "new@example.com", "Password123!")
        self.assertEqual(user["role"], "customer")
        self.assertIn("token", self.svc.login("new@example.com", "Password123!"))

    def test05_duplicate_email_rejected(self):
        with self.assertRaises(ValueError):
            self.svc.create_user("Copy", "admin@demo.local", "Password123!")

    def test06_classify_network_english(self):
        result = classify("Wi-Fi internet network keeps dropping, router offline")
        self.assertEqual(result["category"], "network")
        self.assertGreater(result["confidence"], 0.5)

    def test07_classify_account_arabic(self):
        result = classify("حسابي مقفل ولا أستطيع تسجيل الدخول وكلمة المرور لا تعمل")
        self.assertEqual(result["category"], "account")

    def test08_classify_security_priority_high(self):
        result = classify("Suspicious phishing email with virus")
        self.assertEqual(result["category"], "security")
        self.assertIn(result["priority"], ("high", "critical"))

    def test09_classify_urgent_outage_critical(self):
        self.assertEqual(classify("Network down, outage, cannot work")["priority"], "critical")

    def test10_sla_deadline_by_priority(self):
        from datetime import datetime, timezone
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.assertIn("2026-01-01T04", sla_deadline("critical", start))
        self.assertIn("2026-01-04", sla_deadline("low", start))

    def test11_create_ticket_smart_defaults_and_suggestions(self):
        ticket = self.svc.create_ticket(self.customer["id"], "Printer paper jam", "Printer printing fails, toner low")
        self.assertEqual(ticket["category"], "printer")
        self.assertTrue(ticket["reference"].startswith("HD-"))
        self.assertTrue(ticket["suggestedArticles"])
        self.assertIn("sla", ticket)

    def test12_create_ticket_validates_input(self):
        with self.assertRaises(ValueError):
            self.svc.create_ticket(self.customer["id"], "", "")

    def test13_status_workflow_and_invalid_transition(self):
        ticket = self.svc.create_ticket(self.customer["id"], "Laptop screen", "Screen flickers")
        self.svc.update_status(ticket["id"], "open")
        self.svc.update_status(ticket["id"], "in-progress")
        done = self.svc.update_status(ticket["id"], "resolved")
        self.assertEqual(done["status"], "resolved")
        with self.assertRaises(ValueError):
            self.svc.update_status(ticket["id"], "waiting")

    def test14_assignment_requires_agent(self):
        ticket = self.svc.create_ticket(self.customer["id"], "Email issue", "Outlook inbox stuck")
        with self.assertRaises(ValueError):
            self.svc.assign(ticket["id"], self.customer["id"])
        assigned = self.svc.assign(ticket["id"], self.agent["id"])
        self.assertEqual(assigned["assignee_id"], self.agent["id"])
        self.assertEqual(assigned["status"], "open")

    def test15_auto_assign_picks_agent(self):
        ticket = self.svc.create_ticket(self.customer["id"], "VPN issue", "VPN connection fails")
        assigned = self.svc.auto_assign(ticket["id"])
        self.assertIn(assigned["assignee"]["role"], ("agent", "admin"))

    def test16_comments_and_notifications(self):
        ticket = self.svc.create_ticket(self.customer["id"], "Software crash", "Application crash on update")
        self.svc.assign(ticket["id"], self.agent["id"])
        self.svc.add_comment(ticket["id"], self.customer["id"], "Still happening today")
        self.assertEqual(len(self.svc.comments(ticket["id"])), 1)
        self.assertTrue(self.svc.notifications(self.agent["id"]))

    def test17_rating_only_after_resolution(self):
        ticket = self.svc.create_ticket(self.customer["id"], "Battery issue", "Laptop battery drains")
        with self.assertRaises(ValueError):
            self.svc.rate(ticket["id"], 5)
        self.svc.update_status(ticket["id"], "resolved")
        rated = self.svc.rate(ticket["id"], 5, "Great")
        self.assertEqual(rated["rating"], 5)
        with self.assertRaises(ValueError):
            self.svc.rate(ticket["id"], 9)

    def test18_search_and_filters(self):
        self.svc.create_ticket(self.customer["id"], "Unique zebra network fault", "Internet offline")
        found = self.svc.list_tickets(self.admin, search="zebra")
        self.assertEqual(len(found), 1)
        self.assertTrue(all(t["category"] == "network" for t in self.svc.list_tickets(self.admin, category="network")))

    def test19_customer_sees_only_own_tickets(self):
        other = self.svc.create_user("Other", "other@example.com", "Password123!")
        self.svc.create_ticket(other["id"], "Private ticket", "Account locked")
        mine = self.svc.list_tickets(self.customer)
        self.assertTrue(all(t["requester_id"] == self.customer["id"] for t in mine))

    def test20_kb_search_bilingual_and_helpful(self):
        self.assertTrue(self.svc.search_kb("wifi"))
        self.assertTrue(self.svc.search_kb("طابعة"))
        article = self.svc.search_kb("password")[0]
        before = article["helpful"]
        self.assertEqual(self.svc.mark_helpful(article["id"])["helpful"], before + 1)

    def test21_analytics_shape_and_credit(self):
        data = self.svc.analytics()
        self.assertEqual(data["developer"], DEVELOPER)
        self.assertGreaterEqual(data["total"], 8)
        self.assertIn("byCategory", data)
        self.assertIn("slaCompliancePercent", data)
        self.assertIn("agentWorkload", data)

    def test22_attachment_metadata_sanitized(self):
        ticket = self.svc.create_ticket(self.customer["id"], "Screen photo", "Monitor flickers",
                                        attachments=[{"filename": "my screenshot!.png", "sizeBytes": 1234, "contentType": "image/png"}])
        self.assertEqual(ticket["attachments"][0]["filename"], "my-screenshot-.png")
        self.assertEqual(ticket["attachments"][0]["size_bytes"], 1234)

    def test23_notifications_mark_read(self):
        self.svc.notify(self.customer["id"], "Hello", "World")
        self.assertTrue(self.svc.notifications(self.customer["id"], unread_only=True))
        self.svc.mark_notifications_read(self.customer["id"])
        self.assertFalse(self.svc.notifications(self.customer["id"], unread_only=True))

    def test24_rest_api_health_login_and_tickets(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.svc))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with urllib.request.urlopen(base + "/api/health") as resp:
                health = json.loads(resp.read())
            self.assertEqual(health["developer"], DEVELOPER)
            req = urllib.request.Request(base + "/api/auth/login",
                data=json.dumps({"email": "admin@demo.local", "password": "Admin123!"}).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as resp:
                token = json.loads(resp.read())["token"]
            req = urllib.request.Request(base + "/api/tickets", headers={"Authorization": "Bearer " + token})
            with urllib.request.urlopen(req) as resp:
                payload = json.loads(resp.read())
            self.assertGreaterEqual(len(payload["tickets"]), 8)
            with urllib.request.urlopen(base + "/") as resp:
                html = resp.read().decode()
            self.assertIn(DEVELOPER, html)
        finally:
            server.shutdown()


class LiveDemoTests(unittest.TestCase):
    def read(self, name):
        with open(os.path.join(ROOT, "live-demo", name), encoding="utf-8") as fh:
            return fh.read()

    def test25_live_demo_files_and_credit(self):
        for name in ("index.html", "app.js", "style.css"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, "live-demo", name)))
        html = self.read("index.html")
        self.assertIn(DEVELOPER, html)
        self.assertIn("عبدالمحمود عادل النور سليمان", html)
        self.assertIn('href="style.css"', html)
        self.assertIn('src="app.js"', html)

    def test26_live_demo_no_external_cdn_no_emdash_no_underscore(self):
        for name in ("index.html", "app.js", "style.css"):
            text = self.read(name)
            self.assertNotIn("https://cdn", text)
            self.assertNotIn("http://cdn", text)
            self.assertNotIn("\u2014", text)
            self.assertNotIn("_", text, name)

    def test27_live_demo_features_present(self):
        js = self.read("app.js")
        for token in ("classify", "suggestKb", "slaInfo", "analytics", "localStorage",
                      "data-switch-user", "autoAssign", "saveRating", "notifications",
                      "renderDashboard", "renderTickets", "renderCreate", "renderKb",
                      "renderAnalytics", "admin@demo.local", "agent@demo.local", "customer@demo.local"):
            self.assertIn(token, js)

    def test28_live_demo_bilingual_keys_match(self):
        js = self.read("app.js")
        # Both language blocks must carry the same headline keys.
        for key in ("dashboard", "tickets", "analytics", "smartPanel", "slaCompliance", "rateTitle"):
            self.assertGreaterEqual(js.count(key + ":"), 2, key)
        self.assertIn('dir = state.lang === "ar" ? "rtl" : "ltr"', js)

    def test29_readme_license_and_images(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        self.assertIn(DEVELOPER, readme)
        self.assertNotIn("\u2014", readme)
        self.assertNotIn("_", readme)
        with open(os.path.join(ROOT, "LICENSE"), encoding="utf-8") as fh:
            self.assertIn(DEVELOPER, fh.read())
        for name in ("premium-preview.png", "premium-features.png"):
            path = os.path.join(ROOT, "assets", name)
            self.assertTrue(os.path.exists(path), name)
            self.assertGreater(os.path.getsize(path), 10000)


if __name__ == "__main__":
    unittest.main()
