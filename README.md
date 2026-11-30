# AssistHub

**One workspace, complete customer support.**

AssistHub is a real-time help-desk platform. Customers raise tickets and chat live with an agent, agents work only the tickets assigned to them, and managers see and steer the whole desk from one dashboard. Every ticket has an owner until it is resolved, and every message, status change and attachment is kept on record.

Live demo: *add your link here* · Source: *add your repository link here*

---

## Who uses it

| Role | What they do |
|---|---|
| **Customer** | Opens tickets with a category and attachments, follows only their own tickets, chats with the assigned agent, rates a resolved ticket, edits their profile. |
| **Agent** | Sees only tickets assigned to them, starts work, sets status (in progress, stuck, resolved), chats with the customer, sets a ticket's category, uses the Copilot, sees their own ratings and dashboard. |
| **Manager** | Sees every ticket, assigns, re-assigns and unassigns, sets priority, approves new categories, invites agents, reads conversations, sees all ratings and the full dashboard. |

These boundaries are enforced on the server. A customer asking for another customer's ticket, or an agent asking for a ticket that isn't theirs, gets a clear refusal and never sees the data.

## Features

**Tickets**
- Raise a ticket with a description, a category and up to five attachments (images, PDF, text, logs, CSV, JSON). Files are checked for type, size and real content before the ticket is created.
- Statuses: Raised, Assigned, In progress, Stuck, Re-assigned, Resolved. A resolved ticket is locked.
- Each person sees their own numbering: customers see #1, #2 for their tickets, agents see their own sequence, managers see the ticket id.
- A full timeline for every ticket, newest first, shown in Indian Standard Time.

**Live updates**
- New tickets, assignments, status changes, chat messages and notifications arrive over WebSockets with no page refresh.
- A notification bell with an unread count. Notifications are saved, so they are there when someone signs in later.

**Categories**
- Customers pick from a dropdown of approved categories, or choose **Other** and describe their own.
- New categories from customers and agents wait in a manager's **Suggested** list. **Add** turns one into a real category in the dropdown, **Dismiss** removes it.

**Agent Copilot**
- A chat assistant for agents, built on tool calling. It can look up a customer's history by name or email, summarise a ticket and its conversation, change the status of the agent's own tickets, and draft replies for the agent to review.
- It uses the same code paths as the buttons, so it can only do what that agent is already allowed to do. It cannot re-assign tickets, change priority or touch other agents' tickets.
- A topic guardrail refuses anything that is not support work before the main model runs.

**Dashboard**
- KPI cards (open, resolved, new this week with change vs last week, average resolution time, customer rating), a 14-day raised vs resolved chart, a status breakdown, top categories, agent workload and a "needs attention" list. Managers see the whole desk, agents see their own tickets.

**Accounts**
- Customers sign up with a profile (phone, city). Managers invite agents: a temporary password is generated and emailed, and the agent must set their own before doing anything else.

## How it works

```
Browser (HTML, CSS, JavaScript)
   |  REST + JSON            |  WebSocket
   v                         v
Router -> Controller -> Service -> Repository -> PostgreSQL
(URL, role)  (errors to HTTP)  (business rules)  (queries)
                          |
                          +--> AWS S3 (attachments)   AWS SES (agent invite)   Groq (Copilot)
```

- **Router:** URLs, role checks, request and response shapes.
- **Controller:** turns business errors into the right HTTP status from one lookup table, and sends live updates after an action succeeds.
- **Service:** the rules, such as who may do what, which status changes are legal, and the history and notifications each action creates.
- **Repository:** database queries only. Ticket changes lock the row so two simultaneous actions cannot collide.

## Tech stack

| Area | Tools |
|---|---|
| Backend | Python, FastAPI, Pydantic v2, Uvicorn |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Authentication | JWT (PyJWT), Argon2 password hashing (pwdlib) |
| Real-time | WebSockets |
| Cloud | AWS S3 (private bucket, presigned links), AWS SES |
| AI | Groq API with `openai/gpt-oss-20b` and tool calling |
| Frontend | HTML, CSS, JavaScript (no framework, no build step) |

## Project structure

```
.
├── src/
│   ├── main.py              app setup, CORS, routers, startup seeding
│   ├── authentication/      password hashing, tokens, role guard
│   ├── routers/             HTTP endpoints, plus the /ws socket in chat.py
│   ├── controllers/         error mapping and live pushes
│   ├── service/             business logic, notifications, mail, S3, Copilot loop
│   ├── repository/          database access
│   ├── schemas/             request and response models
│   ├── models/              database tables
│   ├── exceptions/          business errors
│   ├── seeding/             first manager and default categories
│   ├── utils/               config, logging, validators, AWS client
│   └── db/                  engine and session
├── alembic/                 migrations
├── frontend/
│   ├── index.html           sign in
│   ├── signup.html          customer sign up
│   ├── app.html             the workspace for every role
│   ├── 404.html             page not found
│   ├── serve.py             local server that shows the 404 page
│   ├── css/style.css
│   └── js/api.js, js/app.js
└── logs/                    app.log, a new file each day, 14 days kept
```

## Getting started

**You need:** Python 3.11+, PostgreSQL. Optional: an AWS account (S3 for attachments, SES for the agent invite) and a Groq API key (for the Copilot).

**1. Install**

```bash
python -m venv .venv && source .venv/bin/activate
pip install fastapi "uvicorn[standard]" sqlalchemy alembic alembic-postgresql-enum psycopg2-binary \
            pydantic-settings pyjwt "pwdlib[argon2]" python-multipart email-validator boto3 groq
```

Use the database driver that matches your `DB_DRIVER` setting.

**2. Configure.** Create a `.env` file in the project root:

```env
DB_DIALECT=postgresql
DB_DRIVER=psycopg2
DB_USER=postgres
DB_PASSWORD=change-me
DB_HOST=localhost
DB_PORT=5432
DB_NAME=assisthub

SECRET_KEY=a-long-random-string
ACCESS_TOKEN_EXPIRE_MINUTES=60

MANAGER_NAME=Asha Manager
MANAGER_MAIL=manager@example.com
MANAGER_PASSWORD=ChangeMe123

GROQ_API_KEY=gsk_...

AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_DEFAULT_REGION=ap-south-1
S3_BUCKET=
SOURCE_EMAIL=

FRONTEND_URL=http://localhost:5500
```

| Setting | Purpose |
|---|---|
| `DB_*` | database connection |
| `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES` | signs and expires sign-in tokens |
| `MANAGER_*` | the first manager account, created at startup if none exists |
| `GROQ_API_KEY` | the Copilot |
| `AWS_*`, `S3_BUCKET` | attachment uploads and download links (keep the bucket private) |
| `SOURCE_EMAIL` | sender of the agent invite. If empty, the invite is written to `logs/app.log` instead of being sent, which is handy while developing |
| `FRONTEND_URL` | the site address allowed to call the API, and the sign-in link in the invite |

**3. Create the tables**

```bash
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

**4. Run**

```bash
uvicorn src.main:app --reload        # backend on http://localhost:8000 (use one worker)
cd frontend && python serve.py       # frontend on http://localhost:5500
```

Open **http://localhost:5500**. API docs are at **http://localhost:8000/docs**. Run the backend with a single worker, because live connections are tracked in memory.

**5. Take the tour**

1. Sign in as the manager from your `.env`.
2. Open **Agents** and invite an agent. With `SOURCE_EMAIL` empty, find the temporary password in `logs/app.log` by searching for `EMAIL NOT SENT`.
3. In a private window, sign up as a customer and open a ticket with an attachment.
4. As the manager, open the ticket and assign it. It appears in the agent's queue immediately.
5. Sign in as the agent (choose a new password), click **Start working**, and chat from both windows.
6. Resolve the ticket, rate it as the customer, and watch the dashboard and ratings update.

## Real-time

Connect to `/ws` and send the token as the **first message**, not in the URL, so it never appears in access logs: `{"token": "<jwt>"}`. The server answers `{"type": "ready"}`, and the client sends `ping` about every 25 seconds. Events pushed: `ticket_created`, `ticket_assigned`, `ticket_reassigned`, `ticket_updated`, `ticket_removed`, `message`, `notification` and `rating_added`, each sent only to the people allowed to see it. The only email AssistHub sends is the agent invite. Everything else is an in-app notification.

## API overview

Full interactive reference at `/docs`. Everything except `/login` and `/signup` needs `Authorization: Bearer <token>`.

| Area | Endpoints |
|---|---|
| Accounts | `POST /login`, `POST /signup`, `GET /me`, `PUT /me/profile`, `POST /change_password`, `POST /create_agent`, `GET /get_all_agents`, `GET /get_user_by_id/{id}` |
| Tickets | `POST /raise_ticket`, `GET /get_all_tickets`, `GET /tickets/{id}`, `POST /change_status/{id}`, `POST /tickets/{id}/category`, `GET /attachments/{doc_id}` |
| Assignment | `POST /assign_agent`, `POST /re_assign_agent`, `POST /unassign_agent`, `POST /escalate/{id}` (priority) |
| Queues | `GET /get_agent_queue`, `GET /get_manager_queue`, `POST /pick_a_ticket_from_queue/{id}` |
| Chat | `GET` and `POST /tickets/{id}/messages`, `WS /ws` |
| History | `GET /get_ticket_history/{id}`, `GET /get_customer_history/{customer_id}` |
| Ratings | `POST /add_rating/{id}`, `GET /get_all_rating`, `GET /my_ratings` |
| Categories | `GET /categories`, `GET /categories/suggestions`, `POST /categories`, `POST /categories/{id}/approve`, `DELETE /categories/{id}` |
| Notifications | `GET /notifications`, `POST /notifications/read` |
| Analytics | `GET /analytics/summary` |
| Copilot | `POST /call_copilot` |

Errors come back as `{"detail": "<one clear sentence>"}` with the right status: 403 for someone else's data, 404 for missing, 409 for state conflicts such as messaging on a resolved ticket, and 422 with field-level messages for bad input.

## Security

- Argon2 password hashing, expiring tokens, and the same sign-in timing for unknown emails.
- Invited agents get a generated temporary password and cannot call anything else until they change it.
- Attachments sit in a private S3 bucket and open through links that expire after five minutes, under the same access rule as the ticket.
- Ticket changes lock the database row, so simultaneous actions cannot corrupt a ticket.
- Clients only see short, generic messages for internal errors. Logs never contain passwords, tokens or message text.

## Deploying

- Set `API` at the top of `frontend/js/api.js` to your deployed backend address (use `https`).
- Set `FRONTEND_URL` in the backend environment to your deployed site address, with no trailing slash, then restart the backend.
- Deploy the backend first, then the frontend, then set `FRONTEND_URL`.
- Keep `404.html` in the top folder you deploy. Most static hosts serve it automatically for unknown pages.
- Your backend host must allow WebSocket connections.