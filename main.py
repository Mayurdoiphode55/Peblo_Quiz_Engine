from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from models.database import init_db
from routers import ingest, quiz, answers

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown

app = FastAPI(title="Peblo Quiz Engine", lifespan=lifespan)

# Allow all CORS for simple testing with index.html file protocol
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest.router)
app.include_router(quiz.router)
app.include_router(answers.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Peblo Quiz Engine API"}
