import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import documents, questions, results

# ---------------------------
# Logging Setup
# ---------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# ---------------------------
# FastAPI App
# ---------------------------
app = FastAPI(
    title="EvalRAG API",
    description="AI-powered document Q&A with built-in answer evaluation",
    version="1.0.0"
)

# ---------------------------
# CORS Middleware
# ---------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # React dev server
        "https://your-vercel-app.vercel.app"  # Production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ---------------------------
# Routes Register
# ---------------------------
app.include_router(documents.router)
app.include_router(questions.router)
app.include_router(results.router)


# ---------------------------
# Health Check
# ---------------------------
@app.get("/")
async def root():
    return {"status": "EvalRAG API is running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}