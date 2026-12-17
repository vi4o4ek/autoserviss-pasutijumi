"""Datu pārbaude serverī. Nederīgas ievades tiek noraidītas ar saprotamu paziņojumu latviski.
Pārbaude notiek serverī, tāpēc to nevar apiet, mainot pārlūka kodu."""
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from .config import PRIORITATES, STATUSI

NUMURA_FORMA = re.compile(r"^[A-Z]{1,2}-\d{1,4}$")
CENA_MAX = Decimal("50000")


def parbaudit(forma: dict, meistaru_idi: set):
    """Atgriež (tīrie_dati, kļūdu_saraksts). Ja kļūdu saraksts nav tukšs, ierakstu nedrīkst saglabāt."""
    kludas = []

    numurs = (forma.get("auto_numurs") or "").strip().upper()
    if not NUMURA_FORMA.match(numurs):
        kludas.append("Auto numuram jābūt formātā AB-1234 (1–2 burti, domuzīme, 1–4 cipari).")

    marka = (forma.get("marka") or "").strip()
    if not marka:
        kludas.append("Norādi auto marku.")
    elif len(marka) > 40:
        kludas.append("Auto marka nedrīkst būt garāka par 40 rakstzīmēm.")

    problema = (forma.get("problema") or "").strip()
    if len(problema) < 5:
        kludas.append("Problēmas aprakstam jābūt vismaz 5 rakstzīmēm.")
    elif len(problema) > 300:
        kludas.append("Problēmas apraksts nedrīkst būt garāks par 300 rakstzīmēm.")

    statuss = forma.get("statuss") or ""
    if statuss not in STATUSI:
        kludas.append("Izvēlies statusu no saraksta.")

    prioritate = forma.get("prioritate") or ""
    if prioritate not in PRIORITATES:
        kludas.append("Izvēlies prioritāti no saraksta.")

    cena = None
    try:
        cena = Decimal((forma.get("cena") or "").replace(",", ".").strip())
        if cena < 0:
            kludas.append("Cena nevar būt negatīva.")
        elif cena > CENA_MAX:
            kludas.append("Cena nedrīkst pārsniegt 50 000 €.")
        elif cena.as_tuple().exponent < -2:
            kludas.append("Cenai drīkst būt ne vairāk kā 2 cipari aiz komata.")
    except (InvalidOperation, ValueError):
        kludas.append("Cenai jābūt skaitlim, piemēram, 85.50.")

    datums = None
    try:
        datums = datetime.strptime((forma.get("datums") or "").strip(), "%Y-%m-%d").date()
        if datums.year < 2020 or datums > date(date.today().year + 1, 12, 31):
            kludas.append("Datums ir ārpus pieņemamā laika posma.")
    except ValueError:
        kludas.append("Datumam jābūt derīgam, piemēram, 2026-12-17.")

    meistara_id = None
    try:
        meistara_id = int(forma.get("meistara_id") or "")
        if meistara_id not in meistaru_idi:
            kludas.append("Izvēlētais meistars neeksistē.")
    except ValueError:
        kludas.append("Izvēlies meistaru no saraksta.")

    tiri = {
        "auto_numurs": numurs, "marka": marka, "problema": problema, "statuss": statuss,
        "prioritate": prioritate, "cena": cena, "datums": datums, "meistara_id": meistara_id,
    }
    return tiri, kludas
