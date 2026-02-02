from fastapi import FastAPI

from .neis import router as _neis


app = FastAPI(
    title="KoREST 교육데이터플랫폼",
    docs_url="/",
    redoc_url=None,
    version="1"
)
app.include_router(_neis)
