"""Local request budgets; counts are not Sarvam credit estimates."""

import os, io, wave, time
from threading import Lock
from fastapi import HTTPException

LOCK = Lock()
TOTAL = 0
BLOCKED_UNTIL = 0.0


def cap():
    try:
        return max(0, min(10000, int(os.getenv("ATS_MAX_PROVIDER_CALLS", "150"))))
    except ValueError:
        return 0


def debit(session):
    global TOTAL
    with LOCK:
        if time.monotonic() < BLOCKED_UNTIL:
            raise HTTPException(
                503, "Voice/AI service temporarily paused. Use typed guidance."
            )
        if session["calls"] >= 40:
            raise HTTPException(
                429, "Session AI request limit reached. Use typed guidance."
            )
        if TOTAL >= cap():
            raise HTTPException(
                429, "Demo AI request budget reached. Use typed guidance."
            )
        TOTAL += 1
        session["calls"] += 1


def pause():
    global BLOCKED_UNTIL
    with LOCK:
        BLOCKED_UNTIL = time.monotonic() + 300


def valid_wav(data):
    try:
        with wave.open(io.BytesIO(data), "rb") as w:
            return (
                w.getnchannels() == 1
                and w.getsampwidth() == 2
                and w.getframerate() == 16000
                and 0 < w.getnframes() <= 480000
                and len(w.readframes(w.getnframes())) == w.getnframes() * 2
            )
    except (wave.Error, EOFError, ValueError):
        return False


async def bounded_body(request, maximum):
    parts = bytearray()
    async for chunk in request.stream():
        if len(parts) + len(chunk) > maximum:
            raise HTTPException(413, "Upload too large.")
        parts.extend(chunk)
    return bytes(parts)
