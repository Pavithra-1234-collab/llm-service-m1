
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import chat, extract, answer

app = FastAPI(
    title="LLM Service",
    description="A multi-provider AI backend service",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(extract.router)
app.include_router(answer.router)


@app.get("/")
def home():
    return {"message": "LLM Service is running!"}
