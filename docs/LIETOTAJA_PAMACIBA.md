# Lietotāja pamācība

## A. Lapas lietošana

1. Atver lapas adresi (to atradīsi README.md augšā). Ja lapa neatveras uzreiz, pagaidi apmēram minūti: bezmaksas serviss pamostas.
2. **Saraksts:** lapā "Pasūtījumi" redzami visi remonta pasūtījumi. Meklēšanas laukā ieraksti auto numuru, marku vai problēmas vārdu un spied "Meklēt". Vari atlasīt arī pēc statusa vai meistara.
3. **Viens pasūtījums:** spied uz auto numura, lai atvērtu pilno informāciju.
4. **Jauns pasūtījums:** spied "+ Jauns pasūtījums", aizpildi visus laukus un spied "Saglabāt".
5. **Labot:** atver pasūtījumu, spied "Labot", izmaini datus un spied "Saglabāt".
6. **Meistari:** sadaļā "Meistari" redzams, cik atvērtu darbu ir katram meistaram.

**Ja parādās sarkans paziņojums "Ierakstu neizdevās saglabāt":** izlasi sarakstu zem tā. Piemēram, auto numuram jābūt formātā `AB-1234`, cenai jābūt skaitlim, kas nav negatīvs. Izlabo norādīto lauku un saglabā vēlreiz. Aizpildītie dati nepazūd.

## B. MCP servera pievienošana Claude

Vajadzīgs Claude konts. Bezmaksas kontā var pievienot **vienu** pielāgotu savienotāju.

1. Pirms sākuma atver MCP adresi pārlūkā jebkurā veidā (piemēram, lapas adresi), lai serviss pamostas.
2. Claude atver **Customize → Connectors** (Pielāgot → Savienotāji).
3. Spied **Add** (Pievienot) un izvēlies **Add custom connector** (Pievienot pielāgotu savienotāju).
4. Nosaukumā ieraksti, piemēram, `Autoserviss`.
5. Servera adresē ieraksti MCP adresi ar galu `/mcp`, piemēram: `https://TAVS-SERVISS.onrender.com/mcp`. Spied **Continue**.
6. Autentifikācijas iestatījumus atstāj, kā Claude tos noteica (šim serverim paroles nav). Spied **Add**.
7. Jaunā sarunā ieslēdz savienotāju `Autoserviss` un uzdod jautājumu, piemēram:
   - "Kuri pasūtījumi šobrīd ir atvērti un steidzami?"
   - "Ar kādiem darbiem nodarbojas meistars Jānis?"
   - "Kāds statuss ir auto ar numuru AB-1234?"
8. Claude parādīs, kuru rīku izsauca. Salīdzini atbildi ar to, ko redzi lapā.

## C. Ko darīt kļūdu gadījumā

| Problēma | Ko darīt |
|---|---|
| Lapa vai MCP neatveras / ilgi ielādējas | Bezmaksas serviss pamostas apmēram minūtē. Pagaidi un pamēģini vēlreiz. |
| Claude raksta, ka savienotājs nav pieejams | Pārbaudi, ka adrese beidzas ar `/mcp` un ka serviss ir pamodies. Izdzēs savienotāju un pievieno no jauna. |
| Claude nevar pievienot otru savienotāju | Bezmaksas kontā ir tikai viens pielāgotais savienotājs. Izdzēs veco. |
| Claude atbild "nav atrasts" | Pārbaudi numuru vai vārdu lapā. Rīks pasaka, ka nekas nav atrasts, ja ieraksta nav. |
| Claude atbilde atšķiras no lapas | Atsvaidzini lapu (F5) un jautā vēlreiz. Ja atšķirība paliek, pārbaudi, vai abi izmanto vienu un to pašu servisu. |
| Lapa raksta "Internal Server Error" | Atver Render paneli → serviss → Logs, un pārbaudi, vai `DATABASE_URL` ir iestatīts un datubāze nav beigusies. |

## D. Publicēšana (autoram)

1. Izveido GitHub repozitoriju un augšupielādē kodu (`git push`).
2. Render panelī izvēlies **New → Blueprint**, pievieno repozitoriju. Render izlasīs `render.yaml` un izveidos tīmekļa servisu un bezmaksas datubāzi.
3. Pagaidi, līdz statuss ir "Live". Lapas adrese ir `https://<nosaukums>.onrender.com`. MCP adrese ir tā pati ar `/mcp` beigās.
4. Ja Blueprint nestrādā: izveido **New → PostgreSQL** (bezmaksas), tad **New → Web Service** (Build: `pip install -r requirements.txt`, Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`) un vides mainīgo `DATABASE_URL` iestati uz datubāzes **Internal Database URL**.
5. Paroles un adreses nekad neraksti kodā vai GitHub. Tās glabājas tikai Render vides mainīgajos.
