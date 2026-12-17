"""Integrācijas testi. Vajadzīga PostgreSQL datubāze (vides mainīgais DATABASE_URL), citādi testi tiek izlaisti."""
import os

import pytest

pytestmark = pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="Nav DATABASE_URL")

DERIGS = {
    "auto_numurs": "ZZ-9999", "marka": "Testa auto", "problema": "Testa problēma",
    "statuss": "atverts", "prioritate": "zema", "cena": "12.50",
    "datums": "2026-12-17", "meistara_id": "1",
}


@pytest.fixture(scope="module")
def klients():
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as c:
        yield c


def test_saraksts_un_meklesana(klients):
    assert klients.get("/pasutijumi").status_code == 200
    r = klients.get("/pasutijumi?q=audi")
    assert "AB-1234" in r.text
    r = klients.get("/pasutijumi?q=nekas-tads-nav")
    assert "Nekas netika atrasts" in r.text


def test_ierakstu_skaits_atbilst_prasibam():
    from app.db import query

    assert query("SELECT count(*) AS n FROM pasutijumi")[0]["n"] >= 15
    assert query("SELECT count(*) AS n FROM meistari")[0]["n"] >= 2


def test_nederigi_dati_tiek_noraidit_un_nesaglabajas(klients):
    from app.db import query

    pirms = query("SELECT count(*) AS n FROM pasutijumi")[0]["n"]
    r = klients.post("/pasutijumi", data={**DERIGS, "auto_numurs": "nepareizs"})
    assert r.status_code == 422 and "Auto numuram" in r.text
    r = klients.post("/pasutijumi", data={**DERIGS, "cena": "-5"})
    assert r.status_code == 422 and "negatīva" in r.text
    assert query("SELECT count(*) AS n FROM pasutijumi")[0]["n"] == pirms


def test_pievienot_un_labot_un_atrast_mcp(klients):
    from app import mcp_server
    from app.db import query

    r = klients.post("/pasutijumi", data=DERIGS, follow_redirects=False)
    assert r.status_code == 303
    nid = int(r.headers["location"].split("/")[2].split("?")[0])
    try:
        # MCP rīks redz to pašu ierakstu, ko pievienoja lapa
        atbilde = mcp_server.meklet_pec_numura("zz-9999")
        assert atbilde["skaits"] == 1 and atbilde["pasutijumi"][0]["statuss"] == "Atvērts"
        # pēc statusa maiņas lapā MCP atbilde mainās
        klients.post(f"/pasutijumi/{nid}", data={**DERIGS, "statuss": "pabeigts"}, follow_redirects=False)
        assert mcp_server.meklet_pec_numura("ZZ-9999")["pasutijumi"][0]["statuss"] == "Pabeigts"
        assert all(p["auto_numurs"] != "ZZ-9999" for p in mcp_server.atvertie_pasutijumi()["pasutijumi"])
    finally:
        query("DELETE FROM pasutijumi WHERE id = %s", (nid,), readonly=False)


def test_mcp_nav_atrasts_zinojums():
    from app import mcp_server

    atbilde = mcp_server.meklet_pec_numura("QQ-0000")
    assert atbilde["skaits"] == 0 and "netika atrasts" in atbilde["zinojums"]


def test_mcp_meistara_darbi():
    from app import mcp_server

    atbilde = mcp_server.meistara_darbi("Jānis")
    assert atbilde["skaits"] > 0 and {p["meistars"] for p in atbilde["pasutijumi"]} == {"Jānis"}


def test_vaicajumi_pec_noklusejuma_ir_tikai_lasisana():
    import psycopg

    from app.db import query

    with pytest.raises(psycopg.errors.ReadOnlySqlTransaction):
        query("DELETE FROM pasutijumi WHERE id = -1")


def test_meistaru_nedrikst_dzest_ja_uz_vinu_atsaucas_pasutijums():
    import psycopg

    from app.db import query

    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        query("DELETE FROM meistari WHERE id = 1", readonly=False)
