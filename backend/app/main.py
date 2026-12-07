from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import get_db

app = FastAPI(title="Chore App API")

@app.get("/health")
def health(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}