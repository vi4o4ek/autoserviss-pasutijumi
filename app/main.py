"""Tīmekļa lapa: autoservisa remonta pasūtījumu uzskaite."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import queries
from .config import PRIORITATES, STATUSI
from .db import close_pool, init_db

BASE = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE / "templates"))
templates.env.globals.update(STATUSI=STATUSI, PRIORITATES=PRIORITATES)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    close_pool()


app = FastAPI(title="Autoservisa pasūtījumu uzskaite", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")


@app.get("/")
def sakums():
    return RedirectResponse("/pasutijumi")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/pasutijumi")
def pasutijumu_saraksts(request: Request, q: str = "", statuss: str = "", meistars: str = ""):
    rindas = queries.pasutijumi_saraksts(
        q=q.strip() or None,
        statuss=statuss or None,
        meistars_id=int(meistars) if meistars.isdigit() else None,
    )
    return templates.TemplateResponse(
        request,
        "saraksts.html",
        {"rindas": rindas, "meistari": queries.meistari_saraksts(),
         "q": q, "statuss": statuss, "meistars": meistars},
    )


@app.get("/meistari")
def meistaru_saraksts(request: Request):
    return templates.TemplateResponse(request, "meistari.html", {"meistari": queries.meistari_saraksts()})


@app.get("/pasutijumi/{pasutijuma_id}")
def pasutijuma_skats(request: Request, pasutijuma_id: int, saglabats: int = 0):
    p = queries.pasutijums(pasutijuma_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Pasūtījums nav atrasts")
    return templates.TemplateResponse(request, "ieraksts.html", {"p": p, "saglabats": saglabats})
