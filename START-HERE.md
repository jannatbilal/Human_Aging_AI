# START HERE — yeh zip kahan rakhni hai aur kya karna hai

Yeh aap ka poora project hai: frontend, backend, ML ke scripts, sab. Purane
project ka **replacement** hai, uska hissa nahi.

---

## Qadam 1 — kahan rakhni hai

Zip ko kisi bhi aasan jagah khol lein, misal ke taur par:

```
C:\Users\imamj\Documents\Human_Aging_AI
```

**Desktop par ya Downloads mein na rakhein** — Downloads ko log saaf karte
rehte hain, aur Desktop par OneDrive sync beech mein masla kar sakta hai.

Purana wala folder **delete na karein**. Use `Human_Aging_AI_purana` naam de kar
rakh chhorein. Do wajahein:

1. Usmein woh bari data files hain jo is zip mein nahi aayin (niche Qadam 2)
2. Agar kuch ghalat ho jaye to wapas jaane ka rasta rehta hai

Jab naya wala poora chal jaye, tab purana delete kar dijiyega.

---

## Qadam 2 — teen bari data folders purane se copy karni hain

Is zip mein **21 MB** hai. Aap ke asli project mein **279 MB** tha. Farq woh
raw files hain jo GEO aur ChEMBL se download hui thin — inmein maine kuch nahi
badla aur woh aap ke paas pehle se hain, is liye zip mein nahi daalin (warna
zip 280 MB ki hoti).

Purane folder se yeh **12 files** naye folder mein wohi jagah par copy kar
dijiye:

**`analysis/data/` mein:**
```
GPL10558-50081.txt                              (69 MB)
chembl_compound_protein_evidence.csv            (29 MB)
chembl_compound_protein_evidence_named.csv      (28 MB)
chembl_compound_protein_evidence_named_set.csv  (28 MB)
compound_evidence_step3_preliminary.csv         (6.4 MB)
compound_evidence_step4_deduplicated.csv        (6.4 MB)
GSE58137-GPL10558_series_matrix.txt.gz          (14 MB)
GSE58137-GPL10558_series_matrix (1).txt
GSE58137-GPL10558_series_matrix (1).txt.gz
```

**`age_prediction/data/` mein:**
```
expression_age_table.csv                        (18 MB)
GSE58137-GPL10558_series_matrix.txt.gz          (14 MB)
GPL10558.annot.gz                               (7 MB)
```

**Yeh sirf tab chahiye jab aap ML wale scripts dobara chalayein.** Website aur
backend inke baghair poore chalte hain — jo nataij in files se nikle the woh
pehle hi database aur `frontend/public/data.js` mein mahfooz hain.

---

## Qadam 3 — chalana

### Backend

```
cd Human_Aging_AI\backend
pip install -r requirements.txt
```

Phir `README-POSTGRES.md` kholein — usmein Supabase ka setup step by step hai
(connection string lena, `DATABASE_URL` set karna, `schema.sql` chalana,
`migrate_to_postgres.py` se data bhejna). Yeh ek baar ka kaam hai.

Uske baad har dafa sirf:

```
cd Human_Aging_AI\backend
python -m uvicorn backend.main:app --reload
```

Backend `http://127.0.0.1:8000` par chalega.

> Dhyan rahe: command `backend` folder **ke andar se** chalti hai, project ke
> root se nahi. File `backend/backend/main.py` par hai, is liye module ka naam
> `backend.main:app` hai. (Purane README mein yeh command ghalat likhi hui thi.)

### Frontend

Doosra terminal kholein:

```
cd Human_Aging_AI\frontend
npm install
node server.js
```

Website `http://localhost:5000` par khulegi.

`npm install` is liye chahiye ke `node_modules` zip mein nahi hai — woh 17 MB
ka tha aur ek command se wapas ban jata hai.

---

## Project mein kya kahan hai

```
Human_Aging_AI/
├── START-HERE.md           ← yeh file
├── README-POSTGRES.md      ← Supabase setup, step by step
├── WHAT-CHANGED.md         ← har change ki wajah (mam ke liye)
├── AUDIT.md                ← har data file kis kaam ki, kya nikala gaya, kya test hua
├── README-AUTH.md          ← login ka setup: AUTH_SECRET, accounts, roles
├── README.md               ← aap ka purana README
│
├── backend/
│   ├── backend/            ← API ka saara code (PostgreSQL par convert shuda)
│   │   ├── main.py             endpoints
│   │   ├── db.py               NAYA: connection ek hi jagah
│   │   └── auth.py             NAYA: passwords, tokens, role checks
│   ├── database/           ← SQLite file (migration isi se parhti hai)
│   ├── schema.sql          ← NAYA: PostgreSQL ke tables (users bhi)
│   ├── create_user.py      ← NAYA: accounts banata hai
│   ├── migrate_to_postgres.py  ← NAYA: data SQLite se Supabase bhejta hai
│   └── requirements.txt
│
├── frontend/
│   ├── public/             ← NAYA design: website ki saari files
│   │   ├── index.html
│   │   ├── style.css
│   │   ├── data.js             genes/compounds ka data
│   │   ├── structures.js       chemical structures
│   │   └── js/                 6 files mein bata hua code
│   │       ├── core.js         helpers, API calls
│   │       ├── app.js          routing
│   │       ├── assistant.js    chatbot
│   │       ├── account.js      NAYA: sign in / sign out
│   │       └── view-*.js       screens
│   └── server.js           ← /api/* ko backend tak pohnchata hai
│
├── age_prediction/         ← umar ke models (Elastic Net, RF, XGBoost)
├── analysis/codes/         ← GEO data ka analysis
├── protein_features/       ← protein ke features (AAC, DPC, k-mer)
├── compound_ai/            ← compounds par QSAR
└── netlify.toml            ← Netlify deploy ki settings
```

---

## Agar website khul jaye lekin data na dikhe

Iska matlab frontend chal raha hai aur backend nahi. Check karein:

1. Backend wala terminal abhi chal raha hai?
2. `http://127.0.0.1:8000/gene-candidates/statistics` browser mein kholein —
   yeh aana chahiye:
   ```json
   {"total_genes":100,"significant_genes":2,...}
   ```
3. Agar `DATABASE_URL is not set` likha aaye to `README-POSTGRES.md` ka
   Qadam 2 baqi hai.

Website ke zyada tar screens `data.js` se chalte hain, is liye backend band ho
to bhi bohot kuch dikhta hai — upar ek banner aa jata hai ke live data
nahi mil raha.

---

## Do baatein batana zaroori hain

**1. Login lag gaya hai — lekin `AUTH_SECRET` set karna aap ka kaam hai.**
Jab tak woh set nahi hota, login band rehta hai aur har likhne wala route
mana kar deta hai. `README-AUTH.md` mein do minute ka setup hai. Uske baad
`python create_user.py` se apna admin account bana lein.

**2. Ek purana bug abhi bhi hai.**
`/genes/{unknown}/proteins` ghalat gene ke naam par 404 ke bajaye 500 deta hai.
Yeh SQLite wale version mein bhi aisa hi tha, conversion se nahi aaya. Theek
karna ho to bata dijiye.
