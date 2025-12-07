import json
import asyncio
from django.http import StreamingHttpResponse
from asgiref.sync import sync_to_async
from .sse_client import iter_eventstreams, passes_filters

def sse_recent_change(request):
    wiki = request.GET.get("wiki")           # e.g., enwiki
    type_ = request.GET.get("type")          # edit/new/log
    namespace = request.GET.get("namespace")
    bot_param = request.GET.get("bot")
    min_delta = request.GET.get("min_delta")

    namespace = int(namespace) if namespace else None
    bot = None
    if bot_param is not None:
        bot = bot_param.lower() in ("true", "1")

    async def event_stream():
        yield b": connected\n\n"
        
        # Run the blocking iter_eventstreams in a thread pool
        loop = asyncio.get_event_loop()
        
        try:
            for e in iter_eventstreams():
                # Check if we should send this event
                if passes_filters(e, wiki=wiki, type_=type_, namespace=namespace, bot=bot, min_delta=min_delta):
                    payload = json.dumps({
                        "wiki": e.get("wiki"),
                        "type": e.get("type"),
                        "title": e.get("title"),
                        "user": e.get("user"),
                        "bot": e.get("bot", False),
                        "timestamp": e.get("timestamp"),
                        "comment": e.get("comment"),
                    })
                    yield f"event: message\n".encode('utf-8')
                    yield f"data: {payload}\n\n".encode('utf-8')
                    
                # Allow other tasks to run
                await asyncio.sleep(0)
        except Exception as e:
            print(f"Error in event stream: {e}")

    resp = StreamingHttpResponse(event_stream(), content_type="text/event-stream")
    resp["Cache-Control"] = "no-cache"
    resp["Connection"] = "keep-alive"
    resp["X-Accel-Buffering"] = "no"
    return resp