# SmartQ – Smart Campus Queue Management System

**Chosen vertical: Campus**  
SmartQ is a login-free digital queue management application for college-office services. Students generate tokens and follow queue progress from their browser. Office staff manage the shared queue from a public demonstration dashboard.

> **Hackathon demo warning:** The Admin Dashboard is intentionally public because evaluators must be able to use it without an account. Do not expose this configuration for real college operations without authentication, authorization, audit controls and privacy review.

## 1. Problem statement

Students spend time standing in physical queues for bonafide certificates, leaving certificates, admission enquiries and fee-related services. They cannot easily see their queue position, while office staff lack a shared view of waiting demand.

## 2. Proposed solution

SmartQ replaces the physical waiting line with daily digital tokens, anonymous browser-session ownership, live queue updates, priority-aware service order, rule-based wait estimates and office analytics.

## 3. Features

### Student dashboard
- Opens directly; no student registration, login or signup.
- Generate a daily token for Bonafide Certificate, Leaving Certificate, Admission Enquiry, Fee Related or Other.
- Optional request description.
- Synthetic student identity attached to the browser session.
- Current serving token, waiting count, own token status, people ahead and estimated wait.
- Automatic refresh every 3 seconds without a full page reload.
- Cancel only a waiting token owned by the same browser session.
- Live current-day token history and statuses.

### Public office dashboard
- Total, waiting, currently serving, completed and cancelled counts.
- Currently serving token and Call Next action.
- Call Next completes the previous serving token only when another token is available.
- HIGH priority tokens are called before NORMAL priority tokens; FIFO is maintained within each priority.
- Search by token number or synthetic student name; filter by service and status.
- Manually update token status and priority.
- Chart.js service distribution, most requested service, pending tokens and completion rate.
- CSV export for today's queue.
- Automatic refresh every 3 seconds.

### Smart queue logic
- Description keywords such as `urgent`, `emergency`, `accessibility`, `disability`, `wheelchair`, `medical` and `injured` mark a token HIGH priority.
- Office staff can manually change priority.
- Wait estimate = people ahead × 5 minutes. The currently serving token counts as one person ahead of a waiting student. This is a transparent rule-based estimate, **not an ML prediction**.
- Daily token numbers use a locked counter row and a database uniqueness constraint on `(token_date, token_number)`.

### Demo data and logs
- `seed_demo_data` creates 13 synthetic sample tokens and skips demo records already created for the current date.
- `reset_demo_data` removes only records marked as demo, removes unused synthetic demo identities, and recalculates today's counter from remaining tokens.
- Token generation, session creation, priority detection, cancellation, Call Next, status/priority updates, CSV export and errors are logged to the terminal.

## 4. Technology stack

- Python 3.10+
- Django 5.2
- MySQL (default configuration) with PyMySQL
- SQLite as an optional local development alternative
- HTML, CSS, Bootstrap 5
- Vanilla JavaScript Fetch API with 3-second polling
- Chart.js

## 5. Project structure

```text
SmartQ/
├── manage.py
├── requirements.txt
├── .env.example
├── README.md
├── smartq/                 # Django project configuration
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── queueapp/               # Existing application (kept; no duplicate queue_app)
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   ├── migrations/
│   └── management/commands/
├── templates/queueapp/
└── static/queueapp/
```

## 6. Architecture

```text
Student browser                     Office browser
      |                                  |
      |-- token create/cancel            |-- call next/status/priority
      |-- queue status API               |-- queue API / CSV export
      |                                  |
      +------------ Django --------------+
                    |
          Session-based ownership
          Priority and wait calculation
          Transactional daily counter
          Analytics and CSV generation
                    |
                MySQL / SQLite
```

## 7. Database structure

### `QueueToken`
Stores token number, campus token date, synthetic student reference, service, description, status, priority, creation/call/completion timestamps and demo-record flag.

### `DailyTokenCounter`
Stores one counter row per campus date. The row is locked inside a transaction while assigning the next number. A unique database constraint on `(token_date, token_number)` protects the daily sequence.

### Django user and session tables
A synthetic user is created for each browser session. The student's token IDs are stored in that browser's Django session; cancellation queries only those IDs. There is no student authentication workflow.

## 8. Installation (Windows)

### Requirements
- Python 3.10 or later
- MySQL 8.x for the configured primary database, or SQLite for a quick local test

### Create and activate a virtual environment

```bat
python -m venv .venv
.venv\Scripts\activate
```

### Install dependencies

```bat
pip install -r requirements.txt
```

### Configure environment

Copy `.env.example` to `.env` and edit the values. Do not commit `.env`.

For MySQL, create the database once (do not drop an existing database):

```sql
CREATE DATABASE smartq_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Set your MySQL values in `.env`:

```env
DB_ENGINE=mysql
DB_NAME=smartq_db
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

For a quick local test without MySQL, set `DB_ENGINE=sqlite`. SQLite is not the recommended backend for concurrent production token allocation; use MySQL for the hackathon's primary configuration.

### Run checks and migrations

```bat
python manage.py check
python manage.py migrate
```

The project includes additive migrations `0001`, `0002` and `0003`. Migration `0003` fills the local campus date for existing tokens and adds daily token-number uniqueness. It does not reset the database or intentionally delete existing records.

### Add sample data (optional)

```bat
python manage.py seed_demo_data
```

To remove demo records only:

```bat
python manage.py reset_demo_data
```

### Start the server

```bat
python manage.py runserver
```

## 9. Dashboard URLs

- Student Dashboard: http://127.0.0.1:8000/ (also `/dashboard/`)
- Public Admin Dashboard: http://127.0.0.1:8000/admin-dashboard/
- Daily CSV export: http://127.0.0.1:8000/admin-dashboard/export.csv
- Optional Django admin: http://127.0.0.1:8000/django-admin/ (requires a Django superuser; not needed by evaluators)

No account creation or login is required for the Student or public Admin Dashboard.

## 10. Evaluator walkthrough

1. Install dependencies, configure MySQL (or SQLite for a quick local smoke test), run migrations and seed demo data.
2. Open the Student Dashboard at `/`.
3. Generate a Bonafide or Fee Related token.
4. Enter `urgent document` in the optional description and generate another token. Confirm HIGH priority is assigned.
5. Open `/admin-dashboard/` in another tab. Confirm student tokens and demo records appear.
6. Search for a token number or guest/student name; try service and status filters.
7. Click **Call next token**. The previous serving token should become Completed and the next eligible token should become Serving.
8. Return to the student tab and watch the queue status and history refresh automatically.
9. Cancel a waiting token from the student dashboard. Confirm the admin dashboard shows Cancelled.
10. Change another token's status and priority from the office dashboard.
11. Inspect service analytics and download the daily CSV.
12. To verify ownership, generate a token in one browser profile and attempt its cancel URL from a separate browser profile. The second profile should receive a not-found response.

## 11. Testing

Run the automated workflow tests with:

```bat
python manage.py test queueapp
```

Run Django configuration checks with:

```bat
python manage.py check
python manage.py makemigrations --check
```

The tests cover anonymous token creation, priority detection, daily numbering, browser-session ownership, cancellation, student history API, priority-aware Call Next, empty-queue behavior, public admin endpoints, CSV export and manual status/priority updates.

## 12. Deployment preparation

- Set a strong `SECRET_KEY` using environment variables.
- Set `DEBUG=False` and configure `ALLOWED_HOSTS` for the deployed domain.
- Set `CSRF_TRUSTED_ORIGINS` to the HTTPS site origin when required.
- Use MySQL and production credentials; never commit `.env`.
- Run `python manage.py migrate` as a deployment release step.
- Run `python manage.py collectstatic --noinput` and configure the host to serve static files.
- Start with `gunicorn smartq.wsgi:application` on a platform that supports Gunicorn.
- Use HTTPS and keep database backups and secrets out of the repository.

**Security limitation:** The Admin Dashboard and CSV export are public by design for the hackathon. Anyone who can reach the deployed site can change queue records and download queue data. Add authentication, role-based authorization, rate limiting and a privacy review before real-world institutional use.

## 13. Assumptions and limitations

- Token numbers reset by campus local date (`Asia/Kolkata`).
- Priority detection is keyword-based and English-only; it is not AI/ML.
- Wait time assumes five minutes per person ahead; actual service times vary.
- Queue updates use polling rather than WebSockets.
- Student token access depends on the browser session. Clearing browser cookies/session data may remove access to that browser's token history.
- Admin access is intentionally public for hackathon evaluation only.
