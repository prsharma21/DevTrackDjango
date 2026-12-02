# DevTrack

A minimal Django backend API for tracking engineering issues � similar to a stripped-down GitHub Issues. Engineers report bugs, assign priorities, and track status.

Data is stored in JSON files (`reporters.json` and `issues.json`) rather than a database, so the focus stays on OOP modeling, URL routing, and REST endpoints.

## Project structure

```
DevTrackDjango/
+-- manage.py
+-- requirements.txt
+-- reporters.json
+-- issues.json
+-- README.md
+-- devtrack/
�   +-- settings.py
�   +-- urls.py
�   +-- wsgi.py
�   +-- asgi.py
+-- issues/
    +-- models.py      # BaseEntity, Reporter, Issue, CriticalIssue, LowPriorityIssue
    +-- views.py
    +-- urls.py
    +-- storage.py     # JSON file helpers
```

## How to run

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Start the server:

```powershell
python manage.py runserver
```

4. Base URL: `http://127.0.0.1:8000`

## Endpoints

### Reporters

| Method | URL | Description |
|--------|-----|-------------|
| `POST` | `/api/reporters/` | Create a new reporter |
| `GET` | `/api/reporters/` | List all reporters |
| `GET` | `/api/reporters/?id=1` | Get one reporter by ID |

**POST body example**

```json
{
  "id": 1,
  "name": "Priya Sharma",
  "email": "priya@example.com",
  "team": "backend"
}
```

### Issues

| Method | URL | Description |
|--------|-----|-------------|
| `POST` | `/api/issues/` | Create a new issue |
| `GET` | `/api/issues/` | List all issues |
| `GET` | `/api/issues/?id=1` | Get one issue by ID |
| `GET` | `/api/issues/?status=open` | Filter issues by status |

**POST body example**

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

**201 Created (critical priority)** � includes a `message` from `CriticalIssue.describe()`:

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1,
  "created_at": "...",
  "message": "[URGENT] Login button not working on mobile � needs immediate attention"
}
```

**400 Bad Request**

```json
{
  "error": "Title cannot be empty"
}
```

**404 Not Found**

```json
{
  "error": "Issue not found"
}
```

Allowed `status` values: `open`, `in_progress`, `resolved`, `closed`  
Allowed `priority` values: `low`, `medium`, `high`, `critical`

## OOP design

- `BaseEntity` (abstract) defines `validate()` and `to_dict()`
- `Reporter` and `Issue` inherit from `BaseEntity`
- `CriticalIssue` and `LowPriorityIssue` override `describe()` via inheritance
- On `POST /api/issues/`, the view picks the subclass from `priority`, calls `validate()`, then returns `to_dict()` plus `message` from `describe()`

## Design decision

**JSON files instead of the Django ORM for persistence.**  
The assignment centers on OOP classes (`validate`, `to_dict`, inheritance) and REST routing, not database modeling. Writing to `reporters.json` / `issues.json` keeps storage transparent, easy to inspect while testing in Postman, and free of migrations � while still enforcing a 1:many relationship by storing `reporter_id` on each issue.

## Postman testing

Import `DevTrack.postman_collection.json` into Postman (**Import → Upload Files**).  
The collection variable `baseUrl` defaults to `http://127.0.0.1:8000`.

Suggested flow:

1. `POST /api/reporters/` � create a reporter  
2. `POST /api/issues/` � create a critical issue (expect 201 + urgent message)  
3. `POST /api/issues/` with empty `title` � expect 400  
4. `GET /api/issues/?id=999` � expect 404  
5. `GET /api/issues/?status=open` � filtered list  

### Screenshots

**Success**

![postman-success](docs/postman-success.png)

**Failure**

![postman-failure](docs/postman-failure.png)
