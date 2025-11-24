# backend/app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Depends

from app.db.session import get_db
from app.routers import llm_config
from app.routers.word_guess_routers import human_word_guess
from app.routers.word_guess_routers import llm_word_guess

app = FastAPI()

@app.get("/health")
def health(db = Depends(get_db)):
    return {"status": "ok"}

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite's default port
        "http://localhost:5174",  # Alternative Vite port
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(human_word_guess.router)
app.include_router(llm_word_guess.router)
app.include_router(llm_config.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
