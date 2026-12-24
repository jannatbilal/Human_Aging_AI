# SQLite se PostgreSQL (Supabase) — setup guide

> Pehli bar yeh project set kar rahe hain to `START-HERE.md` pehle parhein.
> Yeh file sirf database ke hisse ke liye hai.
>
> **Saari commands `Human_Aging_AI/backend` folder ke andar se chalti hain.**

Yeh backend ab SQLite ke bajaye PostgreSQL par chalta hai. Aap ka Supabase
account hi PostgreSQL hai, koi naya account nahi chahiye.

Teen kaam karne hain: schema banana, data bhejna, backend chalana.

---

## 0. Pehle ek baar: psycopg install

```
cd Human_Aging_AI\backend
pip install -r requirements.txt
```

SQLite Python ke saath aata tha, is liye kuch install nahi karna parta tha.
PostgreSQL ke liye driver chahiye — `psycopg`. `[binary]` ka matlab hai bana
banaya version, compile karne ki zarurat nahi.

---

## 1. Supabase se connection string lena

Supabase dashboard → aap ka project → upar **Connect** → **Session pooler**.

Wahan is shakal ki ek line milegi:

```
postgresql://postgres.xxxxxxxx:[YOUR-PASSWORD]@aws-0-region.pooler.supabase.com:5432/postgres
```

`[YOUR-PASSWORD]` ki jagah apna database password likhna hai (project banate
waqt jo set kiya tha; bhool gaye hain to Settings → Database → Reset password).

> **Yeh line kisi ko na bhejein, aur na hi kisi file mein likh kar GitHub par
> push karein.** Ismein aap ka password hai. Yeh sirf aap ke apne computer ke
> environment variable mein rehni chahiye. Code mein kahin bhi password likha
> hua nahi hai — sab `DATABASE_URL` se parha jata hai.

---

## 2. DATABASE_URL set karna

**Windows PowerShell** (har naye terminal mein):

```powershell
$env:DATABASE_URL = "postgresql://postgres.xxxx:PASSWORD@aws-0-region.pooler.supabase.com:5432/postgres"
```

**Windows, permanently** (ek baar, phir terminal band kar ke naya kholein):

```powershell
setx DATABASE_URL "postgresql://postgres.xxxx:PASSWORD@aws-0-region.pooler.supabase.com:5432/postgres"
```

**Mac / Linux:**

```bash
export DATABASE_URL='postgresql://postgres.xxxx:PASSWORD@aws-0-region.pooler.supabase.com:5432/postgres'
```

Check karne ke liye: `echo $env:DATABASE_URL` (PowerShell) ya `echo $DATABASE_URL`.

---

## 3. Schema banana (tables)

Do tareeqe, jo aasan lage:

**A. Supabase ke SQL Editor se (sabse aasan):**
Dashboard → SQL Editor → New query → `schema.sql` ka poora content paste
karein → Run.

**B. psql se:**

```
psql "$DATABASE_URL" -f schema.sql
```

Schema `IF NOT EXISTS` ke saath likha hai, is liye dobara chalane se kuch
kharab nahi hota.

---

## 4. Data bhejna (SQLite se PostgreSQL)

Yeh script aap ki purani `.db` file parh kar Supabase mein data daal deti hai.

```
# Windows PowerShell
$env:SQLITE_PATH = "database\aging_platform.db"
python migrate_to_postgres.py

# Mac / Linux
SQLITE_PATH=database/aging_platform.db python3 migrate_to_postgres.py
```

Script khud hi aakhir mein ginti kar ke batati hai ke har table mein utne hi
rows pohnche ya nahi:

```
verifying…
  genes                    407 ->   407  ok
  compounds                100 ->   100  ok
  ...
1234 rows migrated.
All tables match the SQLite file.
```

Agar ginti match na ho to script error ke saath band ho jati hai, chup chap
aage nahi barhti.

Script dobara chalai ja sakti hai — har bar table khali kar ke naya data
daalti hai, duplicate nahi banti.

---

## 5. Backend chalana

```
python -m uvicorn backend.main:app --reload
```

Yeh command `backend` folder ke andar se chalti hai, project ke root se nahi:
`main.py` file `backend/backend/main.py` par hai, is liye module ka naam
`backend.main:app` hai. (Purane README mein yeh command ghalat likhi hui thi.)

Phir browser mein `http://127.0.0.1:8000/gene-candidates/statistics` kholein.
Yeh aana chahiye:

```json
{"total_genes":100,"significant_genes":2,"exploratory_genes":98,
 "increasing_with_age":54,"decreasing_with_age":46}
```

Frontend pehle ki tarah chalta rahega, usmein kuch nahi badla.

---

## Masle aur unka hal

**`DATABASE_URL is not set`**
Step 2 nahi hua, ya naya terminal khol liya aur `$env:` wala tareeqa use kiya
tha (woh sirf usi terminal mein chalta hai). `setx` use karein ya dobara set
karein.

**`connection timeout` ya `could not translate host name`**
Supabase free project ek hafte tak istemal na ho to so jata hai. Dashboard
kholne se jaag jata hai, phir dobara koshish karein. Internet aur string ka
host hissa bhi check kar lein.

**`password authentication failed`**
Password ghalat hai ya `[YOUR-PASSWORD]` waise ka waisa reh gaya hai.
Settings → Database → Reset password.

**`relation "genes" does not exist`**
Step 3 (schema) nahi chala.

**`pg_dump was not found`** (sirf backup endpoint par)
PostgreSQL client tools install karein. Windows par PostgreSQL ka installer,
Linux par `postgresql-client`. Baqi backend iske baghair bhi theek chalta hai.
