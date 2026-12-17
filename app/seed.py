"""Sākuma dati. Visi dati ir izdomāti: vārdi, auto numuri un cenas nepieder reāliem cilvēkiem."""

MEISTARI = [
    ("Jānis", "Dzinēji un diagnostika"),
    ("Anna", "Bremzes un balstiekārta"),
    ("Roberts", "Riepas un riteņi"),
    ("Līga", "Elektrība un akumulatori"),
    ("Kaspars", "Ātrā apkope (eļļa, filtri)"),
]

# (auto_numurs, marka, problema, statuss, prioritate, cena, datums, meistara_id)
PASUTIJUMI = [
    ("AB-1234", "Audi A4", "Dzinējs nestartē, jāveic diagnostika", "atverts", "augsta", 85.00, "2026-12-14", 1),
    ("CD-5821", "VW Golf", "Priekšējo bremžu uzliku un disku maiņa", "darba", "normala", 240.00, "2026-12-15", 2),
    ("EF-3307", "Toyota Corolla", "Eļļas un filtru maiņa", "darba", "zema", 65.00, "2026-12-16", 5),
    ("GH-9014", "BMW 320d", "Dzinēja kļūdas lampiņa, datordiagnostika", "atverts", "augsta", 60.00, "2026-12-16", 4),
    ("JK-4476", "Skoda Octavia", "Ziemas riepu maiņa un balansēšana", "pabeigts", "zema", 45.00, "2026-12-10", 3),
    ("LM-2285", "Ford Focus", "Akumulators neuzlādējas, jāmaina", "gaida_detalas", "normala", 130.00, "2026-12-15", 4),
    ("NP-7702", "Volvo V60", "Priekšējā amortizatora troksnis", "darba", "normala", 320.00, "2026-12-12", 2),
    ("QR-1559", "Opel Astra", "Gāzu sadales siksnas maiņa", "gaida_detalas", "augsta", 410.00, "2026-12-13", 1),
    ("ST-6638", "Renault Clio", "Eļļas maiņa un ikgadējā apkope", "pabeigts", "zema", 90.00, "2026-12-09", 5),
    ("UV-4120", "Mazda 3", "Dzinēja jaudas zudums, diagnostika", "darba", "augsta", 120.00, "2026-12-16", 1),
    ("WX-8873", "Nissan Qashqai", "Riepas un diska remonts pēc bedres", "atverts", "normala", 150.00, "2026-12-17", 3),
    ("YZ-3391", "Honda Civic", "Bremžu šķidruma nomaiņa", "atverts", "zema", 55.00, "2026-12-17", 2),
    ("AC-1048", "Kia Ceed", "Ģeneratora nomaiņa", "darba", "augsta", 280.00, "2026-12-14", 4),
    ("BD-5527", "Hyundai i30", "Eļļas noplūde zem dzinēja", "gaida_detalas", "normala", 190.00, "2026-12-11", 1),
    ("CE-2916", "Mercedes C200", "Gaisa kondicionētāja pārbaude", "pabeigts", "normala", 75.00, "2026-12-08", 4),
    ("DF-7345", "Peugeot 308", "Aizmugurējo bremžu uzliku maiņa", "pabeigts", "normala", 110.00, "2026-12-09", 2),
    ("EG-6082", "Fiat Panda", "Ziemas riepu uzlikšana", "darba", "zema", 40.00, "2026-12-17", 3),
    ("FH-4719", "Suzuki Swift", "Eļļas un gaisa filtra maiņa", "atverts", "zema", 70.00, "2026-12-17", 5),
]


def seed(conn):
    """Ieliek datus tikai tad, ja tabula meistari ir tukša (tāpēc pārstartēšana datus nedublē)."""
    if conn.execute("SELECT count(*) AS n FROM meistari").fetchone()["n"] > 0:
        return
    for vards, spec in MEISTARI:
        conn.execute("INSERT INTO meistari (vards, specializacija) VALUES (%s, %s)", (vards, spec))
    for rinda in PASUTIJUMI:
        conn.execute(
            "INSERT INTO pasutijumi (auto_numurs, marka, problema, statuss, prioritate, cena, datums, meistara_id) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            rinda,
        )
