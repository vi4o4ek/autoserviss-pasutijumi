from app.validation import parbaudit

MEISTARI = {1, 2, 3}

DERIGS = {
    "auto_numurs": "ab-1234", "marka": "Audi A4", "problema": "Dzinējs nestartē",
    "statuss": "atverts", "prioritate": "augsta", "cena": "85,50",
    "datums": "2026-12-17", "meistara_id": "1",
}


def test_derigi_dati_tiek_pienemti_un_numurs_kluust_lielais():
    tiri, kludas = parbaudit(DERIGS, MEISTARI)
    assert kludas == []
    assert tiri["auto_numurs"] == "AB-1234"
    assert str(tiri["cena"]) == "85.50"


def test_nederigs_numurs_tiek_noraidits():
    _, kludas = parbaudit({**DERIGS, "auto_numurs": "1234AB"}, MEISTARI)
    assert any("Auto numuram" in k for k in kludas)


def test_negativa_cena_tiek_noraidita():
    _, kludas = parbaudit({**DERIGS, "cena": "-5"}, MEISTARI)
    assert any("negatīva" in k for k in kludas)


def test_cena_nav_skaitlis():
    _, kludas = parbaudit({**DERIGS, "cena": "daudz"}, MEISTARI)
    assert any("skaitlim" in k for k in kludas)


def test_nezinams_meistars_un_statuss():
    _, kludas = parbaudit({**DERIGS, "meistara_id": "99", "statuss": "nezinams"}, MEISTARI)
    assert any("meistars neeksistē" in k for k in kludas)
    assert any("statusu" in k for k in kludas)


def test_tuksa_problema_un_nederigs_datums():
    _, kludas = parbaudit({**DERIGS, "problema": " ", "datums": "32.13.2026"}, MEISTARI)
    assert any("Problēmas aprakstam" in k for k in kludas)
    assert any("Datumam" in k for k in kludas)
