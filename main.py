
from fastapi import FastAPI
from routers import chat, extract

app = FastAPI(
    title="LLM Service",
    description="A multi-provider AI backend service",
    version="1.0.0"
)

app.include_router(chat.router)
app.include_router(extract.router)


@app.get("/")
def home():
    return {"message": "LLM Service is running!"}
