import asyncio

import httpx
import strawberry
import uvicorn
from fastapi import FastAPI, HTTPException, WebSocket
from pydantic import BaseModel, ConfigDict, Field
from strawberry.fastapi import GraphQLRouter


app = FastAPI()


# --- REST ---
@app.get("/rest/ping")
def rest_ping(message: str):
    return {"message": f"REST Pong: {message}"}


# --- WebSocket: one message, then close ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    data = await websocket.receive_text()
    await websocket.send_text(f"WS Pong: {data}")
    await websocket.close()


# --- WebSocket: stays open and answers every message ---
@app.websocket("/ws-echo")
async def websocket_echo(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"WS Pong: {data}")
    except Exception:
        pass


# --- GraphQL ---
@strawberry.type
class Query:
    @strawberry.field
    def ping(self, message: str) -> str:
        return f"GQL Pong: {message}"


app.include_router(
    GraphQLRouter(strawberry.Schema(query=Query)),
    prefix="/graphql"
)


# --- Original webhook ---
class WebhookRequest(BaseModel):
    target_url: str
    message: str


@app.post("/trigger-webhook")
async def trigger_webhook(req: WebhookRequest):
    await asyncio.sleep(0.01)

    async with httpx.AsyncClient() as client:
        await client.post(
            req.target_url,
            json={"event": "processed", "data": req.message}
        )

    return {"status": "Webhook dispatched"}



# --- Safe webhook (Part C) ---
REGISTERED_WEBHOOKS = {
    "lab-receiver": "http://127.0.0.1:9000/callback"
}


class SafeWebhookRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    webhook_id: str = Field(pattern=r"^[a-z0-9-]{1,40}$")
    message: str = Field(max_length=500)


@app.post("/v2/trigger-webhook")
async def trigger_webhook_v2(req: SafeWebhookRequest):
    target = REGISTERED_WEBHOOKS.get(req.webhook_id)

    if target is None:
        raise HTTPException(status_code=404, detail="Unknown webhook")

    async with httpx.AsyncClient(
        timeout=3.0,
        follow_redirects=False
    ) as client:
        try:
            await client.post(
                target,
                json={"event": "processed", "data": req.message}
            )
        except httpx.HTTPError:
            raise HTTPException(
                status_code=502,
                detail="Webhook delivery failed"
            )

    return {"status": "Webhook dispatched"}



if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
