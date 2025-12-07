from urllib.request import Request, urlopen

EVENTSTREAMS_URL = "https://stream.wikimedia.org/v2/stream/recentchange"

def iter_eventstreams():
    """
    Connect to Wikimedia EventStreams and yield parsed events.
    """
    req = Request(EVENTSTREAMS_URL)
    # Add User-Agent header to avoid 403 Forbidden
    req.add_header('User-Agent', 'WikiStreamBackend/1.0 (Educational Project)')
    
    with urlopen(req) as resp:
        buffer = ""
        for line in resp:
            line = line.decode("utf-8")
            buffer += line
            if line == "\n":
                # Parse the event
                event = parse_sse_event(buffer)
                if event.get("data"):
                    import json
                    try:
                        data = json.loads(event["data"])
                        yield data
                    except json.JSONDecodeError:
                        pass
                buffer = ""

def parse_sse_event(text):
    """Parse SSE format into a dict."""
    event = {}
    for line in text.strip().split("\n"):
        if line.startswith("data:"):
            event["data"] = line[5:].strip()
        elif line.startswith("event:"):
            event["event"] = line[6:].strip()
    return event

def passes_filters(event, wiki=None, type_=None, namespace=None, bot=None, min_delta=None):
    """Check if event matches the given filters."""
    if wiki and event.get("wiki") != wiki:
        return False
    if type_ and event.get("type") != type_:
        return False
    if namespace is not None and event.get("namespace") != namespace:
        return False
    if bot is not None and event.get("bot") != bot:
        return False
    if min_delta:
        try:
            delta = event.get("length", {}).get("new", 0) - event.get("length", {}).get("old", 0)
            if abs(delta) < int(min_delta):
                return False
        except (ValueError, TypeError):
            pass
    return True