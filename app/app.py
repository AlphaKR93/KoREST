from fastapi import FastAPI

from .edmgr import app as _edmgr
from .kasi import app as _kasi
from .kma import app as _kma


app = FastAPI(
    title="KoREST",
    docs_url="/",
    redoc_url=None
)
app.mount("/edmgr", _edmgr)
app.mount("/kasi", _kasi)
app.mount("/kma", _kma)
