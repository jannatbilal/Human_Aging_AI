# Login — setup aur istemal

Ab website par login hai. Parhna sab ke liye khula hai; likhna (evidence
submit karna, records approve/reject karna, imports, backups) sirf account
walon ke liye.

---

## Ek baar ka setup

### 1. Packages

```powershell
cd D:\Human_Aging_AI\backend
pip install -r requirements.txt
```

Do nayi cheezein install hongi: `bcrypt` (password hash karta hai) aur
`PyJWT` (session token sign karta hai).

### 2. AUTH_SECRET set karein

Yeh woh chabi hai jisse tokens sign hote hain. Lambi aur random honi chahiye.
Bana lein:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Jo line aaye use set karein:

```powershell
$env:AUTH_SECRET = "jo-line-aayi-woh"
```

Hamesha ke liye:

```powershell
setx AUTH_SECRET "jo-line-aayi-woh"
```

> **Agar `AUTH_SECRET` set na ho** to backend chal to jayega, lekin login
> band rehta hai aur har protected route mana kar deta hai. Yeh jaan boojh kar
> aisa hai: aisa system jo chup chaap check karna chhor de, us se behtar hai
> jo saaf keh de ke band hai.
>
> Yeh chabi badal dein to sab log foran logout ho jate hain. Zarurat pare to
> yahi tareeqa hai.

### 3. Tables banayein (agar pehle nahi banayin)

`schema.sql` mein ab `users` table bhi hai:

```powershell
python -c "import os,psycopg; c=psycopg.connect(os.environ['DATABASE_URL']); c.execute(open('schema.sql').read()); c.commit(); print('ok')"
```

Dobara chalane se kuch kharab nahi hota.

### 4. Apna account banayein

```powershell
python create_user.py
```

Yeh email, naam, role aur password poochhega. Password **type karte waqt
nazar nahi aata** aur command mein likha nahi jata, is liye terminal ki
history mein mehfooz nahi hota.

Apne liye **admin** chunein.

---

## Teen roles

| Role | Kya kar sakta hai |
|---|---|
| `viewer` | sirf parhna — yani utna hi jitna bina login ke |
| `reviewer` | evidence submit karna, records approve/reject karna |
| `admin` | sab kuch, plus imports, backups aur accounts |

Role badalna ho to `create_user.py` usi email ke saath dobara chalayein — woh
update karne ki ijazat maang leta hai.

---

## Researchers ke accounts

Har researcher ke liye `create_user.py` chalayein aur `reviewer` dein.

**Sign-up page nahi hai, aur jaan boojh kar nahi hai.** Jo bhi login kar
sakta hai woh research records approve kar sakta hai. Agar koi bhi khud
account bana leta, to yeh ikhtiyar har us shakhs ko mil jata jisko site ka
address mil jaye.

---

## Kya khula hai, kya band

**Bina login ke khula:**
dashboard, gene ranking, gene detail, scores, prioritization, score
explorer, protein aur compound pages, chatbot, related work, limitations.

Mam ne chatbot isi liye manga tha — jis ke paas permission na ho woh aa kar
sawal pooch sake. Woh waise hi chalta hai.

**Login chahiye (reviewer):**
evidence submit karna, research evidence review karna, gene–compound records
approve/reject karna, naya compound add karna.

**Login chahiye (admin):**
PubMed imports, protein imports aur setup, database backup banana, backups ki
list aur download.

---

## Kaam kaise karta hai

1. Aap email aur password bhejte hain `/auth/login` par
2. Backend password ko **bcrypt** se check karta hai. Database mein password
   nahi hota, sirf hash hota hai — aur hash se password wapas nahi nikala ja
   sakta
3. Sahi ho to ek **signed token** milta hai, 12 ghante ke liye
4. Browser har likhne wali request ke saath woh token bhejta hai
5. Backend har bar signature check karta hai, **aur** database mein dekhta hai
   ke account abhi bhi active hai

Token **sessionStorage** mein rehta hai — tab band karte hi khatam. Lab ya
shared computer par chhoot jaye to kaam nahi karta.

Logout ka matlab hai browser token phenk deta hai. Token khud mein mukammal
hai, is liye server par mitane ko kuch hota hi nahi.

---

## Ahem baat: button chhupana security nahi hai

Website un buttons ko chhupa deti hai jo aap ka role nahi chala sakta. **Yeh
sirf shaistagi hai, hifazat nahi.** Asal rokawat backend mein hai — har
protected route token dobara check karta hai. Koi seedha API par request
bheje to bhi:

| Kaun | Jawab |
|---|---|
| Koi token nahi | `401` — sign in karein |
| Viewer | `403` — ijazat nahi |
| Reviewer, admin wale route par | `403` |
| Kisi aur chabi se bana token | `401` |

Yeh sab test kiya gaya hai.

---

## Masle

**`Sign-in unavailable` sidebar mein**
`AUTH_SECRET` set nahi hai. Qadam 2 dobara karein aur backend restart karein.

**`Email or password is incorrect` jabke sahi hai**
Password reset karne ke liye `create_user.py` usi email se chalayein.
Yeh message har nakami par ek jaisa aata hai — ghalat email, ghalat password,
ya band account. Jaan boojh kar, warna koi pata laga sakta ke kaun se email
par account hai.

**`Your session has expired`**
12 ghante guzar gaye. Dobara sign in karein.

**Login to ho jata hai lekin submit par phir "sign in" kehta hai**
Frontend ka `server.js` purana hai. Naye wale mein `Authorization` header
forward hota hai — iske baghair backend ko token milta hi nahi.
