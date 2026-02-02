from fastapi import FastAPI

from .rise_set import router as _rise_set


app = FastAPI(
    title="KoREST 한국천문연구원",
    version="1",
    summary="",
    description=""
)
app.include_router(_rise_set)
