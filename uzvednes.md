# Uzvedņu žurnāls

Darbu izstrādāju ar MI aģenta (Claude) palīdzību. Žurnālā ir svarīgākās uzvednes pa posmiem un vietas, kur MI kļūdījās.
Uzvednes tulkotas no krievu valodas uz latviešu valodu. Kods rakstīts ar MI, bet tēmu, risinājumu un pārbaudes izvēlējos un pārbaudīju es.

## 1. posms. Pieteikums un plāns

**Uzvedne:** "Izlasi jauno uzdevumu (noslēguma darba prasības PDF), novērtē to un sastādi izpildes plānu. Pievienoju arī darba tēmu." Pievienoju prasību PDF un divus ekrānuzņēmumus ar tēmu: klientu pieteikumu reģistra variants, autoservisa remonta pasūtījumu uzskaite (tabulas `meistari` un `pasutijumi`, trīs MCP rīki, publicēšana Render + Postgres + GitHub).

**Ko MI izdarīja:** pārlasīja prasības, pārbaudīja bezmaksas plānu ierobežojumus (Render un Claude pielāgotie savienotāji) un sastādīja plānu pa dienām.

**Uzvedne:** "Tēmu (T1) šodien apstiprināja." Pēc tam MI sāka veidot kodu.

## 2. posms. Lapa un datubāze

MI izveidoja projekta karkasu: FastAPI lapa, PostgreSQL tabulas ar ārējo atslēgu, sākuma datus (5 meistari, 18 pasūtījumi), sarakstu ar meklēšanu, ieraksta skatu un formu, kā arī datu pārbaudi serverī. Katru posmu saglabāja atsevišķā Git commit ar saprotamu nosaukumu.

## 3. posms. MCP serveris

MI izveidoja trīs tikai lasošus rīkus (`atvertie_pasutijumi`, `meistara_darbi`, `meklet_pec_numura`) ar aprakstiem, kad katru lietot. Rīkus izsauca ar īstu MCP klientu un pārbaudīja arī gadījumu "nekas nav atrasts".

## 4. posms. Publicēšana un MCP pārbaude

_Jāpapildina pēc publicēšanas Render un savienotāja pievienošanas Claude (manas uzvednes un kļūdas, kas tur radīsies)._

## 5. posms. Apraksti un prezentācija

_Jāpapildina._

## MI kļūdas (vismaz 3)

| Nr. | Kas bija nepareizi | Kā pamanīju | Kā izlaboju |
|---|---|---|---|
| 1 | MI izmantoja `from mcp.server.fastmcp import FastMCP`, bet uzstādītā MCP bibliotēkas versija 2.x ir pārdēvējusi šo klasi un mainījusi API. Kods ar šo importu nestrādāja. | Pārbaudot importu, Python izvadīja kļūdu, ka modulis nav atrasts un ka FastMCP ir pārdēvēts. | Piesaistīju stabilo versiju `mcp>=1.9,<2` failā `requirements.txt`, lai arī Render uzstāda to pašu versiju. |
| 2 | MI uzrakstīja testu, kas meklēja tekstu "Problēmas apraksts", bet lapas paziņojums saka "Problēmas aprakstam jābūt…". Tests krita, un MI to saglabāja commit pirms palaišanas. | `pytest` parādīja 1 neizturētu testu no 6. | Labāju testa tekstu un veicu atsevišķu commit "Labots tests: kļūdas teksts sakrīt ar paziņojumu". |
| 3 | MI pirmajā variantā pasūtījuma skatam izmantoja ceļu `/pasutijumi/{id}` bez tipa, tāpēc adrese `/pasutijumi/jauns` tiktu uztverta kā ID un dotu kļūdu 422, nevis formu. | Pārskatot maršrutus pirms formas pievienošanas, sapratu, ka adreses sakrīt. | Mainīju uz `/pasutijumi/{id:int}`; pēc tam pārbaudīju, ka `/pasutijumi/jauns` atver formu. |

_Šeit pievieno kļūdas, ko pats pamani publicēšanas, MCP pārbaudes un aizstāvēšanas gaitā._
