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


def meistaru_idi():
    return {m["id"] for m in query("SELECT id FROM meistari")}


def izveidot_pasutijumu(d):
    """Pievieno jaunu pasūtījumu un atgriež tā id. Dati jau ir pārbaudīti (validation.py)."""
    rindas = query(
        """INSERT INTO pasutijumi (auto_numurs, marka, problema, statuss, prioritate, cena, datums, meistara_id)
           VALUES (%(auto_numurs)s, %(marka)s, %(problema)s, %(statuss)s, %(prioritate)s, %(cena)s, %(datums)s, %(meistara_id)s)
           RETURNING id""",
        d, readonly=False,
    )
    return rindas[0]["id"]


def atjauninat_pasutijumu(pasutijuma_id, d):
    """Atjaunina esošu pasūtījumu. Atgriež True, ja ieraksts eksistēja."""
    rindas = query(
        """UPDATE pasutijumi SET auto_numurs=%(auto_numurs)s, marka=%(marka)s, problema=%(problema)s,
               statuss=%(statuss)s, prioritate=%(prioritate)s, cena=%(cena)s, datums=%(datums)s,
               meistara_id=%(meistara_id)s
           WHERE id=%(id)s RETURNING id""",
        {**d, "id": pasutijuma_id}, readonly=False,
    )
    return bool(rindas)


def atvertie_pasutijumi(prioritate=None):
    """Visi nepabeigtie pasūtījumi (statuss nav 'pabeigts'), steidzamie vispirms."""
    if prioritate:
        return query(
            f"{SELECT_PASUTIJUMS} WHERE p.statuss <> 'pabeigts' AND p.prioritate = %s {SECIBA}", (prioritate,)
        )
    return query(f"{SELECT_PASUTIJUMS} WHERE p.statuss <> 'pabeigts' {SECIBA}")


def meistara_darbi(vards, ieskaitot_pabeigtos=False):
    """Meistara pasūtījumi pēc vārda (daļēja sakritība, bez burtu reģistra)."""
    nosacijums = "" if ieskaitot_pabeigtos else "AND p.statuss <> 'pabeigts'"
    return query(f"{SELECT_PASUTIJUMS} WHERE m.vards ILIKE %s {nosacijums} {SECIBA}", (f"%{vards.strip()}%",))


def pec_numura(numurs):
    """Pasūtījumi pēc auto numura (neatkarīgi no burtu reģistra un atstarpēm)."""
    tirs = numurs.strip().upper().replace(" ", "")
    return query(
        f"{SELECT_PASUTIJUMS} WHERE upper(replace(p.auto_numurs, ' ', '')) = %s {SECIBA}", (tirs,)
    )
