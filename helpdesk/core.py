# Smart IT Support and Helpdesk System
# Developed by Abdalmahmoud Adil Alnoor Suliman
# عبدالمحمود عادل النور سليمان
"""Core domain logic, SQLite storage, auth, classification, SLA and analytics.

Python standard library only. No external runtime dependencies.
Smart classification is honest rule based keyword scoring, not an LLM.
"""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
from datetime import datetime, timedelta, timezone

DEVELOPER = "Abdalmahmoud Adil Alnoor Suliman"
DEVELOPER_AR = "عبدالمحمود عادل النور سليمان"

ROLES = ("customer", "agent", "admin")
STATUSES = ("new", "open", "in-progress", "waiting", "resolved", "closed")
PRIORITIES = ("low", "medium", "high", "critical")
CATEGORIES = ("network", "hardware", "software", "account", "email", "security", "printer", "other")
SLA_HOURS = {"critical": 4, "high": 8, "medium": 24, "low": 72}
STATUS_FLOW = {
    "new": {"open", "in-progress", "waiting", "resolved", "closed"},
    "open": {"in-progress", "waiting", "resolved", "closed"},
    "in-progress": {"waiting", "resolved", "closed", "open"},
    "waiting": {"in-progress", "resolved", "closed", "open"},
    "resolved": {"closed", "open"},
    "closed": {"open"},
}

# Rule based classification dictionary, Arabic and English.
KEYWORDS = {
    "network": ["wifi", "wi-fi", "internet", "network", "vpn", "router", "connection", "offline", "شبكة", "انترنت", "إنترنت", "واي فاي", "اتصال", "راوتر"],
    "hardware": ["laptop", "screen", "keyboard", "mouse", "battery", "monitor", "computer wont start", "جهاز", "شاشة", "لوحة مفاتيح", "بطارية", "حاسوب", "لابتوب"],
    "software": ["install", "application", "software", "crash", "update", "excel", "office", "برنامج", "تطبيق", "تثبيت", "تحديث", "يتعطل"],
    "account": ["password", "login", "account", "locked", "access", "permission", "كلمة المرور", "تسجيل الدخول", "حساب", "صلاحية", "مقفل"],
    "email": ["email", "outlook", "mailbox", "inbox", "بريد", "ايميل", "إيميل", "رسائل"],
    "security": ["virus", "malware", "phishing", "security", "suspicious", "hack", "فيروس", "أمن", "اختراق", "مشبوه", "تصيد"],
    "printer": ["printer", "printing", "paper jam", "toner", "طابعة", "طباعة", "حبر", "ورق"],
}
URGENT_WORDS = ["urgent", "critical", "down", "outage", "cannot work", "stopped", "عاجل", "متوقف", "لا يعمل", "توقف", "حرج"]
HIGH_WORDS = ["important", "deadline", "today", "blocked", "مهم", "اليوم", "معطل"]


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def parse_iso(value):
    try:
        return datetime.fromisoformat(value)
    except Exception:
        return datetime.now(timezone.utc)


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 120000)
    return salt, digest.hex()


def verify_password(password, salt, expected):
    _, digest = hash_password(password, salt)
    return hmac.compare_digest(digest, expected)


def classify(text):
    """Return category, priority, confidence and matched terms. Rule based."""
    low = (text or "").lower()
    scores = {}
    matched = {}
    for cat, words in KEYWORDS.items():
        hits = [w for w in words if w.lower() in low]
        if hits:
            scores[cat] = len(hits)
            matched[cat] = hits
    if scores:
        category = max(scores, key=lambda k: scores[k])
        total = sum(scores.values())
        confidence = round(min(0.98, 0.55 + 0.45 * scores[category] / max(total, 1)), 2)
    else:
        category, confidence = "other", 0.35
    if any(w in low for w in URGENT_WORDS):
        priority = "critical" if any(w in low for w in ["down", "outage", "متوقف", "توقف"]) else "high"
    elif any(w in low for w in HIGH_WORDS):
        priority = "high"
    elif category in ("security",):
        priority = "high"
    else:
        priority = "medium"
    return {"category": category, "priority": priority, "confidence": confidence,
            "matched": matched.get(category, []), "method": "rule-based keyword scoring"}


def sla_deadline(priority, created=None):
    created = created or datetime.now(timezone.utc)
    return (created + timedelta(hours=SLA_HOURS.get(priority, 24))).isoformat()


def sla_state(ticket, at=None):
    at = at or datetime.now(timezone.utc)
    deadline = parse_iso(ticket["sla_deadline"])
    remaining = (deadline - at).total_seconds() / 3600
    done = ticket["status"] in ("resolved", "closed")
    return {"deadline": ticket["sla_deadline"], "hoursRemaining": round(remaining, 2),
            "breached": (remaining < 0 and not done), "atRisk": (0 <= remaining <= 2 and not done),
            "met": done and parse_iso(ticket.get("resolved_at") or ticket["updated_at"]) <= deadline}


class Helpdesk:
    """SQLite backed helpdesk service. Developed by Abdalmahmoud Adil Alnoor Suliman."""

    def __init__(self, db_path="helpdesk.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self._schema()
        self.seed()

    def _schema(self):
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
          role TEXT NOT NULL, salt TEXT NOT NULL, password_hash TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS tickets(
          id INTEGER PRIMARY KEY AUTOINCREMENT, reference TEXT UNIQUE NOT NULL, title TEXT NOT NULL,
          description TEXT NOT NULL, category TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL,
          requester_id INTEGER NOT NULL, assignee_id INTEGER, sla_deadline TEXT NOT NULL,
          rating INTEGER, rating_comment TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL, resolved_at TEXT);
        CREATE TABLE IF NOT EXISTS comments(
          id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id INTEGER NOT NULL, author_id INTEGER NOT NULL,
          body TEXT NOT NULL, internal INTEGER DEFAULT 0, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS kb(
          id INTEGER PRIMARY KEY AUTOINCREMENT, title_en TEXT, title_ar TEXT, body_en TEXT, body_ar TEXT,
          category TEXT, tags TEXT, helpful INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS notifications(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, title TEXT, body TEXT,
          is_read INTEGER DEFAULT 0, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS attachments(
          id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id INTEGER NOT NULL, filename TEXT, size_bytes INTEGER,
          content_type TEXT, created_at TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
        CREATE INDEX IF NOT EXISTS idx_tickets_category ON tickets(category);
        CREATE INDEX IF NOT EXISTS idx_comments_ticket ON comments(ticket_id);
        """)
        self.conn.commit()

    # ---------- users and auth ----------
    def create_user(self, name, email, password, role="customer"):
        if role not in ROLES:
            raise ValueError("invalid role")
        if not name or "@" not in (email or "") or len(password or "") < 8:
            raise ValueError("name, valid email and password of 8+ characters required")
        salt, digest = hash_password(password)
        try:
            cur = self.conn.execute(
                "INSERT INTO users(name,email,role,salt,password_hash,created_at) VALUES(?,?,?,?,?,?)",
                (name.strip(), email.strip().lower(), role, salt, digest, now_iso()))
            self.conn.commit()
        except sqlite3.IntegrityError:
            raise ValueError("email already registered")
        return self.get_user(cur.lastrowid)

    def get_user(self, user_id):
        row = self.conn.execute("SELECT id,name,email,role,created_at FROM users WHERE id=?", (user_id,)).fetchone()
        return dict(row) if row else None

    def list_users(self, role=None):
        q = "SELECT id,name,email,role,created_at FROM users"
        args = []
        if role:
            q += " WHERE role=?"; args.append(role)
        return [dict(r) for r in self.conn.execute(q + " ORDER BY id", args)]

    def login(self, email, password):
        row = self.conn.execute("SELECT * FROM users WHERE email=?", ((email or "").lower(),)).fetchone()
        if not row or not verify_password(password or "", row["salt"], row["password_hash"]):
            raise ValueError("invalid email or password")
        token = secrets.token_urlsafe(32)
        self.conn.execute("INSERT INTO sessions(token,user_id,created_at) VALUES(?,?,?)", (token, row["id"], now_iso()))
        self.conn.commit()
        return {"token": token, "user": self.get_user(row["id"])}

    def user_for_token(self, token):
        if not token:
            return None
        row = self.conn.execute("SELECT user_id FROM sessions WHERE token=?", (token,)).fetchone()
        return self.get_user(row["user_id"]) if row else None

    def logout(self, token):
        self.conn.execute("DELETE FROM sessions WHERE token=?", (token,)); self.conn.commit()
        return True

    # ---------- notifications ----------
    def notify(self, user_id, title, body):
        if not user_id:
            return
        self.conn.execute("INSERT INTO notifications(user_id,title,body,created_at) VALUES(?,?,?,?)",
                          (user_id, title, body, now_iso())); self.conn.commit()

    def notifications(self, user_id, unread_only=False):
        q = "SELECT * FROM notifications WHERE user_id=?"
        if unread_only:
            q += " AND is_read=0"
        return [dict(r) for r in self.conn.execute(q + " ORDER BY id DESC LIMIT 100", (user_id,))]

    def mark_notifications_read(self, user_id):
        self.conn.execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (user_id,)); self.conn.commit()
        return True

    # ---------- tickets ----------
    def create_ticket(self, requester_id, title, description, category=None, priority=None, attachments=None):
        if not title or not description:
            raise ValueError("title and description required")
        suggestion = classify(title + " " + description)
        category = category if category in CATEGORIES else suggestion["category"]
        priority = priority if priority in PRIORITIES else suggestion["priority"]
        created = datetime.now(timezone.utc)
        ref = "HD-" + str(int(time.time()))[-6:] + secrets.token_hex(2).upper()
        cur = self.conn.execute(
            """INSERT INTO tickets(reference,title,description,category,priority,status,requester_id,
               sla_deadline,created_at,updated_at) VALUES(?,?,?,?,?,'new',?,?,?,?)""",
            (ref, title.strip(), description.strip(), category, priority, requester_id,
             sla_deadline(priority, created), created.isoformat(), created.isoformat()))
        self.conn.commit()
        ticket_id = cur.lastrowid
        for att in attachments or []:
            self.add_attachment(ticket_id, att.get("filename", "file"), att.get("sizeBytes", 0), att.get("contentType", ""))
        for agent in self.list_users("agent") + self.list_users("admin"):
            self.notify(agent["id"], "New ticket " + ref, title)
        ticket = self.get_ticket(ticket_id)
        ticket["suggestion"] = suggestion
        ticket["suggestedArticles"] = self.suggest_kb(title + " " + description)
        return ticket

    def _ticket_dict(self, row):
        t = dict(row)
        t["sla"] = sla_state(t)
        t["requester"] = self.get_user(t["requester_id"])
        t["assignee"] = self.get_user(t["assignee_id"]) if t["assignee_id"] else None
        return t

    def get_ticket(self, ticket_id):
        row = self.conn.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not row:
            raise ValueError("ticket not found")
        t = self._ticket_dict(row)
        t["comments"] = self.comments(ticket_id)
        t["attachments"] = [dict(r) for r in self.conn.execute(
            "SELECT * FROM attachments WHERE ticket_id=? ORDER BY id", (ticket_id,))]
        return t

    def list_tickets(self, user=None, status=None, category=None, priority=None, search=None, assignee_id=None):
        q = "SELECT * FROM tickets WHERE 1=1"; args = []
        if user and user["role"] == "customer":
            q += " AND requester_id=?"; args.append(user["id"])
        for field, val in (("status", status), ("category", category), ("priority", priority), ("assignee_id", assignee_id)):
            if val:
                q += f" AND {field}=?"; args.append(val)
        if search:
            q += " AND (title LIKE ? OR description LIKE ? OR reference LIKE ?)"
            args += [f"%{search}%"] * 3
        rows = self.conn.execute(q + " ORDER BY CASE priority WHEN 'critical' THEN 0 WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END, id DESC", args)
        return [self._ticket_dict(r) for r in rows]

    def update_status(self, ticket_id, status, actor=None):
        ticket = self.get_ticket(ticket_id)
        if status not in STATUSES:
            raise ValueError("invalid status")
        if status != ticket["status"] and status not in STATUS_FLOW[ticket["status"]]:
            raise ValueError(f"cannot move from {ticket['status']} to {status}")
        resolved = now_iso() if status in ("resolved", "closed") else ticket.get("resolved_at")
        self.conn.execute("UPDATE tickets SET status=?,updated_at=?,resolved_at=? WHERE id=?",
                          (status, now_iso(), resolved, ticket_id)); self.conn.commit()
        self.notify(ticket["requester_id"], "Ticket updated " + ticket["reference"], "Status: " + status)
        return self.get_ticket(ticket_id)

    def assign(self, ticket_id, assignee_id):
        agent = self.get_user(assignee_id)
        if not agent or agent["role"] not in ("agent", "admin"):
            raise ValueError("assignee must be an agent or admin")
        ticket = self.get_ticket(ticket_id)
        self.conn.execute("UPDATE tickets SET assignee_id=?,status=CASE WHEN status='new' THEN 'open' ELSE status END,updated_at=? WHERE id=?",
                          (assignee_id, now_iso(), ticket_id)); self.conn.commit()
        self.notify(assignee_id, "Ticket assigned " + ticket["reference"], ticket["title"])
        return self.get_ticket(ticket_id)

    def auto_assign(self, ticket_id):
        agents = self.list_users("agent")
        if not agents:
            raise ValueError("no agents available")
        loads = {a["id"]: self.conn.execute(
            "SELECT COUNT(*) c FROM tickets WHERE assignee_id=? AND status NOT IN ('resolved','closed')",
            (a["id"],)).fetchone()["c"] for a in agents}
        best = min(agents, key=lambda a: loads[a["id"]])
        return self.assign(ticket_id, best["id"])

    def add_comment(self, ticket_id, author_id, body, internal=False):
        if not body:
            raise ValueError("comment body required")
        ticket = self.get_ticket(ticket_id)
        cur = self.conn.execute("INSERT INTO comments(ticket_id,author_id,body,internal,created_at) VALUES(?,?,?,?,?)",
                                (ticket_id, author_id, body.strip(), 1 if internal else 0, now_iso()))
        self.conn.commit()
        target = ticket["assignee_id"] if author_id == ticket["requester_id"] else ticket["requester_id"]
        self.notify(target, "New comment " + ticket["reference"], body[:120])
        return dict(self.conn.execute("SELECT * FROM comments WHERE id=?", (cur.lastrowid,)).fetchone())

    def comments(self, ticket_id):
        out = []
        for r in self.conn.execute("SELECT * FROM comments WHERE ticket_id=? ORDER BY id", (ticket_id,)):
            c = dict(r); c["author"] = self.get_user(c["author_id"]); out.append(c)
        return out

    def rate(self, ticket_id, rating, comment=""):
        if rating not in (1, 2, 3, 4, 5):
            raise ValueError("rating must be 1 to 5")
        ticket = self.get_ticket(ticket_id)
        if ticket["status"] not in ("resolved", "closed"):
            raise ValueError("only resolved or closed tickets can be rated")
        self.conn.execute("UPDATE tickets SET rating=?,rating_comment=?,updated_at=? WHERE id=?",
                          (rating, comment, now_iso(), ticket_id)); self.conn.commit()
        return self.get_ticket(ticket_id)

    def add_attachment(self, ticket_id, filename, size_bytes=0, content_type=""):
        safe = re.sub(r"[^A-Za-z0-9._-]", "-", filename or "file")
        cur = self.conn.execute("INSERT INTO attachments(ticket_id,filename,size_bytes,content_type,created_at) VALUES(?,?,?,?,?)",
                                (ticket_id, safe, int(size_bytes or 0), content_type, now_iso()))
        self.conn.commit()
        return dict(self.conn.execute("SELECT * FROM attachments WHERE id=?", (cur.lastrowid,)).fetchone())

    # ---------- knowledge base ----------
    def add_kb(self, title_en, title_ar, body_en, body_ar, category="other", tags=""):
        cur = self.conn.execute("INSERT INTO kb(title_en,title_ar,body_en,body_ar,category,tags) VALUES(?,?,?,?,?,?)",
                                (title_en, title_ar, body_en, body_ar, category, tags)); self.conn.commit()
        return dict(self.conn.execute("SELECT * FROM kb WHERE id=?", (cur.lastrowid,)).fetchone())

    def search_kb(self, query=""):
        rows = [dict(r) for r in self.conn.execute("SELECT * FROM kb ORDER BY helpful DESC, id")]
        if not query:
            return rows
        q = query.lower()
        def score(a):
            text = " ".join(str(a[k] or "") for k in a).lower()
            return sum(3 if w in (a["title_en"] or "").lower() or w in (a["title_ar"] or "") else 1
                       for w in q.split() if w in text)
        ranked = [(score(a), a) for a in rows]
        return [a for s, a in sorted(ranked, key=lambda x: -x[0]) if s > 0]

    def suggest_kb(self, text, limit=3):
        cat = classify(text)["category"]
        found = self.search_kb(text)
        same = [dict(r) for r in self.conn.execute("SELECT * FROM kb WHERE category=?", (cat,))]
        merged, seen = [], set()
        for a in found + same:
            if a["id"] not in seen:
                seen.add(a["id"]); merged.append(a)
        return merged[:limit]

    def mark_helpful(self, article_id):
        self.conn.execute("UPDATE kb SET helpful=helpful+1 WHERE id=?", (article_id,)); self.conn.commit()
        row = self.conn.execute("SELECT * FROM kb WHERE id=?", (article_id,)).fetchone()
        if not row:
            raise ValueError("article not found")
        return dict(row)

    # ---------- analytics ----------
    def analytics(self):
        tickets = [dict(r) for r in self.conn.execute("SELECT * FROM tickets")]
        def counts(field):
            out = {}
            for t in tickets:
                out[t[field]] = out.get(t[field], 0) + 1
            return out
        ratings = [t["rating"] for t in tickets if t["rating"]]
        resolved = [t for t in tickets if t["status"] in ("resolved", "closed")]
        sla_met = sum(1 for t in resolved if sla_state(t)["met"])
        breached = sum(1 for t in tickets if sla_state(t)["breached"])
        at_risk = sum(1 for t in tickets if sla_state(t)["atRisk"])
        workload = {}
        for a in self.list_users("agent") + self.list_users("admin"):
            workload[a["name"]] = sum(1 for t in tickets if t["assignee_id"] == a["id"] and t["status"] not in ("resolved", "closed"))
        return {
            "developer": DEVELOPER, "total": len(tickets), "open": len(tickets) - len(resolved),
            "resolved": len(resolved), "byStatus": counts("status"), "byCategory": counts("category"),
            "byPriority": counts("priority"), "averageRating": round(sum(ratings) / len(ratings), 2) if ratings else None,
            "ratedCount": len(ratings), "slaCompliancePercent": round(100 * sla_met / len(resolved), 1) if resolved else 100.0,
            "breached": breached, "atRisk": at_risk, "agentWorkload": workload,
            "kbArticles": self.conn.execute("SELECT COUNT(*) c FROM kb").fetchone()["c"],
            "users": self.conn.execute("SELECT COUNT(*) c FROM users").fetchone()["c"],
        }

    # ---------- seed demo data, clearly labelled demo ----------
    def seed(self):
        if self.conn.execute("SELECT COUNT(*) c FROM users").fetchone()["c"]:
            return
        admin = self.create_user("Demo Admin", "admin@demo.local", "Admin123!", "admin")
        agent = self.create_user("Demo Agent Sara", "agent@demo.local", "Agent123!", "agent")
        agent2 = self.create_user("Demo Agent Omar", "agent2@demo.local", "Agent123!", "agent")
        customer = self.create_user("Demo Customer", "customer@demo.local", "Customer123!", "customer")
        kb = [
            ("Reset your password safely", "إعادة تعيين كلمة المرور بأمان", "Open the account portal, choose forgot password, verify your identity, then set a strong unique password and sign in again.", "افتح بوابة الحساب واختر نسيت كلمة المرور وتحقق من هويتك ثم عين كلمة مرور قوية وفريدة وسجل الدخول مجددا.", "account", "password login account"),
            ("Fix Wi-Fi connection drops", "إصلاح انقطاع الواي فاي", "Restart the router, forget and rejoin the network, move closer to the access point, and update the wireless driver.", "أعد تشغيل الراوتر واحذف الشبكة ثم انضم إليها مجددا واقترب من نقطة الوصول وحدث تعريف الشبكة اللاسلكية.", "network", "wifi internet network router"),
            ("Outlook is not receiving email", "أوتلوك لا يستقبل البريد", "Check mailbox storage, work offline mode, junk folder, and account sync settings, then restart Outlook.", "تحقق من مساحة صندوق البريد ووضع عدم الاتصال ومجلد الرسائل غير المرغوبة وإعدادات المزامنة ثم أعد تشغيل أوتلوك.", "email", "outlook email mailbox inbox"),
            ("Printer paper jam checklist", "قائمة إصلاح انحشار ورق الطابعة", "Turn the printer off, remove jammed paper gently in the feed direction, check toner, and print a test page.", "أوقف الطابعة وأزل الورق المنحشر بلطف باتجاه التغذية وتحقق من الحبر واطبع صفحة اختبار.", "printer", "printer printing paper jam toner"),
            ("Report a suspicious message", "الإبلاغ عن رسالة مشبوهة", "Do not click links or open attachments. Forward the message to the security team and delete it from your inbox.", "لا تنقر الروابط ولا تفتح المرفقات. حول الرسالة إلى فريق الأمن واحذفها من صندوق الوارد.", "security", "phishing virus security suspicious"),
            ("Laptop screen stays black", "شاشة اللابتوب سوداء", "Hold power for ten seconds, connect the charger, try an external monitor, and note any beep or light pattern for the agent.", "اضغط زر الطاقة عشر ثوان ووصل الشاحن وجرب شاشة خارجية وسجل أي صوت أو نمط إضاءة للفني.", "hardware", "laptop screen monitor battery"),
            ("Install approved software", "تثبيت برنامج معتمد", "Use the company software catalog, confirm the version, restart after installation, and keep the installer log if it fails.", "استخدم كتالوج برامج الشركة وتأكد من الإصدار وأعد التشغيل بعد التثبيت واحتفظ بسجل التثبيت عند الفشل.", "software", "install software application update"),
            ("VPN connection guide", "دليل اتصال الشبكة الخاصة", "Connect to stable internet first, sign in to VPN with multifactor approval, and reconnect if your IP address changes.", "اتصل بانترنت مستقر أولا وسجل الدخول إلى الشبكة الخاصة مع التحقق متعدد العوامل وأعد الاتصال عند تغير عنوانك.", "network", "vpn network connection"),
        ]
        for item in kb:
            self.add_kb(*item)
        demo = [
            ("Wi-Fi keeps dropping in meeting room", "Demo ticket. The wifi network disconnects every few minutes during meetings.", "network", "high", agent["id"], "in-progress"),
            ("Password locked after travel", "Demo ticket. My account is locked and I cannot login.", "account", "medium", agent["id"], "open"),
            ("Outlook inbox not updating", "Demo ticket. Email stopped syncing this morning.", "email", "medium", agent2["id"], "waiting"),
            ("Printer paper jam on floor two", "Demo ticket. Printer shows paper jam and toner warning.", "printer", "low", None, "new"),
            ("Suspicious email with invoice", "Demo ticket. A suspicious phishing email arrived, urgent review please.", "security", "critical", agent2["id"], "in-progress"),
            ("Excel crashes on large file", "Demo ticket. The application crashes when opening the monthly report.", "software", "medium", agent["id"], "resolved"),
            ("Laptop battery drains fast", "Demo ticket. Battery lasts one hour only.", "hardware", "low", agent2["id"], "resolved"),
            ("VPN cannot connect from home", "Demo ticket. VPN connection fails, I cannot work remotely today.", "network", "high", None, "new"),
        ]
        for title, desc, cat, pri, assignee, status in demo:
            t = self.create_ticket(customer["id"], title, desc, cat, pri)
            if assignee:
                self.assign(t["id"], assignee)
            if status not in ("new", "open"):
                # Walk the allowed flow.
                current = self.get_ticket(t["id"])["status"]
                if current == "new":
                    self.update_status(t["id"], "open")
                if status != "open":
                    self.update_status(t["id"], "in-progress" if status in ("waiting", "resolved") else status)
                if status in ("waiting", "resolved"):
                    self.update_status(t["id"], status)
            if status == "resolved":
                self.rate(t["id"], 5, "Demo rating. Fast and clear help.")
        self.add_comment(1, agent["id"], "Demo comment. Checking the access point logs now.")
        self.add_comment(1, customer["id"], "Demo comment. It dropped again at the start of the meeting.")
