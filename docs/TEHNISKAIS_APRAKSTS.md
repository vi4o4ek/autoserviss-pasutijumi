# Tehniskais apraksts

Lietotne **Autoservisa remonta pasūtījumu uzskaite**: viena un tā pati datubāze tiek parādīta divējādi. Cilvēks datus redz un maina tīmekļa lapā, bet Claude tos tikai nolasa caur MCP serveri.

## 1. Uzbūves shēma

```
 Cilvēks (dators / telefons)                 Claude (pielāgots savienotājs)
          |  HTTPS                                      |  HTTPS (MCP, Streamable HTTP)
          v                                             v
   +---------------------------------------------------------------+
   |  Render tīmekļa serviss (viens process: FastAPI + MCP)        |
   |                                                               |
   |   /pasutijumi, /meistari  ...  lapa (HTML veidnes)            |
   |   /mcp  ....................  MCP serveris (3 lasīšanas rīki) |
   |                    \                    /                     |
   |                     app/queries.py  (vieni un tie paši SQL)   |
   +----------------------------|----------------------------------+
                                v
                  Render PostgreSQL (tabulas: meistari, pasutijumi)
```

Svarīgākais: lapa un MCP rīki izmanto **vienas un tās pašas funkcijas** failā `app/queries.py`. Tāpēc tie nevar rādīt dažādus datus.

## 2. Tehnoloģijas

| Daļa | Izvēle | Kāpēc |
|---|---|---|
| Valoda un ietvars | Python 3, FastAPI | īss kods, ērti veidot gan lapu, gan MCP |
| Lapas veidnes | Jinja2 + vienkāršs CSS | bez JavaScript ietvara, strādā datorā un telefonā |
| Datubāze | PostgreSQL (Render) | dati saglabājas pēc servera pārstartēšanas (SQLite fails uz Render pazustu) |
| MCP | oficiālais `mcp` Python SDK (FastMCP), versija 1.x | atbalsta Streamable HTTP, ko izmanto Claude pielāgotie savienotāji |
| Datubāzes piekļuve | `psycopg` 3 ar savienojumu kopu | parametrizēti vaicājumi (aizsardzība pret SQL injekciju) |

## 3. Datubāzes tabulas

**meistari** (1) ←───── (daudzi) **pasutijumi**

| Tabula | Lauks | Tips | Piezīmes |
|---|---|---|---|
| meistari | id | SERIAL, PK | |
| | vards | TEXT | nav tukšs |
| | specializacija | TEXT | nav tukša |
| pasutijumi | id | SERIAL, PK | |
| | auto_numurs | TEXT | formāts AB-1234 |
| | marka | TEXT | |
| | problema | TEXT | |
| | statuss | TEXT | atverts / darba / gaida_detalas / pabeigts (CHECK) |
| | prioritate | TEXT | zema / normala / augsta (CHECK) |
| | cena | NUMERIC(8,2) | ≥ 0 (CHECK) |
| | datums | DATE | |
| | meistara_id | INTEGER | **FOREIGN KEY → meistari.id, ON DELETE RESTRICT** |

Saite: `pasutijumi.meistara_id → meistari.id`. Ja mēģina izdzēst meistaru, uz kuru atsaucas pasūtījums, datubāze to **neatļauj** (RESTRICT). Tas ir pārbaudīts testā `test_meistaru_nedrikst_dzest_ja_uz_vinu_atsaucas_pasutijums`. Sākuma dati: 5 meistari un 18 pasūtījumi, visi izdomāti (`app/seed.py`). Dati tiek ielikti tikai tad, ja tabula ir tukša, tāpēc pārstartēšana tos nedublē.

## 4. Lapas skati (prasība O1)

| Adrese | Skats |
|---|---|
| `/pasutijumi` | saraksts ar meklēšanu (numurs, marka, problēma) un atlasi pēc statusa un meistara |
| `/pasutijumi/{id}` | viena ieraksta skats |
| `/pasutijumi/jauns`, `/pasutijumi/{id}/labot` | forma datu pievienošanai un maiņai |
| `/meistari` | meistari ar atvērto darbu skaitu |
| `/health` | pārbaude, vai serviss darbojas (Render izmanto to) |

## 5. Datu pārbaude (prasība O3)

Pārbaude notiek **serverī** (`app/validation.py`), tāpēc to nevar apiet. Piemēri, ko serveris noraida ar paziņojumu latviski:

- auto numurs, kas neatbilst formātam `AB-1234`;
- negatīva vai nederīga cena (piemēram, `-5` vai `daudz`);
- tukšs vai pārāk īss problēmas apraksts;
- nederīgs datums, nezināms statuss vai nepastāvošs meistars.

Otrā aizsardzības līnija ir datubāzes CHECK un FOREIGN KEY ierobežojumi.

## 6. MCP rīki (prasība O4)

Serveris pieejams adresē `https://<serviss>.onrender.com/mcp`. Visi rīki **tikai lasa**: vaicājumi darbojas lasīšanas režīmā (`conn.read_only = True`), un datubāze noraidītu jebkuru rakstīšanu. Katra rīka apraksts Claude pasaka, kad to lietot, un ja nekas nav atrasts, atbildē ir paziņojums.

| Rīks | Parametri | Ko atgriež |
|---|---|---|
| `atvertie_pasutijumi` | `prioritate` (neobligāts) | visi nepabeigtie pasūtījumi, steidzamie vispirms |
| `meistara_darbi` | `meistars`, `ieskaitot_pabeigtos` (neobligāts) | meistara pasūtījumi (pēc noklusējuma tikai nepabeigtie) |
| `meklet_pec_numura` | `auto_numurs` | pasūtījums pēc auto numura |

## 7. Palaišana datorā

1. Instalē Python 3.12+ un PostgreSQL. Izveido tukšu datubāzi, piemēram, `serviss`.
2. `python -m venv .venv`, aktivizē vidi, `pip install -r requirements-dev.txt`.
3. Iestati vides mainīgo (neraksti to kodā): `export DATABASE_URL=postgresql://lietotajs:parole@localhost:5432/serviss`.
4. Palaid: `uvicorn app.main:app --reload`. Lapa: http://localhost:8000, MCP: http://localhost:8000/mcp.
5. Testi: `pytest -q` (vajadzīgs `DATABASE_URL`).

Pirmajā palaišanā tabulas un sākuma dati tiek izveidoti automātiski.

## 8. Izvietošana (publicēšana)

Kods atrodas GitHub, publicēšana notiek Render platformā. Failā `render.yaml` aprakstīts tīmekļa serviss un bezmaksas PostgreSQL datubāze. Datubāzes adrese (`DATABASE_URL`) tiek ielikta serviss vides mainīgajos Render panelī, **nevis kodā un nevis Git**. Soļi pa soļiem ir failā `docs/LIETOTAJA_PAMACIBA.md`.

## 9. Ierobežojumi

- Bezmaksas Render serviss pēc 15 minūtēm bez apmeklējumiem aizmieg un pamostas apmēram minūtes laikā. Pirms demonstrācijas abas adreses jāatver iepriekš.
- Bezmaksas Render PostgreSQL datubāze beidzas 30 dienas pēc izveides.
- Lapai nav pieteikšanās: datus var mainīt jebkurš, kam ir lapas adrese. Tāpēc visi dati ir izdomāti un nav personas datu.
- MCP serveris nav aizsargāts ar paroli. Tas ir pieņemams, jo rīki dati tikai lasa un dati ir izdomāti.
- Pasūtījumus lapā nevar dzēst (tikai pievienot un labot).
