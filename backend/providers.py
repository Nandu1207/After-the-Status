import os, base64, httpx, json
from dotenv import load_dotenv
from .engine import parse_json
from .resolution import SYSTEM

load_dotenv()
BASE = "https://api.sarvam.ai"


def headers():
    key = os.getenv("SARVAM_API_KEY")
    if not key:
        raise RuntimeError("SARVAM_API_KEY is missing")
    return {"api-subscription-key": key}


async def transcribe(audio):
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            BASE + "/speech-to-text",
            headers=headers(),
            files={"file": ("speech.wav", audio, "audio/wav")},
            data={"model": "saaras:v4", "mode": "codemix", "language_code": "unknown"},
        )
        r.raise_for_status()
        return r.json()


async def speak(text, language):
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            BASE + "/text-to-speech",
            headers=headers(),
            json={
                "text": text,
                "language_code": language,
                "model": "bulbul:v3",
                "speaker": "priya",
            },
        )
        r.raise_for_status()
        return base64.b64decode(r.json()["audios"][0])


async def extract(history, previous, case=None, finish=False):
    # SDK call matches the user's successful local test; run outside event loop.
    import asyncio
    from sarvamai import SarvamAI

    def call():
        client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])
        response = client.chat.completions(
            model="sarvam-105b-conversations",
            messages=[
                {"role": "system", "content": SYSTEM},
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "previous_style": previous,
                            "conversation": history,
                            "case": case or {},
                            "finish": finish,
                        },
                        ensure_ascii=False,
                    ),
                },
            ],
            max_tokens=1100,
        )
        return parse_json(response.choices[0].message.content)

    return await asyncio.to_thread(call)
