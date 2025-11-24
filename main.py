import hashlib
import time
import requests
from fastapi import FastAPI, Request
from pydantic import BaseModel
from fastapi.responses import PlainTextResponse

app = FastAPI()

PIXEL_ID = "838804619044392"
ACCESS_TOKEN = "EAAWPtK8Wj1gBQJAU7MnLdbPWudU08okOv4WAayn3U57ZAjQokVPZB8lTzXDDsYjL8wXrVnmP9WG3b5bxZAyELoV1bPJZAUZCjE2A5LQ8624ZBYA4vWnrxEH9AHrl93r4CcfB37DlGG4LJT7X7u9Y2pH1p19srZBsSQnr5Iuh5ew8BUmUFchoGziN1bZAKWrBZCwZDZD"
VERIFY_TOKEN = "SuperSecret12345"

META_CAPI_URL = f"https://graph.facebook.com/v18.0/{838804619044392}/events"

def sha256_hash(value: str):
    if not value:
        return None
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()

class CAPIEvent(BaseModel):
    event_name: str
    event_time: int = int(time.time())
    event_id: str | None = None
    action_source: str = "website"
    event_source_url: str | None = None
    referrer_url: str | None = None

    # Customer information fields
    email: str | None = None
    phone: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    gender: str | None = None
    date_of_birth: str | None = None
    city: str | None = None
    state: str | None = None~
    zip_code: str | None = None
    country: str | None = None
    
    # System data
    client_ip_address: str | None = None
    client_user_agent: str | None = None
    
    # Meta IDs
    fbc: str | None = None
    fbp: str | None = None
    external_id: str | None = None
    lead_id: str | None = None

    # Custom data
    custom_data: dict | None = None

@app.get("/webhook")
async def verify_webhook(request: Request):
    hub_mode = request.query_params.get("hub.mode")
    hub_token = request.query_params.get("hub.verify_token")
    hub_challenge = request.query_params.get("hub.challenge")
    
    if hub_mode == "subscribe" and hub_token == VERIFY_TOKEN:
        return PlainTextResponse(content=hub_challenge)
    return PlainTextResponse(content="Error, invalid token", status_code=403)

@app.post("/send_capi")
async def send_to_capi(event: CAPIEvent, request: Request):

    user_data = {
        "em": sha256_hash(event.email),
        "ph": sha256_hash(event.phone),
        "fn": sha256_hash(event.first_name),
        "ln": sha256_hash(event.last_name),
        "ge": sha256_hash(event.gender),
        "db": sha256_hash(event.date_of_birth),
        "ct": sha256_hash(event.city),
        "st": sha256_hash(event.state),
        "zp": sha256_hash(event.zip_code),
        "country": sha256_hash(event.country),

        # NO HASH
        "external_id": event.external_id,
        "client_ip_address": event.client_ip_address,
        "client_user_agent": event.client_user_agent,
        "fbc": event.fbc,
        "fbp": event.fbp,
        "lead_id": event.lead_id,
    }

    payload = {
        "data": [
            {
                "event_name": event.event_name,
                "event_time": event.event_time,
                "event_id": event.event_id,
                "action_source": event.action_source,
                "event_source_url": event.event_source_url,
                "referrer_url": event.referrer_url,
                "user_data": user_data,
                "custom_data": event.custom_data
            }
        ]
    }

    response = requests.post(
        META_CAPI_URL,
        params={"access_token": ACCESS_TOKEN},
        json=payload
    )

    return {
        "sent_payload": payload,
        "response_from_meta": response.json()
    }
