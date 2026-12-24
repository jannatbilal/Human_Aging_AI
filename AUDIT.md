# Project audit — 23 December 2026

Poore project ka ek baar sirey se jaiza: kaun si files kis kaam ki hain, kya
nikala gaya, aur kya kya test hua.

---

## 1. Data files — kya hai aur kya hona chahiye

Package mein **55 data files** hain. Inhein teen hisson mein baanta ja sakta
hai.

### Jo code parhta hai (39 files) — zaroori

Yeh pipeline ka hissa hain: ek script banati hai, doosri parhti hai. Misal:
`analysis/data/ranked_candidate_genes.csv` → `backend/Data/` → database →
website. Inmein se kisi ko nikalne se kuch toot jayega.

### Jo code nahi parhta, lekin **rakhni chahiye** (6 files)

Yeh aap ke kaam ka saboot hain. Mam poochein "yeh number kahan se aaya" to
jawab inhi mein hai:

| File | Kya hai |
|---|---|
| `chembl_document_audit.csv` | 175 ChEMBL documents — kaun sa patent hai, kaun si publication |
| `chembl_nonpatent_document_audit_checkpoint.csv` | 790 publications, DOI aur PubMed ID ke saath |
| `chembl_priority_binding_evidence.csv` | 23 direct-binding records — assay, value, DOI. Prioritization ke "direct binding" wale dawe isi par khare hain |
| `uniprot_refseq_bulk_validation_report.csv` | 278 protein mappings ki validation |
| `uniprot_refseq_reconciliation_draft.csv` | 95 genes ki RefSeq–UniProt reconciliation |
| `expression_age_matrix.csv` | 106 logon ka expression + umar, compact shakal mein |

### Jo nikal di gayin (7 files)

| File | Kyun |
|---|---|
| `backend/database/aging_platform_backup.db` | naam "backup" tha lekin ismein sirf **2 genes, 3 compounds, 1 link** thay — yeh shuru ka test database tha. **Khatarnak tha**: koi ise asli backup samajh kar restore kar deta to poora data chala jata |
| `analysis/data/chembl_nonpatent_document_audit.csv` | **0 bytes** — woh run beech mein mar gaya tha. Asli data `_checkpoint` wali file mein hai |
| `backend/backend/GenAge zip file.py` | `import_genage.py` ka pehla draft (57 lines vs 115). Naam mein space hai is liye Python ise import bhi nahi kar sakta |
| `backend/Data/human_genes.zip` | **zip thi hi nahi** — 44 bytes ki text file jismein likha tha `c:\Users\imamj\Downloads\human_genes (3).zip`. GenAge ka data pehle hi database mein hai (407 genes), to iski zarurat nahi thi. Ab script saaf keh deti hai "ZIP file nahi mili" bajaye ajeeb error ke |
| `original_command.txt` | purane `J:` drive ke commands |
| `Set-Location JHuman_Aging_AIfronten.txt` | wohi, galti se bani hui file |
| `age_prediction/requirements_age_model_v2.txt` | v1 se **byte-by-byte bilkul yaksan**. Aur `train_age_model_v2.py` ise khud bana deta hai |

### Jo zip mein hain hi nahi (12 files, 240 MB)

GEO aur ChEMBL se download hui raw files. Inmein kabhi kuch nahi badla aur aap
ke paas purane folder mein mojood hain. Fehrist `START-HERE.md` mein hai.

**Sirf tab chahiye jab ML scripts dobara chalayein.** Website aur backend inke
baghair poore chalte hain.

### Duplicates (5 jode) — rehne diye

Yeh ek jaisi files do jagah hain:

```
analysis/data/sample_info.csv              == age_prediction/data/sample_info.csv
analysis/data/genes_for_compound_analysis.csv == age_prediction/data/...
analysis/data/final_gene_protein_information.csv == backend/Data/...
analysis/data/integration_gene_candidates.csv == backend/Data/...
```

Yeh pipeline ke handoff points hain — analysis banata hai, backend parhta hai.
Dono taraf code inhein naam se parhta hai, is liye ek bhi hataने se cheezein
toot jatin. Jagah bhi sirf 100 KB ke qareeb lagti hai.

---

## 2. Naya: database connection ab site par dikhta hai

Pehle sirf **masla** dikhta tha — backend band ho to warning aati thi. Chalne
par kuch nahi.

Ab sidebar mein, "Data sources" ke upar, ek status rehta hai:

| Halat | Dikhta hai |
|---|---|
| Page khulte hi | ⚪ Checking database… |
| API ne jawab diya | 🟢 **Live database** (hara) |
| API nahi mila | 🟡 **Offline snapshot** (amber) |

Dot par maus le jayein to tafseel aati hai — live par "100 genes loaded from
the API", offline par asal error.

**Yeh koi sajawat nahi hai.** Status us request ke nateeje se set hota hai jo
website shuru hote hi genes laane ke liye bhejti hai — alag se koi ping nahi
hai. Yani jo likha hai wohi hua hai. Mobile par drawer kholne par bhi dikhta
hai.

Mam ko dikhane ke liye yeh kaam ka hai: hara dot matlab data waqai Supabase se
aa raha hai, kisi file se nahi.

---

## 3. Ek purana bug theek kiya

`/genes/{unknown}/proteins` na milne wale gene par **500** deta tha (yani
"server kharab ho gaya"), jabke hona chahiye tha **404** ("aisa gene hai hi
nahi").

Yeh SQLite wale version mein bhi aisa hi tha. Ab theek hai:

```
/genes/NOTAGENE/proteins  ->  404
/genes/IFRD1/proteins     ->  200
```

---

## 4. Kya kya test hua

| Cheez | Nateeja |
|---|---|
| Python files compile | **68/68**, zero errors |
| API endpoints | **45/45** jawab de rahe hain |
| Numbers SQLite se match | 100 genes, 2 significant, 54 up / 46 down, COL9A2 rho 0.4896 |
| Website ke screens | **9/9**, har nav link sahi jagah le jata hai |
| Gene detail | khulta hai, data bharta hai |
| Score explorer | 6 sliders, hilane par ranking badalti hai |
| Gene search | chalti hai |
| Chatbot | sawal ka sahi jawab deta hai |
| Mobile (390px) | sidebar chhup jati hai, hamburger se drawer khulta hai |
| Write paths | naya link (id 94 mili), naya compound (id 103), evidence review + history |
| Connection indicator | backend chalte hue hara, band karte hi amber |
| Browser console | **0 errors** |

Test ke saare records baad mein delete kar diye — database wapas 93 links,
100 compounds, 3 history par hai.

---

## 5. Jo ab bhi baqi hai

**Backend par login nahi hai.** Yeh database ka masla nahi, shuru se hai,
lekin ab zyada ahem ho gaya hai kyunke data Supabase par hai. Jo bhi API ka
address jaanta ho woh:

- records approve/reject kar sakta hai
- imports chala sakta hai
- **poori database ka backup bana kar download kar sakta hai**

Site publicly share karne se pehle kam az kam write, review aur backup
endpoints ko login ke peeche karna chahiye. Review wali screen isi wajah se
website mein shamil nahi ki gayi.

Yeh agla kaam hai jo karna chahiye.

---

# Doosra round — 23 December, shaam

Teen cheezein mangi gayi thin: offline fallback khatam, connection ka popup,
aur login.

## 6. Offline snapshot khatam kiya

Pehle backend na milne par website apni andar rakhi hui copy se bhar jati
thi, upar ek warning ke saath. **Yeh ab bilkul nikal diya gaya.**

Wajah: aisa safha dekhne mein chalti hui site jaisa hi lagta hai, aur us par
likhe numbers parhe, likhe ya screenshot liye ja sakte hain jaise woh
database se aaye hon.

Ab backend na mile to:

- sirf "Database not connected" dikhta hai, aur kuch nahi
- sidebar ke dono counts (`100`, `85`) khali — `—` ho jate hain
- chatbot ka button chhup jata hai (woh bhi usi stored copy se jawab deta tha)
- har nav link dabane par wohi error rehta hai

Jo code is fallback ko chalata tha woh bhi hata diya gaya — `state.offline`,
`offlineBanner()`, aur chatbot ka `SNAPSHOT_GENES` wala fallback. Chhupa hua
dead code nahi chhora.

## 7. Connection ka status, aur uska popup

Sidebar ka status ab **button** hai. Dabane par panel khulta hai:

| | Connected | Not connected |
|---|---|---|
| Status | Connected | Not connected |
| Engine | PostgreSQL | PostgreSQL |
| Checked at | waqt | waqt |
| Endpoint | poora API address | poora API address |
| Genes loaded | 100 | — |
| Significant / Exploratory | 2 / 98 | — |

Connected par likha aata hai ke yeh rows isi request par database se aayin.
Not connected par: kuch dikhaya nahi ja raha, aur neeche asal error.

Escape ya bahar click karne se band. Mobile drawer mein bhi chalta hai.

## 8. Login

**Tareeqa:** email + password, apne backend mein. Google sign-in nahi —
us ke liye Google Cloud Console mein project, consent screen, aur localhost
plus Netlify dono ke redirect URLs register karne parte, jo demo ke waqt
tootne wali cheez hai.

**Accounts sirf admin banata hai** (`create_user.py`). Sign-up page nahi hai:
jo login kar sakta hai woh records approve kar sakta hai, to khula sign-up
yeh ikhtiyar har kisi ko de deta.

**Bina login ke sab kuch parha ja sakta hai** — dashboard, ranking, scores,
chatbot. Sirf likhna band hai.

### Kaise bana

- `users` table: email, bcrypt hash, role, active flag. Password kahin
  mehfooz nahi hota, sirf hash — aur hash se password wapas nahi nikalta
- Token JWT se sign hota hai, 12 ghante chalta hai
- Har protected route signature **aur** database dono check karta hai, taake
  band kiya gaya account purane token se bhi andar na aa sake
- Token `sessionStorage` mein — tab band, token khatam. Lab ke computer par
  chhoot jane ka khatra kam
- Ghalat email aur ghalat password ka jawab ek jaisa hai, aur waqt bhi lagbhag
  barabar lagta hai (anjaan email par bhi ek hash check chalta hai), taake koi
  pata na laga sake ke kaun se email par account hai

### 20 routes ab login maangte hain

reviewer: evidence submit, research evidence review, gene–compound approve/
reject, naya compound.
admin: PubMed imports, protein imports aur setup, backup banana, backups ki
list aur download.

### Test

| Kaun | Write route | Admin route |
|---|---|---|
| Koi token nahi | 401 | 401 |
| Viewer | 403 | 403 |
| Reviewer | chalta hai | 403 |
| Admin | chalta hai | chalta hai |

Kisi aur chabi se bana token: 401. Kharab token: 401. Parhne wale saat
routes: sab ke liye 200. Browser mein poora chakkar bhi chala — sign in,
form bhara, record #98 pending bana, sign out ke baad parhna phir bhi khula.

## 9. Conversion ke 8 chhupe hue bugs — pakre aur theek kiye

Login lagate waqt submit form ne 500 diya. Wajah SQLite se PostgreSQL ki
conversion ka ek bacha hua hissa tha:

```python
publication_conditions.append("""
    (pubmed_id IS NOT NULL AND LOWER(TRIM(pubmed_id)) = LOWER(?))
""")
```

Yeh SQL ka **tukra** hai jo baad mein jor kar poori query banti hai. Mera
converter sirf un strings ko dekhta tha jinmein SELECT, WHERE, FROM jaise
bare keywords hon — is tukray mein woh nahi thay, to yeh chhoot gaya.

Phir poore backend mein har string ko tokenizer se scan kiya. **Aath aise
tukray** nikle, teen files mein:

| File | Kitne |
|---|---|
| `gene_compound_manager.py` | 4 |
| `evidence_review.py` | 2 |
| `review_history.py` | 2 |

Sab theek. Aur yeh raste ab endpoint test mein shamil kar diye hain
(filtered history, review-status filters) taake aage se pakre jayen.

Pehla test suite inhein is liye nahi pakar saka ke woh har endpoint ko bina
parameters ke bulata tha — yeh tukray sirf tab jurte hain jab filter diya
jaye.

## 10. Ek aur proxy bug

Login ke baad bhi submit "Please sign in" keh raha tha. `frontend/server.js`
backend tak sirf `Accept` aur `Content-Type` bhejta tha — `Authorization`
header raste mein hi gir jata tha, to backend ko har request bina token ke
milti thi. Theek kar diya.
