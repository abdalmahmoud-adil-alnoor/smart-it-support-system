# Smart IT Support and Helpdesk System

## نظام الدعم الفني الذكي ومكتب المساعدة

Developed by **Abdalmahmoud Adil Alnoor Suliman**

تطوير **عبدالمحمود عادل النور سليمان**

A premium, bilingual IT helpdesk for customers, support agents and admins. It combines a real Python and SQLite backend with a self contained browser live demo. The interface works in Arabic with full right to left layout and in English, on mobile and desktop, in light and dark mode.

Smart classification is honest and transparent: rule based keyword scoring in Arabic and English, with the matched terms and a confidence score shown to the user. It does not claim to be a large language model. A person can always override the suggestion.

## Live demo

The `live-demo` folder is a complete static app with no external CDN dependencies. It can be published as is on GitHub Pages or any static host, with `index.html` at the root of that folder. It stores its honest demo data in browser local storage, so visitors can create tickets, comment, change status, rate resolved work and watch analytics update, without a server.

Demo accounts are one click in the live demo sidebar. The same accounts are seeded in the backend:

| Role | Email | Password |
| --- | --- | --- |
| Admin | admin@demo.local | Admin123! |
| Agent | agent@demo.local | Agent123! |
| Agent | agent2@demo.local | Agent123! |
| Customer | customer@demo.local | Customer123! |

All seeded tickets, people and ratings are clearly labelled demo data.

## Features

1. Arabic RTL and English toggle with complete interface translations, 132 interface strings in each language with no missing keys.
2. Responsive premium dashboard for mobile and desktop, with dark mode.
3. One click demo accounts for admin, agent and customer roles.
4. Role based access: customers see only their own tickets, agents manage work, admins see analytics.
5. Secure backend authentication with salted PBKDF2 password hashing and bearer session tokens.
6. Ticket creation with title, description, category, priority and attachment metadata.
7. Smart rule based classification in Arabic and English with confidence and matched terms.
8. Suggested knowledge base solutions while typing a ticket.
9. Eight support categories: network, hardware, software, account, email, security, printer and other.
10. Four priorities with SLA targets: critical 4 hours, high 8 hours, medium 24 hours, low 72 hours.
11. Live SLA countdowns with at risk, breached and met states.
12. Full status workflow: new, open, in progress, waiting, resolved and closed, with invalid moves rejected in the backend.
13. Manual assignment to an agent.
14. Auto assignment to the least busy agent.
15. Ticket comments with notifications to the other side.
16. Attachment metadata with sanitized filenames.
17. Bilingual knowledge base with search in Arabic and English.
18. Helpful votes on knowledge articles.
19. Satisfaction star rating after resolution, with an optional comment in the backend.
20. Notification inbox with unread counts and mark all read.
21. Global search plus filters by status, category and priority.
22. Agent workload view so managers can balance the queue.
23. Admin analytics with category, status and priority charts, SLA compliance and average rating.
24. REST API, SQLite persistence, a command line server, and an automated test suite.

## Verified results from the seeded demo data

These numbers come from running the seeded project, not from marketing copy:

| Measure | Backend seed | Browser live demo seed |
| --- | ---: | ---: |
| Demo users | 4 | 4 |
| Demo tickets | 8 | 10 |
| Open tickets at seed time | 6 | 7 |
| Resolved or closed at seed time | 2 | 3 |
| Knowledge base articles | 8 | 8 |
| Rated tickets | 2 | 3 |
| Average rating | 5.0 out of 5 | 4.7 out of 5 |
| SLA compliance on resolved tickets | 100 percent | 100 percent |
| Automated tests | 29 passing | Included in the same suite |

Analytics in both the backend and the live demo are calculated from the current data, so they change as tickets are created, resolved and rated.

## Run the full backend

Requirements: Python 3.10 or newer. No external runtime dependencies, only the Python standard library.

```bash
cd smart-it-support-system
python3 -m helpdesk serve --port 8765
```

Then open `http://127.0.0.1:8765` in your browser. The server creates a local SQLite database file, seeds the demo accounts, tickets and knowledge base on first run, serves the live demo interface, and exposes the REST API.

Print analytics from the command line:

```bash
python3 -m helpdesk stats
```

## Run the tests

```bash
python3 -m unittest discover -s tests -v
```

The suite covers authentication, password hashing, Arabic and English classification, SLA deadlines, the status workflow, assignment and auto assignment, comments, notifications, ratings, search and filters, customer privacy, the bilingual knowledge base, analytics, attachment metadata, the REST API over real HTTP, and live demo integrity checks including credit, bilingual keys and the absence of external CDN links.

## REST API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Service health and developer credit |
| POST | `/api/auth/register` | Register a customer account |
| POST | `/api/auth/login` | Log in and receive a session token |
| POST | `/api/auth/logout` | End the current session |
| GET | `/api/me` | Current user from the session token |
| GET | `/api/tickets` | List tickets with status, category, priority and search filters |
| POST | `/api/tickets` | Create a ticket with smart defaults and suggested articles |
| GET | `/api/tickets/ID` | Ticket detail with comments, attachments and SLA state |
| POST | `/api/tickets/ID/status` | Move a ticket through the status workflow |
| POST | `/api/tickets/ID/assign` | Assign a ticket to an agent or admin |
| POST | `/api/tickets/ID/auto-assign` | Assign to the least busy agent |
| POST | `/api/tickets/ID/comments` | Add a comment |
| POST | `/api/tickets/ID/rate` | Rate a resolved or closed ticket from 1 to 5 |
| POST | `/api/tickets/ID/attachments` | Add attachment metadata |
| GET | `/api/kb` | Search the bilingual knowledge base |
| POST | `/api/kb` | Add a knowledge article as agent or admin |
| POST | `/api/kb/ID/helpful` | Mark an article helpful |
| GET | `/api/suggest` | Smart classification and suggested articles for a text |
| GET | `/api/notifications` | Notification inbox for the current user |
| POST | `/api/notifications/read` | Mark notifications as read |
| GET | `/api/analytics` | Operational analytics for agents and admins |
| GET | `/api/users` | User list for agents and admins |

Send the session token as a bearer token in the Authorization header.

## Architecture

```text
smart-it-support-system
  helpdesk
    core.py        Domain logic, SQLite schema, auth, classification, SLA, analytics, seed data
    server.py      REST API and static live demo server, standard library only
    Command line entry point for serve and stats
  live-demo
    index.html     Page shell with developer credit in header and footer
    style.css      Premium responsive design system, RTL aware, dark mode
    app.js         Full browser app: dashboard, tickets, smart intake, knowledge base, analytics
  tests
    Automated backend, API and live demo tests
  assets
    premium-preview.png    Dashboard preview rendered from real seeded analytics
    premium-features.png   Feature overview rendered from real seeded analytics
  tools
    Image generation script that reads the seeded database
```

Design choices worth noting:

- Efficiency: indexed ticket status, category and comment lookups, one SQLite file, no build step, no runtime packages to install.
- Honesty: demo data is labelled demo, analytics are computed live, and the smart features explain their rule based method and confidence.
- Privacy: customers can only list and open their own tickets through the API.
- Accessibility and reach: full Arabic RTL, English LTR, keyboard escape to close the ticket drawer, and layouts that adapt from wide desktop to small phones.

## Developer

**Abdalmahmoud Adil Alnoor Suliman**

**عبدالمحمود عادل النور سليمان**

Data analyst and data scientist based in Riyadh, Saudi Arabia. This project shows full stack product building: domain modelling, secure authentication, REST API design, SLA logic, bilingual interface engineering, analytics and automated testing.

## License

MIT License. Copyright (c) 2026 Abdalmahmoud Adil Alnoor Suliman. See the LICENSE file for the full text.

## Portfolio

Project page: [Smart IT Support and Helpdesk System by Abdalmahmoud Adil Alnoor Suliman](https://abdalmahmoud-adil.pages.dev/en/projects/smart-it-support-system/) · [Arabic project page](https://abdalmahmoud-adil.pages.dev/ar/projects/smart-it-support-system/) · [Portfolio](https://abdalmahmoud-adil.pages.dev/en/)
