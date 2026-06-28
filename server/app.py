from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn
import tempfile
import os
import uvicorn
import logging

from core.engine import MJEngine
from server.auth import security
from voice.listener import listener
from core.config import API_PORT, API_HOST, ALLOWED_IPS, BASE_DIR

logger = logging.getLogger("mj.server")

app = FastAPI(title="MJ Personal Assistant API", version="1.0.0")

# Strict CORS (Zero Trust)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_IPS, # Only allow connections from these IPs (e.g. localhost)
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

engine = MJEngine()

@app.on_event("startup")
async def startup_event():
    logger.info("Initializing MJ Engine for Web API...")
    await engine.initialize()

class QueryRequest(BaseModel):
    text: str

class QueryResponse(BaseModel):
    response: str
    
@app.post("/api/query", response_model=QueryResponse, dependencies=[Depends(security.verify_key)])
async def process_query(req: QueryRequest):
    """Secure endpoint for Web/Mobile UI to talk to MJ."""
    try:
        reply = await engine.process_query(req.text)
        return QueryResponse(response=reply)
    except Exception as e:
        logger.error(f"API Error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.post("/api/voice", response_model=QueryResponse, dependencies=[Depends(security.verify_key)])
async def process_voice(file: UploadFile = File(...)):
    """Accepts audio upload, transcribes it, and routes the query."""
    if not listener.enabled:
        raise HTTPException(status_code=503, detail="Voice STT is disabled on the server.")
        
    try:
        # Save uploaded file to temp path
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
            tmp_path = tmp.name
            content = await file.read()
            tmp.write(content)
            
        logger.info(f"Audio received. Saved to {tmp_path}")
        
        # Transcribe
        transcript = listener.transcribe_file(tmp_path)
        logger.info(f"Transcription: {transcript}")
        
        # Clean up temp file
        os.remove(tmp_path)
        
        if not transcript.strip():
             return QueryResponse(response="Mujhe kuch samajh nahi aaya. Please try again.")
             
        # Process the transcribed text as a normal query
        reply = await engine.process_query(transcript)
        return QueryResponse(response=reply)
        
    except Exception as e:
        logger.error(f"Voice API Error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error processing audio.")

@app.get("/api/health", dependencies=[Depends(security.verify_key)])
async def health_check():
    """Secure health check."""
    return {"status": "ok", "running": engine.is_running}

# Mount static files for the Web UI at the very end so API routes take precedence
ui_dir = BASE_DIR / "ui"
if not ui_dir.exists():
    ui_dir.mkdir(parents=True, exist_ok=True)
app.mount("/", StaticFiles(directory=str(ui_dir), html=True), name="ui")

def run_server():
    """Starts the uvicorn server."""
    logger.info(f"Starting Web API on {API_HOST}:{API_PORT}")
    uvicorn.run(app, host=API_HOST, port=API_PORT, log_level="warning")

if __name__ == "__main__":
    run_server()
