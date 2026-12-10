"""HTTP API for the job feed: GET /jobs?city=Pune&q=analyst"""
from fastapi import FastAPI

from jobfeed.feed import load, search

app = FastAPI(title="Fresher job feed")
JOBS = load()  # 325 posts: small enough to load once at startup


@app.get("/")
def index():
    return {"try": ["/jobs", "/jobs?city=Pune&q=analyst", "/jobs?fresher_only=false", "/docs"]}


@app.get("/jobs")
def jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
