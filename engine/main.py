import os
import sqlite3

import torch
from fastapi import FastAPI

app = FastAPI(title="Exam Prep Engine", version="0.1.0")

DB_PATH = os.getenv("DB_PATH", "data/app.db")


@app.get("/health")
def health() -> dict:
    return {
        "cuda": _cuda_available(),
        "db": _db_reachable(),
    }


def _cuda_available() -> bool:
    return torch.cuda.is_available()


def _db_reachable() -> bool:
    try:
        db_dir = os.path.dirname(DB_PATH)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("SELECT 1")
        return True
    except Exception:
        return False
