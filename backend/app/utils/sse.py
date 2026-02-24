import json


def sse_event(event: str, data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=True)
    return f"event: {event}\\ndata: {payload}\\n\\n"
