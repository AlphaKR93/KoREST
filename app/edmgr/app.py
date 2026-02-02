from fastapi import FastAPI

from .v1 import app as _v1


app = FastAPI(
    title="KoREST 교육데이터플랫폼",
    docs_url="/",
    redoc_url=None
)
app.mount("/v1", _v1)
