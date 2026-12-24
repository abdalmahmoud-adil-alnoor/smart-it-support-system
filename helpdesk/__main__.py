# Smart IT Support and Helpdesk System
# Developed by Abdalmahmoud Adil Alnoor Suliman
# عبدالمحمود عادل النور سليمان
"""Command line entry point. Developed by Abdalmahmoud Adil Alnoor Suliman."""
import argparse
from .core import Helpdesk, DEVELOPER
from .server import serve


def main():
    parser = argparse.ArgumentParser(description="Smart IT Support by " + DEVELOPER)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("serve", help="Run the web app and REST API")
    run.add_argument("--host", default="127.0.0.1")
    run.add_argument("--port", type=int, default=8765)
    run.add_argument("--db", default="helpdesk.db")
    stats = sub.add_parser("stats", help="Print analytics as text")
    stats.add_argument("--db", default="helpdesk.db")
    args = parser.parse_args()
    if args.command == "serve":
        serve(args.host, args.port, args.db)
    else:
        import json
        print(json.dumps(Helpdesk(args.db).analytics(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
