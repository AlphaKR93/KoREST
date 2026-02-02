from fastapi import FastAPI

from .v1 import app as _v1


app = FastAPI(
    title="KoREST 한국천문연구원",
    version="1",
    summary="",
    description="",
)
app.mount("/v1", _v1)
