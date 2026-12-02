from fastapi import FastAPI

app = FastAPI()


@app.post("/callback")
def callback(data: dict):
    print("Webhook received:", data)
    return {"received": True}
