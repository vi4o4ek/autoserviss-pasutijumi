# Autoservisa remonta pasūtījumu uzskaite

Autore: Viktorija Jefimova.
Noslēguma darbs kursā "Mākslīgā intelekta pamati (MI programmatūras izstrādē)".
Tīmekļa lietotne glabā autoservisa remonta pasūtījumus. **Cilvēks** tos redz un maina lapā, **Claude** tos nolasa caur MCP serveri. Abi izmanto vienu un to pašu datubāzi.

| | Adrese |
|---|---|
| Publicētā lapa | _jāieraksta pēc publicēšanas: https://....onrender.com_ |
| MCP serveris (Claude savienotājam) | _tā pati adrese ar /mcp beigās_ |

> Bezmaksas serviss pēc 15 minūtēm bez apmeklējumiem aizmieg un pamostas apmēram minūtē. Atver lapu pirms izmēģināšanas.
> Visi dati ir izdomāti. Lapā nav pieteikšanās, tāpēc datus var mainīt jebkurš, kam ir adrese.

## Ko lietotne dara

- **Lapa:** pasūtījumu saraksts ar meklēšanu un atlasi, viena pasūtījuma skats, forma pievienošanai un labošanai, meistaru saraksts.
- **Datubāze:** PostgreSQL, divas saistītas tabulas (`meistari` un `pasutijumi`), 5 meistari un 18 pasūtījumi.
- **Datu pārbaude:** serveris noraida nederīgu auto numuru, negatīvu cenu, nederīgu datumu u.c. ar paziņojumu latviski.
- **MCP serveris** (`/mcp`): trīs tikai lasošie rīki `atvertie_pasutijumi`, `meistara_darbi`, `meklet_pec_numura`.

## Palaišana datorā

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

# PostgreSQL adrese tiek ņemta no vides mainīgā. Neglabā to kodā un Git.
export DATABASE_URL=postgresql://lietotajs:parole@localhost:5432/serviss

uvicorn app.main:app --reload        # lapa: http://localhost:8000, MCP: http://localhost:8000/mcp
pytest -q                            # testi
```

Pirmajā palaišanā tabulas un sākuma dati tiek izveidoti automātiski. Parauga vides mainīgo skatīt failā `.env.example` (pats `.env` ir Git ignorēts).

## Izvietošana

`render.yaml` apraksta Render tīmekļa servisu un bezmaksas PostgreSQL. Soļi: [docs/LIETOTAJA_PAMACIBA.md](docs/LIETOTAJA_PAMACIBA.md), D sadaļa.

## Dokumenti

- [Tehniskais apraksts](docs/TEHNISKAIS_APRAKSTS.md): uzbūves shēma, tabulas, MCP rīki, palaišana, ierobežojumi
- [Lietotāja pamācība](docs/LIETOTAJA_PAMACIBA.md): kā lietot lapu, kā pievienot MCP serveri Claude, ko darīt kļūdu gadījumā
- [Uzvedņu žurnāls](uzvednes.md): kā darbs tapa ar MI palīdzību un kur MI kļūdījās
- [MCP pārbaudes ekrānuzņēmumi](docs/ekranuznemumi)

## Struktūra

```
app/          kods: main.py (lapa), mcp_server.py (MCP), queries.py (vaicājumi), validation.py, db.py, seed.py, schema.sql
templates/    HTML veidnes
static/       CSS
tests/        automātiskie testi (pytest)
docs/         dokumentācija un ekrānuzņēmumi
render.yaml   izvietošana Render platformā
```
