from fastapi import FastAPI
from app.api.jobs import router as job_router
app = FastAPI()

@app.get("/health")
def health()-> dict[str,str]:
    return {"status":"ok"}

app.include_router(job_router)
