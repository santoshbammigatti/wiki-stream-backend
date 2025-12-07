# Wiki Stream Backend

A real-time Wikipedia Recent Changes streaming API built with Django and Server-Sent Events (SSE). This project connects to the Wikimedia EventStreams API and provides filtered, real-time updates of Wikipedia edits, new pages, and log events.

## 🚀 What This Project Does

This Django-based backend service:

1. **Connects to Wikimedia EventStreams** - Subscribes to the live stream of all Wikipedia changes happening in real-time across all Wikimedia projects
2. **Filters Events** - Allows clients to filter the stream by:
   - Wiki project (e.g., `enwiki`, `frwiki`)
   - Event type (e.g., `edit`, `new`, `log`)
   - Namespace (e.g., `0` for articles, `1` for talk pages)
   - Bot edits (include or exclude bot-made changes)
   - Minimum change size (filter by content delta)
3. **Streams to Clients** - Uses Server-Sent Events (SSE) to push filtered updates to web clients in real-time
4. **Handles Async Operations** - Uses Django with Daphne (ASGI server) to handle long-lived streaming connections efficiently

## 📋 Project Structure

```
wiki-stream-backend/
├── config/                 # Django project configuration
│   ├── __init__.py
│   ├── asgi.py            # ASGI configuration for Daphne
│   ├── settings.py        # Django settings
│   ├── urls.py            # URL routing
│   └── wsgi.py            # WSGI configuration (unused with Daphne)
├── wikiapp/               # Main application
│   ├── __init__.py
│   ├── admin.py           # Django admin config
│   ├── apps.py            # App configuration
│   ├── models.py          # Database models (if any)
│   ├── sse_client.py      # SSE client to connect to Wikimedia
│   ├── views.py           # API endpoint handlers
│   └── migrations/        # Database migrations
├── manage.py              # Django management script
└── README.md              # This file
```

## 🔧 Technical Components

### 1. SSE Client (`wikiapp/sse_client.py`)

**Purpose:** Connects to Wikimedia EventStreams and parses incoming events.

**Key Functions:**
- `iter_eventstreams()` - Opens a persistent HTTP connection to Wikimedia's SSE endpoint and yields parsed JSON events
- `parse_sse_event()` - Parses raw SSE format (event/data fields) into Python dictionaries
- `passes_filters()` - Implements filtering logic based on query parameters

**Important:** Includes a User-Agent header to comply with Wikimedia's API policies and avoid 403 errors.

### 2. Views (`wikiapp/views.py`)

**Purpose:** Handles incoming HTTP requests and streams filtered events to clients.

**Key Function:**
- `sse_recent_change(request)` - Main API endpoint that:
  1. Extracts filter parameters from query string
  2. Creates a generator function that yields SSE-formatted data
  3. Returns a `StreamingHttpResponse` with proper headers for SSE

**Query Parameters:**
- `?wiki=enwiki` - Filter by wiki (e.g., English Wikipedia)
- `?type=edit` - Filter by type (`edit`, `new`, `log`)
- `?namespace=0` - Filter by namespace number
- `?bot=false` - Include/exclude bot edits
- `?min_delta=100` - Minimum character change threshold

### 3. URL Configuration (`config/urls.py`)

**Purpose:** Routes HTTP requests to the appropriate view.

**Endpoint:**
- `GET /api/stream` → `sse_recent_change` view

### 4. ASGI Configuration (`config/asgi.py`)

**Purpose:** Configures Django to run with Daphne (async server) for handling long-lived connections.

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### 1. Create Virtual Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate it (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Or Git Bash
.venv/Scripts/activate
```

### 2. Install Dependencies

```bash
pip install django daphne
```

### 3. Run Database Migrations (if needed)

```bash
python manage.py migrate
```

### 4. Start the Server

```bash
daphne -p 8000 config.asgi:application
```

The server will start at `http://127.0.0.1:8000`

## 🌐 API Usage

### Base Endpoint
```
http://127.0.0.1:8000/api/stream
```

### Example Requests

**1. Get all English Wikipedia edits:**
```
http://127.0.0.1:8000/api/stream?wiki=enwiki&type=edit
```

**2. Get new articles only (non-bot):**
```
http://127.0.0.1:8000/api/stream?wiki=enwiki&type=new&bot=false
```

**3. Get large edits (>500 characters):**
```
http://127.0.0.1:8000/api/stream?wiki=enwiki&min_delta=500
```

**4. Get edits in main namespace (articles only):**
```
http://127.0.0.1:8000/api/stream?wiki=enwiki&namespace=0
```

### Response Format

The server sends Server-Sent Events (SSE) in this format:

```
event: message
data: {"wiki": "enwiki", "type": "edit", "title": "Python (programming language)", "user": "Example", "bot": false, "timestamp": 1638360000, "comment": "Fixed typo"}

event: message
data: {"wiki": "enwiki", "type": "new", "title": "New Article", "user": "Creator", "bot": false, "timestamp": 1638360010, "comment": "Created page"}
```

### Client-Side Example (JavaScript)

```javascript
const eventSource = new EventSource('http://127.0.0.1:8000/api/stream?wiki=enwiki&type=edit');

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('New edit:', data.title, 'by', data.user);
};

eventSource.onerror = (error) => {
  console.error('Connection error:', error);
};
```

## 📊 Event Data Structure

Each event contains:

| Field | Type | Description |
|-------|------|-------------|
| `wiki` | string | Wiki project ID (e.g., "enwiki", "frwiki") |
| `type` | string | Event type ("edit", "new", "log") |
| `title` | string | Page title |
| `user` | string | Username who made the change |
| `bot` | boolean | Whether the edit was made by a bot |
| `timestamp` | integer | Unix timestamp of the event |
| `comment` | string | Edit comment/summary |

## 🔍 How It Works

1. **Client connects** to `/api/stream` with optional filters
2. **Django view** extracts filter parameters and creates a generator
3. **Generator function** calls `iter_eventstreams()` which opens a connection to Wikimedia
4. **For each event** from Wikimedia:
   - Check if it passes the filters
   - If yes, format it as SSE and yield to client
   - If no, skip it
5. **StreamingHttpResponse** sends yielded data to client in real-time
6. **Connection stays open** until client disconnects

## 🎯 Use Cases

- **Real-time Wikipedia monitoring dashboards**
- **Vandalism detection systems**
- **Edit pattern analysis tools**
- **Live Wikipedia activity visualization**
- **Educational projects about open collaboration**
- **Research on Wikipedia editing behavior**

## ⚙️ Configuration

### Django Settings (`config/settings.py`)

Key configurations:
- `ALLOWED_HOSTS = ['localhost', '127.0.0.1']` - Allowed host addresses
- `INSTALLED_APPS` includes `'wikiapp'` - Registers the app
- Default Django middleware for security and sessions

### ASGI vs WSGI

This project uses **ASGI (Asynchronous Server Gateway Interface)** via Daphne instead of traditional WSGI because:
- SSE requires long-lived HTTP connections
- ASGI handles async operations efficiently
- Better performance for streaming responses

## 🚨 Common Issues & Solutions

### Issue: `HTTP Error 403: Forbidden`
**Solution:** Make sure `sse_client.py` includes the User-Agent header:
```python
req.add_header('User-Agent', 'WikiStreamBackend/1.0 (Educational Project)')
```

### Issue: `django-admin: command not found`
**Solution:** 
1. Make sure virtual environment is activated
2. Use `python -m django` instead of `django-admin`

### Issue: Events not streaming
**Solution:** 
1. Check that Daphne is running (not `runserver`)
2. Verify client is using EventSource API correctly
3. Check browser console for CORS errors

## 📝 Development Notes

- **Do not use `python manage.py runserver`** - It doesn't support ASGI. Always use Daphne.
- The Wikimedia EventStreams API is rate-limited. Be respectful with your usage.
- For production deployment, consider using Redis for caching and multiple worker processes.

## 📚 Resources

- [Wikimedia EventStreams Documentation](https://wikitech.wikimedia.org/wiki/Event_Platform/EventStreams)
- [Django Documentation](https://docs.djangoproject.com/)
- [Server-Sent Events Specification](https://html.spec.whatwg.org/multipage/server-sent-events.html)
- [Daphne ASGI Server](https://github.com/django/daphne)

## 📄 License

This project is for educational purposes. Please comply with [Wikimedia's API usage policies](https://foundation.wikimedia.org/wiki/Policy:User-Agent_policy).

---

**Built with Django 🎸 | Powered by Wikimedia EventStreams 🌐**
