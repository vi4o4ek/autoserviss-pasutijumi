"""MCP serveris. Claude caur to nolasa tos pašus datus, ko cilvēks redz lapā.
Visi rīki tikai LASA datus (vaicājumi darbojas tikai lasīšanas režīmā, sk. db.query)."""
import os

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from . import queries
from .config import PRIORITATES, STATUSI


def _atļautie_hosti():
    hosti = ["localhost:*", "127.0.0.1:*", "testserver"]
    publiskais = os.environ.get("RENDER_EXTERNAL_HOSTNAME") or os.environ.get("PUBLIC_HOST")
    if publiskais:
        hosti.append(publiskais)
    return hosti


mcp = FastMCP(
    "Autoservisa pasūtījumi",
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=_atļautie_hosti(),
        allowed_origins=["*"],
    ),
)


def _rinda(p):
    return {
        "id": p["id"],
        "auto_numurs": p["auto_numurs"],
        "marka": p["marka"],
        "problema": p["problema"],
        "statuss": STATUSI[p["statuss"]],
        "prioritate": PRIORITATES[p["prioritate"]],
        "meistars": p["meistars"],
        "cena_eur": float(p["cena"]),
        "datums": p["datums"].isoformat(),
    }


def _atbilde(rindas, nav_atrasts):
    if not rindas:
        return {"skaits": 0, "pasutijumi": [], "zinojums": nav_atrasts}
    return {"skaits": len(rindas), "pasutijumi": [_rinda(p) for p in rindas]}


@mcp.tool()
def atvertie_pasutijumi(prioritate: str | None = None) -> dict:
    """Atgriež visus atvērtos (nepabeigtos) autoservisa remonta pasūtījumus, steidzamākos vispirms.
    Lieto, kad jautā, kuri darbi servisā šobrīd ir atvērti, procesā vai steidzami.
    Neobligāts parametrs prioritate: 'augsta' (steidzams), 'normala' vai 'zema'.
    Ja atvērtu pasūtījumu nav, atbildē ir paziņojums par to."""
    if prioritate is not None and prioritate not in PRIORITATES:
        return {"skaits": 0, "pasutijumi": [], "zinojums": "Prioritātei jābūt: augsta, normala vai zema."}
    return _atbilde(queries.atvertie_pasutijumi(prioritate), "Šobrīd nav atvērtu pasūtījumu.")


@mcp.tool()
def meistara_darbi(meistars: str, ieskaitot_pabeigtos: bool = False) -> dict:
    """Atgriež konkrēta meistara pasūtījumus. Lieto, kad jautā, ar ko nodarbojas vai cik aizņemts ir meistars.
    Parametrs meistars ir meistara vārds (piemēram, 'Jānis'; derīga arī daļēja sakritība).
    Pēc noklusējuma atgriež tikai nepabeigtos darbus; ieskaitot_pabeigtos=true parāda arī pabeigtos.
    Ja meistara ar tādu vārdu nav vai viņam nav darbu, atbildē ir paziņojums par to."""
    return _atbilde(
        queries.meistara_darbi(meistars, ieskaitot_pabeigtos),
        f"Meistaram '{meistars}' nav atrasts neviens piemērots pasūtījums (vai meistara ar tādu vārdu nav).",
    )


@mcp.tool()
def meklet_pec_numura(auto_numurs: str) -> dict:
    """Atrod pasūtījumu pēc auto reģistrācijas numura (piemēram, 'AB-1234'). Lieto, kad jautā par konkrēta auto
    statusu, cenu vai atbildīgo meistaru. Burtu reģistrs un atstarpes nav svarīgas.
    Ja ar šādu numuru pasūtījumu nav, atbildē ir paziņojums, ka tas nav atrasts."""
    return _atbilde(
        queries.pec_numura(auto_numurs), f"Pasūtījums ar auto numuru '{auto_numurs}' netika atrasts."
    )
