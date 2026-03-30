# evrycallnote server — FastAPI processing engine
# Usage: uvicorn main:app --host 0.0.0.0 --port 8000

from fastapi import FastAPI

app = FastAPI(
    title="evrycallnote",
    description="Local meeting transcription and summarization server",
    version="0.1.0",
)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}
