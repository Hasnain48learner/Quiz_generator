from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import asyncio
from core.inference_pipeline import Pipeline

app = FastAPI(title="ANPR Smart City API")

class VideoRequest(BaseModel):
    source: str

@app.post("/start_anpr")
async def start_anpr(req: VideoRequest, background_tasks: BackgroundTasks):
    pipeline = Pipeline()
    # Execute heavily async pipeline
    background_tasks.add_task(pipeline.run, req.source)
    return {"status": "started", "source": req.source}

@app.get("/health")
def health():
    return {"status": "ok"}
