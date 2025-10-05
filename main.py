import os, requests
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
RELAY_KEY = os.getenv("RELAY_KEY", "")  # کلید ساده برای احراز هویت

if not BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is required")

TG_API = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

@app.get("/")
def root():
    return {"ok": True, "msg": "relay is up"}

@app.post("/send")
async def send(req: Request):
    try:
        body = await req.json()
    except:
        body = {}
    client_key = req.headers.get("X-Relay-Key") or body.get("relay_key")
    if RELAY_KEY and client_key != RELAY_KEY:
        raise HTTPException(status_code=401, detail="bad relay key")

    chat_id = str(body.get("chat_id", "")).strip()
    text = str(body.get("text", "")).strip()
    if not chat_id or not text:
        raise HTTPException(status_code=400, detail="chat_id/text required")

    r = requests.post(TG_API, json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"}, timeout=15)
    ok = False
    try:
        resp = r.json()
        ok = bool(resp.get("ok"))
    except Exception:
        resp = {"raw": r.text}
    return {"ok": ok, "status": r.status_code, "resp": resp}
