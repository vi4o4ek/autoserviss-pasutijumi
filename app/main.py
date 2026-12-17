"""Tīmekļa lapa: autoservisa remonta pasūtījumu uzskaite."""
from contextlib import asynccontextmanager
from pathlib import Path

from datetime import date

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import queries
from .config import PRIORITATES, STATUSI
from .db import close_pool, init_db
from .mcp_server import mcp
from .validation import parbaudit

BASE = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE / "templates"))
templates.env.globals.update(STATUSI=STATUSI, PRIORITATES=PRIORITATES)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    async with mcp.session_manager.run():
        yield
    close_pool()


mcp_app = mcp.streamable_http_app()  # jāizveido pirms lifespan startē (izveido session_manager)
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


@app.get("/pasutijumi/{pasutijuma_id:int}")
def pasutijuma_skats(request: Request, pasutijuma_id: int, saglabats: int = 0):
    p = queries.pasutijums(pasutijuma_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Pasūtījums nav atrasts")
    return templates.TemplateResponse(request, "ieraksts.html", {"p": p, "saglabats": saglabats})


def _forma(request, forma, kludas, status_code=200, pasutijuma_id=None):
    return templates.TemplateResponse(
        request, "forma.html",
        {"f": forma, "kludas": kludas, "meistari": queries.meistari_saraksts(), "pasutijuma_id": pasutijuma_id},
        status_code=status_code,
    )


async def _nolasit_formu(request: Request) -> dict:
    dati = await request.form()
    return {k: str(v) for k, v in dati.items()}


@app.get("/pasutijumi/jauns")
def jauna_forma(request: Request):
    sakuma = {"statuss": "atverts", "prioritate": "normala", "datums": date.today().isoformat()}
    return _forma(request, sakuma, [])


@app.post("/pasutijumi")
async def izveidot(request: Request):
    forma = await _nolasit_formu(request)
    tiri, kludas = parbaudit(forma, queries.meistaru_idi())
    if kludas:
        return _forma(request, forma, kludas, status_code=422)
    jaunais_id = queries.izveidot_pasutijumu(tiri)
    return RedirectResponse(f"/pasutijumi/{jaunais_id}?saglabats=1", status_code=303)


@app.get("/pasutijumi/{pasutijuma_id:int}/labot")
def labosanas_forma(request: Request, pasutijuma_id: int):
    p = queries.pasutijums(pasutijuma_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Pasūtījums nav atrasts")
    forma = {**p, "cena": f"{p['cena']:.2f}", "datums": p["datums"].isoformat(), "meistara_id": str(p["meistara_id"])}
    return _forma(request, forma, [], pasutijuma_id=pasutijuma_id)


@app.post("/pasutijumi/{pasutijuma_id:int}")
async def saglabat(request: Request, pasutijuma_id: int):
    if queries.pasutijums(pasutijuma_id) is None:
        raise HTTPException(status_code=404, detail="Pasūtījums nav atrasts")
    forma = await _nolasit_formu(request)
    tiri, kludas = parbaudit(forma, queries.meistaru_idi())
    if kludas:
        return _forma(request, forma, kludas, status_code=422, pasutijuma_id=pasutijuma_id)
    queries.atjauninat_pasutijumu(pasutijuma_id, tiri)
    return RedirectResponse(f"/pasutijumi/{pasutijuma_id}?saglabats=1", status_code=303)


# MCP serveris pieejams adresē /mcp. Montējam pašās beigās, lai tas netraucē lapas adresēm.
app.mount("/", mcp_app)
