from fastapi import FastAPI, Request, Header, HTTPException
import hmac, hashlib

app = FastAPI()

WEBHOOK_AUTH_TOKEN = "your_token_here"

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/query/{query_name}")
def read_item(query_name: int):
    return {"item_id": query_name}

@app.put("/items/{item_id}")
def update_item(item_id: int):
    return {"item_id": item_id}

@app.post("/webhook")
async def handle_webhook(
    request: Request,
    authorization: str = Header(None)
):
    if not authorization or authorization != f"Bearer {WEBHOOK_AUTH_TOKEN}":
        raise HTTPException(status_code=401, detail="Unauthorized")

    payload = await request.json()
    event_type = request.headers.get("X-Event-Type")

    print(f"Event: {event_type}, Payload: {payload}")
    return {"status": "received"}
