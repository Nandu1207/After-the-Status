from pathlib import Path
import time, secrets, asyncio, subprocess, tempfile, os
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from backend import providers
from backend.engine import redact, style_guess, LOCALES
from backend.resolution import resolve
from backend.workflow_guard import constraints
from backend import safeguards
from backend.civic_knowledge import payment_case
from backend.bank_progress import is_bank_case
import re
import httpx

app = FastAPI(title="After the Status", version="6.0")
SESSIONS = {}
LIMIT = 100
TTL = 1800


class Turn(BaseModel):
    session: str
    text: str = Field(default="", max_length=3500)
    kind: str = "speech"
    finish: bool = False


class Speech(BaseModel):
    session: str
    text: str = Field(max_length=1800)
    language_code: str = "en-IN"


def session(sid):
    s = SESSIONS.get(sid)
    if not s or time.monotonic() - s["at"] > TTL:
        raise HTTPException(404, "Session expired. Start again.")
    s["at"] = time.monotonic()
    return s


def debit(s):
    safeguards.debit(s)


def api_error(exc):
    if isinstance(exc, HTTPException):
        return exc
    status = (
        exc.response.status_code
        if isinstance(exc, httpx.HTTPStatusError)
        else getattr(exc, "status_code", None)
    )
    if status in (401, 403):
        safeguards.pause()
        return HTTPException(
            503, "Sarvam access failed. Check your local API key and credits."
        )
    if status in (402, 429):
        safeguards.pause()
        return HTTPException(
            429, "Provider limit or credits reached. Do not enable paid billing."
        )
    return HTTPException(
        503, "AI service unavailable. Please retry; no guidance was invented."
    )


@app.get("/api/health")
def health():
    return {"ok": True, "key_configured": bool(os.getenv("SARVAM_API_KEY"))}


@app.post("/api/session")
def create():
    now = time.monotonic()
    for k in list(SESSIONS):
        if now - SESSIONS[k]["at"] > TTL:
            SESSIONS.pop(k, None)
    if len(SESSIONS) >= LIMIT:
        raise HTTPException(503, "Too many active sessions")
    sid = secrets.token_urlsafe(24)
    SESSIONS[sid] = {
        "at": now,
        "history": [],
        "case": {},
        "style": "en",
        "calls": 0,
        "lock": asyncio.Lock(),
        "audio_cache": {},
        "allowed_speech": set(),
    }
    return {"session": sid}


@app.delete("/api/session/{sid}")
def delete(sid: str):
    SESSIONS.pop(sid, None)
    return {"ok": True}


@app.post("/api/transcribe/{sid}")
async def transcribe(sid: str, request: Request):
    s = session(sid)
    audio = await safeguards.bounded_body(request, 960100)
    if not safeguards.valid_wav(audio):
        raise HTTPException(400, "Record a short WAV clip (up to 30 seconds).")
    debit(s)
    try:
        result = await providers.transcribe(audio)
    except Exception as exc:
        raise api_error(exc)
    text = redact(result.get("transcript") or "").strip()
    if not text:
        raise HTTPException(422, "No clear speech detected. Please repeat.")
    style = style_guess(text, s["style"])
    return {"text": text, "language_code": result.get("language_code"), "style": style}


@app.post("/api/turn")
async def turn(body: Turn):
    s = session(body.session)
    if body.kind not in ("speech", "text", "notice"):
        raise HTTPException(400, "Invalid input type")
    text = redact(body.text).strip()
    if not text and not body.finish:
        raise HTTPException(400, "Please provide information first.")
    async with s["lock"]:
        history = s["history"] + ([{"kind": body.kind, "text": text}] if text else [])
        if not history:
            raise HTTPException(400, "No case information yet.")
        if len(history) > 20:
            raise HTTPException(400, "Please start a new case.")
        degraded = False
        try:
            if not os.getenv("SARVAM_API_KEY"):
                raise RuntimeError("Offline mode")
            debit(s)
            data = await providers.extract(
                history,
                s["style"],
                {**s["case"], "constraints": constraints(history, s["case"])},
                body.finish,
            )
        except Exception as exc:
            if (
                not is_bank_case(history)
                and not payment_case(history)
                and not re.search(
                    r"income certificate|residence certificate|ఆదాయ|आय प्रमाण",
                    " ".join(x["text"] for x in history),
                    re.I,
                )
            ):
                raise api_error(exc)
            if os.getenv("SARVAM_API_KEY"):
                api_error(exc)
            # Explicitly limited local fallback, never pretend the language model ran.
            degraded = True
            data = {"style": style_guess(text, s["style"])}
            joined = " ".join(x["text"] for x in history)
            for k, pattern in [
                (
                    "service",
                    r"income certificate|residence certificate|scholarship|ఆదాయ ధృవపత్రం|आय प्रमाणपत्र",
                ),
                (
                    "status",
                    r"address deficient|returned for clarification|deficient|bank(?: account)? verification failed",
                ),
                ("affected_field", r"address|చిరునామా|पता"),
            ]:
                m = re.search(pattern, joined, re.I)
                if m:
                    data[k] = m.group(0)
        try:
            result, state = resolve(data, history, s["style"], s["case"], body.finish)
        except Exception as exc:
            raise api_error(exc)
        s["history"] = history
        s["case"] = state
        s["style"] = result["style"]
        result["degraded"] = degraded
        result["safe_text"] = text
        allowed = [result["reply"]]
        if card := result.get("card"):
            allowed.extend(
                [
                    " ".join(
                        x
                        for x in (card["meaning"], card["evidence"], card["unknown"])
                        if x
                    ),
                    " ".join(card["steps"]),
                    card["officer"],
                ]
            )
        s["allowed_speech"].update((result["language_code"], x) for x in allowed if x)
        return result


@app.post("/api/speak")
async def speak(body: Speech):
    s = session(body.session)
    if body.language_code not in set(LOCALES.values()):
        raise HTTPException(400, "Unsupported language")
    key = (body.language_code, body.text)
    async with s["lock"]:
        if key not in s["allowed_speech"]:
            raise HTTPException(400, "Only generated case guidance can be spoken.")
        cache = s["audio_cache"]
        if key not in cache:
            debit(s)
            try:
                audio = await providers.speak(redact(body.text), body.language_code)
            except Exception as exc:
                raise api_error(exc)
            if len(cache) >= 12:
                cache.pop(next(iter(cache)))
            if len(audio) <= 2_000_000:
                cache[key] = audio
        else:
            audio = cache[key]
    return Response(
        audio, media_type="audio/wav", headers={"Cache-Control": "no-store"}
    )


@app.post("/api/ocr/{sid}")
async def ocr(sid: str, request: Request):
    session(sid)
    data = await safeguards.bounded_body(request, 5_000_000)
    if not 0 < len(data) <= 5_000_000:
        raise HTTPException(400, "Image must be under 5 MB")
    if not (data.startswith(b"\x89PNG\r\n\x1a\n") or data.startswith(b"\xff\xd8\xff")):
        raise HTTPException(400, "Use PNG or JPEG")

    def read():
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "notice"
            file.write_bytes(data)
            result = subprocess.run(
                ["tesseract", str(file), "stdout", "-l", "eng+tel+hin"],
                capture_output=True,
                text=True,
                timeout=20,
                check=True,
            )
            return redact(result.stdout.strip())[:3500]

    try:
        text = await asyncio.to_thread(read)
    except (FileNotFoundError, subprocess.SubprocessError):
        raise HTTPException(503, "OCR unavailable. Paste the notice instead.")
    if not text:
        raise HTTPException(
            422, "No readable text found. Crop the image or paste the notice."
        )
    return {"text": text}


DIST = Path(__file__).parent / "frontend" / "dist"
if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")


@app.get("/")
def home():
    if (DIST / "index.html").exists():
        return FileResponse(DIST / "index.html")
    return {
        "message": "After the Status API ready. Start the Vite frontend or build frontend/dist."
    }
