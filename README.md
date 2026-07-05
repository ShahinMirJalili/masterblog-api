# Masterblog API

REST API version of the Masterblog project — Flask backend with a JavaScript frontend.
Built as part of the Masterschool "AI for Developers" track (Back-end Week 3).

## Architecture

| App | Port | Purpose |
|-----|------|---------|
| `backend/backend_app.py` | 5002 | REST API (`/api/posts`) |
| `frontend/frontend_app.py` | 5001 | Web UI that consumes the API |

## API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/posts` | List all posts. Optional `?sort=title\|content&direction=asc\|desc` |
| POST | `/api/posts` | Add a post (`title`, `content` required — 400 lists missing fields) |
| PUT | `/api/posts/<id>` | Update a post (fields optional, 404 if unknown) |
| DELETE | `/api/posts/<id>` | Delete a post (404 if unknown) |
| GET | `/api/posts/search?title=&content=` | Case-insensitive substring search |

Errors are returned as JSON (`400`, `404`, `405`).

## Run

```bash
pip install -r requirements.txt
python backend/backend_app.py
python frontend/frontend_app.py
```

Open http://localhost:5001 and set the API base URL to `http://localhost:5002/api`.

## Tests

```bash
cd backend && pytest
```
