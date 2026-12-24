# Smart IT Support and Helpdesk System
# Developed by Abdalmahmoud Adil Alnoor Suliman
# عبدالمحمود عادل النور سليمان
"""Render premium preview images from real seeded project analytics."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFont
from helpdesk.core import Helpdesk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
AR = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
W, H = 1200, 750
NAVY, BLUE, PURPLE, CYAN = (15, 42, 107), (37, 99, 235), (124, 58, 237), (6, 182, 212)
INK, MUTED, LINE, BG = (20, 33, 61), (102, 112, 133), (223, 230, 245), (238, 242, 251)


def font(path, size):
    return ImageFont.truetype(path, size)


def gradient(img, top, bottom):
    draw = ImageDraw.Draw(img)
    for y in range(img.height):
        ratio = y / img.height
        draw.line([(0, y), (img.width, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * ratio) for i in range(3)))


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, value, size=20, fill=INK, bold=True, anchor="la"):
    draw.text(xy, value, font=font(BOLD if bold else REG, size), fill=fill, anchor=anchor)


def arabic(draw, xy, value, size=20, fill=INK, anchor="la"):
    draw.text(xy, value, font=font(AR, size), fill=fill, anchor=anchor, direction="rtl", language="ar")


def credit(draw, y=706, dark=False):
    color = (219, 234, 254) if dark else MUTED
    text(draw, (48, y), "Developed by Abdalmahmoud Adil Alnoor Suliman", 19, color)
    arabic(draw, (1152, y), "عبدالمحمود عادل النور سليمان", 20, color, anchor="ra")


def preview(data, tickets):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    # Sidebar
    side = Image.new("RGB", (285, H))
    gradient(side, NAVY, PURPLE)
    img.paste(side, (0, 0))
    draw = ImageDraw.Draw(img)
    rounded(draw, (34, 34, 94, 94), 17, CYAN)
    text(draw, (64, 64), "IT", 26, (255, 255, 255), anchor="mm")
    text(draw, (108, 42), "Smart IT", 25, (255, 255, 255))
    text(draw, (108, 72), "Support", 25, (255, 255, 255))
    rounded(draw, (30, 122, 255, 196), 15, (43, 72, 160), (120, 150, 220))
    text(draw, (46, 136), "DEVELOPED BY", 12, (191, 219, 254))
    text(draw, (46, 156), "Abdalmahmoud Adil", 16, (255, 255, 255))
    text(draw, (46, 176), "Alnoor Suliman", 16, (255, 255, 255))
    nav = ["Dashboard", "Tickets", "Create ticket", "Knowledge base", "Analytics", "Notifications"]
    for i, item in enumerate(nav):
        y = 226 + i * 58
        if i == 0:
            rounded(draw, (28, y, 257, y + 46), 13, (255, 255, 255))
            text(draw, (52, y + 23), item, 18, BLUE, anchor="lm")
        else:
            text(draw, (52, y + 23), item, 18, (224, 231, 255), anchor="lm")
    arabic(draw, (142, 610), "دعم فني ذكي بالعربية والإنجليزية", 19, (219, 234, 254), anchor="ma")
    # Main heading
    text(draw, (325, 38), "Resolve IT issues faster,", 34, INK)
    text(draw, (325, 80), "with every deadline visible.", 34, BLUE)
    text(draw, (325, 128), "Demo data from the real seeded project database", 17, MUTED, bold=False)
    # KPI cards from real analytics
    kpis = [(str(data["total"]), "Total tickets"), (str(data["open"]), "Open tickets"),
            (str(data["slaCompliancePercent"]) + "%", "SLA compliance"),
            (str(data["averageRating"]) + " / 5", "Average rating")]
    for i, (value, label) in enumerate(kpis):
        x = 325 + i * 207
        rounded(draw, (x, 166, x + 188, 258), 18, (255, 255, 255), LINE, 2)
        draw.ellipse((x + 18, 184, x + 54, 220), fill=(232, 239, 255))
        text(draw, (x + 36, 202), ["#", "!", "%", "5"][i], 20, BLUE, anchor="mm")
        text(draw, (x + 68, 186), value, 27, INK)
        text(draw, (x + 20, 228), label, 15, MUTED, bold=False)
    # Priority queue card with real seeded tickets
    rounded(draw, (325, 282, 850, 668), 20, (255, 255, 255), LINE, 2)
    text(draw, (352, 306), "Priority queue", 23, INK)
    text(draw, (352, 336), "Highest priority and nearest SLA first", 15, MUTED, bold=False)
    colors = {"critical": (220, 38, 38), "high": (249, 115, 22), "medium": (217, 119, 6), "low": (22, 163, 74)}
    for i, ticket in enumerate(tickets[:4]):
        y = 372 + i * 72
        rounded(draw, (350, y, 825, y + 60), 14, (246, 248, 255), LINE)
        draw.ellipse((368, y + 24, 382, y + 38), fill=colors[ticket["priority"]])
        text(draw, (398, y + 10), ticket["title"][:42], 16, INK)
        text(draw, (398, y + 34), ticket["reference"] + "  ·  " + ticket["category"] + "  ·  " + ticket["status"], 13, MUTED, bold=False)
        rounded(draw, (716, y + 15, 808, y + 45), 15, (232, 239, 255))
        text(draw, (762, y + 30), ticket["priority"].title(), 14, BLUE, anchor="mm")
    # Category chart card
    rounded(draw, (872, 282, 1152, 668), 20, (255, 255, 255), LINE, 2)
    text(draw, (896, 306), "By category", 22, INK)
    cats = sorted(data["byCategory"].items(), key=lambda x: -x[1])[:6]
    peak = max(v for _, v in cats)
    for i, (name, value) in enumerate(cats):
        y = 352 + i * 50
        text(draw, (896, y), name.title(), 15, MUTED, bold=False)
        rounded(draw, (896, y + 22, 1128, y + 34), 6, (238, 242, 251))
        rounded(draw, (896, y + 22, 896 + int(232 * value / peak), y + 34), 6, BLUE if i % 2 == 0 else PURPLE)
        text(draw, (1128, y), str(value), 15, INK, anchor="ra")
    # Move credit into main area so sidebar text stays readable.
    draw.rectangle((285, 690, W, H), fill=BG)
    text(draw, (325, 708), "Developed by Abdalmahmoud Adil Alnoor Suliman", 18, MUTED)
    arabic(draw, (1152, 708), "عبدالمحمود عادل النور سليمان", 19, MUTED, anchor="ra")
    return img


def features(data):
    img = Image.new("RGB", (W, H), (255, 255, 255))
    gradient(img, (15, 42, 107), (88, 28, 175))
    draw = ImageDraw.Draw(img)
    text(draw, (60, 48), "Smart IT Support System", 42, (255, 255, 255))
    text(draw, (60, 104), "Premium helpdesk for customers, agents and admins", 22, (219, 234, 254), bold=False)
    arabic(draw, (1140, 52), "نظام الدعم الفني الذكي", 34, (255, 255, 255), anchor="ra")
    arabic(draw, (1140, 102), "عربي وإنجليزي مع اتجاه كامل", 20, (219, 234, 254), anchor="ra")
    cards = [
        ("Smart intake", "Rule based Arabic and English\nclassification with confidence"),
        ("SLA timers", "Critical 4h, high 8h, medium 24h,\nlow 72h, with risk alerts"),
        ("Full workflow", "Assign, comment, wait, resolve,\nclose and rate satisfaction"),
        ("Knowledge base", "Bilingual guides with suggested\nsolutions and helpful votes"),
        ("Roles and auth", "Customer, agent and admin with\nhashed passwords and sessions"),
        ("Live analytics", f"{data['total']} demo tickets, {data['kbArticles']} guides,\n{data['slaCompliancePercent']}% SLA compliance"),
    ]
    for i, (title, body) in enumerate(cards):
        x = 60 + (i % 3) * 368
        y = 168 + (i // 3) * 196
        rounded(draw, (x, y, x + 344, y + 172), 22, (255, 255, 255))
        draw.ellipse((x + 24, y + 24, x + 76, y + 76), fill=(232, 239, 255))
        text(draw, (x + 50, y + 50), ["S+", "SLA", "OK", "KB", "ID", "%"][i], 17, BLUE, anchor="mm")
        text(draw, (x + 92, y + 34), title, 24, INK)
        for j, line in enumerate(body.split("\n")):
            text(draw, (x + 26, y + 98 + j * 28), line, 18, MUTED, bold=False)
    rounded(draw, (60, 588, 1140, 664), 20, (255, 255, 255))
    text(draw, (88, 608), "Python standard library  ·  SQLite  ·  REST API  ·  Live demo  ·  Zero runtime dependencies", 19, INK)
    text(draw, (88, 638), "Honest demo data. Transparent rule based suggestions, not a fake AI claim.", 17, MUTED, bold=False)
    credit(draw, 692, dark=True)
    return img


def main():
    with tempfile.TemporaryDirectory() as tmp:
        svc = Helpdesk(os.path.join(tmp, "seed.db"))
        data = svc.analytics()
        tickets = svc.list_tickets(svc.login("admin@demo.local", "Admin123!")["user"])
        open_tickets = [t for t in tickets if t["status"] not in ("resolved", "closed")]
        os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
        preview(data, open_tickets).save(os.path.join(ROOT, "assets", "premium-preview.png"))
        features(data).save(os.path.join(ROOT, "assets", "premium-features.png"))
        print(data)


if __name__ == "__main__":
    main()
