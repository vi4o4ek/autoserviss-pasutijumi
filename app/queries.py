"""Visi vaicājumi vienuviet. Tos izmanto gan tīmekļa lapa, gan MCP serveris,
tāpēc abi vienmēr rāda vienus un tos pašus datus."""
from .db import query

SELECT_PASUTIJUMS = """
    SELECT p.id, p.auto_numurs, p.marka, p.problema, p.statuss, p.prioritate,
           p.cena, p.datums, p.meistara_id, m.vards AS meistars
    FROM pasutijumi p
    JOIN meistari m ON m.id = p.meistara_id
"""

SECIBA = """
    ORDER BY CASE p.prioritate WHEN 'augsta' THEN 0 WHEN 'normala' THEN 1 ELSE 2 END,
             p.datums, p.id
"""


def meistari_saraksts():
    """Meistari ar atvērto (nepabeigto) pasūtījumu skaitu."""
    return query(
        """
        SELECT m.id, m.vards, m.specializacija,
               count(p.id) FILTER (WHERE p.statuss <> 'pabeigts') AS atvertie
        FROM meistari m
        LEFT JOIN pasutijumi p ON p.meistara_id = m.id
        GROUP BY m.id
        ORDER BY m.id
        """
    )


def pasutijumi_saraksts(q=None, statuss=None, meistars_id=None):
    """Pasūtījumu saraksts ar meklēšanu (numurs, marka, problēma) un atlasi pēc statusa un meistara."""
    nosacijumi, params = [], []
    if q:
        nosacijumi.append("(p.auto_numurs ILIKE %s OR p.marka ILIKE %s OR p.problema ILIKE %s)")
        params += [f"%{q}%"] * 3
    if statuss:
        nosacijumi.append("p.statuss = %s")
        params.append(statuss)
    if meistars_id:
        nosacijumi.append("p.meistara_id = %s")
        params.append(meistars_id)
    where = ("WHERE " + " AND ".join(nosacijumi)) if nosacijumi else ""
    return query(f"{SELECT_PASUTIJUMS} {where} {SECIBA}", params)


def pasutijums(pasutijuma_id):
    """Viens pasūtījums pēc id (vai None)."""
    rindas = query(f"{SELECT_PASUTIJUMS} WHERE p.id = %s", (pasutijuma_id,))
    return rindas[0] if rindas else None
