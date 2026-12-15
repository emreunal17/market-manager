#!/usr/bin/env python3
"""Market Manager · oyun sunucusu (v2.2)

Yalnızca Python standart kütüphanesi kullanır (ek kurulum yok).
- Oyunu (index.html) sunar
- Hesap: kayıt / giriş / çıkış (PBKDF2 parola özeti, rastgele oturum anahtarı)
  v2.6: e-posta + parola ile kayıt, Google ile giriş (GOOGLE_CLIENT_ID), oyuncu profili (/api/profile)
- Bulut kaydı: sürüm numaralı (rev) kayıt, iki cihaz çakışmasında 409 döner
- Liderlik tablosu: kayıttan hesaplanan şirket değeri
- Elmas cüzdanı, ödüllü reklam ve satın almalar: economy.py
- KVKK: verimi indir (/api/account/export), hesabı sil (/api/account/delete, /hesap-sil),
  gizlilik ve kullanım şartları sayfaları, kişisel veri içermeyen istemci hata kaydı (/api/clientlog)

Çalıştırma:  python server.py            (varsayılan http://127.0.0.1:8765)
             python server.py --host 0.0.0.0 --port 8080
             python server.py --payments sandbox   (TEST ödeme sayfası; gerçek para alınmaz)
             python server.py --store-sandbox      (TEST Google Play/App Store satın alması; gerçek para alınmaz)
Ortam değişkenleri: PORT, UCHARF_STATE_DIR (veritabanı klasörü), UCHARF_PAYMENTS (off|sandbox|iyzico)
  Test hesabı: UCHARF_TEST_USER + UCHARF_TEST_PASS → her açılışta bu hesap hazırlanır, oturumu güncellemelerde düşmez.
  Google ile giriş: GOOGLE_CLIENT_ID (Google Cloud → OAuth istemci kimliği, Web uygulaması); boşsa düğme gizlenir.
             --google-sandbox / UCHARF_GOOGLE_SANDBOX=1: TEST Google girişi ("test:e-posta"), yayında kullanmayın.
  iyzico için: IYZICO_API_KEY, IYZICO_SECRET_KEY, IYZICO_MODE (live|boş=sandbox), UCHARF_PUBLIC_URL (https://…)
"""
import argparse
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from threading import RLock
from time import time
from urllib.parse import urlsplit, parse_qs, urlencode
from urllib.request import urlopen
from html import escape

from economy import Economy, EcoError, SANDBOX_PAGE
import appstores
import metrics

ROOT = Path(__file__).resolve().parent
STATIC = {"/": ("index.html", "text/html; charset=utf-8"),
          "/index.html": ("index.html", "text/html; charset=utf-8"),
          "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
          "/sw.js": ("sw.js", "text/javascript; charset=utf-8"),
          "/icons/icon-192.png": ("icons/icon-192.png", "image/png"),
          "/icons/icon-512.png": ("icons/icon-512.png", "image/png"),
          "/icons/maskable-512.png": ("icons/maskable-512.png", "image/png"),
          "/icons/apple-touch-icon.png": ("icons/apple-touch-icon.png", "image/png"),
          "/icons/logo.webp": ("icons/logo.webp", "image/webp"),
          "/fonts/inter-latin.woff2": ("fonts/inter-latin.woff2", "font/woff2"),
          "/fonts/inter-latin-ext.woff2": ("fonts/inter-latin-ext.woff2", "font/woff2"),
          "/fonts/nunito-latin.woff2": ("fonts/nunito-latin.woff2", "font/woff2"),
          "/fonts/nunito-latin-ext.woff2": ("fonts/nunito-latin-ext.woff2", "font/woff2"),
          "/gizlilik": ("yasal/gizlilik.html", "text/html; charset=utf-8"),
          "/kosullar": ("yasal/kosullar.html", "text/html; charset=utf-8"),
          "/hesap-sil": ("yasal/hesap-sil.html", "text/html; charset=utf-8")}
# v2.63: hazır market logoları (logos/m01–m20.webp)
# v2.63: resimli oyun simgeleri (icons/ui/*.webp)
STATIC.update({f"/icons/ui/{n}.webp": (f"icons/ui/{n}.webp", "image/webp") for n in
               ("magaza", "kasa", "araba", "sandik", "depo", "kamyon", "calisan", "musteri",
                "cuzdan", "grafik", "indirim", "megafon", "raf", "buyut", "ayar", "gorev",
                "sepet", "tamir", "buyume", "vip", "madalya", "takvim", "kupa", "harita", "rota", "anlasma", "kalkan", "analiz", "hediye", "sezon", "taze", "podyum", "zil", "strateji", "insaat",
                "kurugida", "kahvalti", "sarkuteri", "icecek", "temizlik", "aktuel", "kredi", "kmh", "belge", "halkaarz", "sirket", "anahtar", "rakip", "fiyatsavasi", "pazarpayi", "tedarik", "ozelmarka", "bolgemudur", "proje", "lojistik", "genisleme", "ilan", "memnun", "stokuyari", "ramazan", "okul", "yilbasi", "elmas", "enerji", "palet",
                "tile_temizlik", "tile_aktuel", "tile_tekel", "tile_temel", "tile_sut", "tile_et", "tile_icecek",
                "boss_TAM", "boss_KAR", "boss_DEM", "boss_BRK", "boss_loc", "bossf_TAM", "bossf_KAR", "bossf_DEM", "bossf_BRK", "bossf_loc",
                "fx_kasa", "fx_firin", "fx_tekel", "fx_sans", "fxi_kasa", "fxi_firin", "fxi_tekel", "fxi_sans", "para", "sikke", "hero_genel", "fx_raf", "fx_sut", "fx_et", "fx_manav", "fx_icdol", "fx_dondurucu", "fx_unlu", "fx_hazir", "fx_ofis", "fx_kamera", "fx_klima", "fxi_raf", "fxi_sut", "fxi_et", "fxi_manav", "fxi_icdol", "hero_ekipman", "auth_hero", "auth_market", "auth_bulut", "auth_cihaz", "auth_lig", "auth_elmas", "ach_c10", "ach_tut", "ach_s2", "ach_s5", "ach_s10", "ach_s25", "ach_s50", "ach_s100", "ach_p3", "ach_p10", "ach_p40", "ach_p81", "ach_dep1", "ach_dep7", "ach_lvl5", "ach_c100", "ach_y1", "ach_neg4", "ach_pl1", "ach_pl3", "ach_ss1", "ach_ss3", "ach_ss10", "ach_war1", "ach_war5", "ach_acq1", "ach_mgr1", "ach_mgr5", "ach_mgr10", "ach_lead1", "hiz", "egitim", "yatirimci", "sahis", "ltd", "anonim")})
STATIC.update({f"/logos/m{i:02d}.webp": (f"logos/m{i:02d}.webp", "image/webp") for i in range(1, 21)})
# Oyunun eski adresi (Market Menajer) → yeni adres. /api/health hariç her istek kalıcı olarak yönlendirilir.
OLD_HOSTS = {"market-menajer.onrender.com"}
NEW_ORIGIN = os.environ.get("UCHARF_NEW_ORIGIN", "https://market-manager-62ql.onrender.com").rstrip("/")
MAX_BODY = 2_000_000                       # kayıt boyutu üst sınırı (bayt)
USER_RE = re.compile(r"^[A-Za-z0-9ÇĞİÖŞÜçğıöşü_.\-]{3,20}$")
PW_MIN, PW_MAX = 6, 128
TOKEN_TTL = 60 * 60 * 24 * 30              # 30 gün
PBKDF2_ITER = 200_000
SAVE_VERSIONS = {1, 2, 3}                  # istemcinin kabul edilen kayıt sürümleri
VERSION = "2.66.0"
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]+\.[^@\s]{2,}$")
AVATARS = 24                               # istemcideki AVATARS listesinin uzunluğu
CLIENTLOG_MAX = 1_000_000                  # istemci hata kaydı dosyası üst sınırı (bayt), aşınca .1'e döner


class Limiter:
    """IP başına basit pencere sınırlayıcı (kaba kuvvet / spam koruması)."""
    def __init__(self, limit, window):
        self.limit, self.window, self.hits, self.lock = limit, window, {}, RLock()

    def allow(self, key):
        now = time()
        with self.lock:
            hits = [t for t in self.hits.get(key, []) if now - t < self.window]
            if len(hits) >= self.limit:
                self.hits[key] = hits
                return False
            hits.append(now)
            self.hits[key] = hits
            return True


class Store:
    def __init__(self, path):
        self.lock = RLock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, name TEXT UNIQUE COLLATE NOCASE NOT NULL,
            salt BLOB NOT NULL, hash BLOB NOT NULL, created REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(
            token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS saves(
            user_id INTEGER PRIMARY KEY, data TEXT NOT NULL, rev INTEGER NOT NULL, updated REAL NOT NULL,
            brand TEXT, color TEXT, stores INTEGER, provinces INTEGER, worth REAL, day INTEGER, ranked INTEGER);
        """)
        cols = {r[1] for r in self.db.execute("PRAGMA table_info(users)")}
        for c, t in (("email", "TEXT"), ("google_sub", "TEXT"), ("profile", "TEXT"), ("pwset", "INTEGER NOT NULL DEFAULT 1")):
            if c not in cols:
                self.db.execute(f"ALTER TABLE users ADD COLUMN {c} {t}")
        self.db.executescript("""
        CREATE UNIQUE INDEX IF NOT EXISTS users_email ON users(email) WHERE email IS NOT NULL;
        CREATE UNIQUE INDEX IF NOT EXISTS users_gsub ON users(google_sub) WHERE google_sub IS NOT NULL;
        CREATE TABLE IF NOT EXISTS league(
            week TEXT NOT NULL, user_id INTEGER NOT NULL, w0 REAL NOT NULL, w REAL NOT NULL, updated REAL NOT NULL,
            PRIMARY KEY(week, user_id));""")
        self.db.executescript(metrics.SCHEMA)   # v2.50: anonim ölçüm
        self.db.commit()
        self.tester = None                  # (uid, name, anahtar): yeniden başlatmalarda silinmeyen test hesabı

    # ---- test hesabı (v2.18)
    def ensure_tester(self, name, pw):
        """UCHARF_TEST_USER / UCHARF_TEST_PASS ile tanımlanan hesabı her açılışta hazırlar (yoksa açar,
        varsa parolasını ortam değişkenindeki parolayla eşitler). Bu hesabın oturum anahtarı veritabanına değil
        parolaya bağlı imzaya dayanır; böylece ücretsiz planda veritabanı sıfırlansa bile oturum açık kalır."""
        salt = secrets.token_bytes(16)
        h = self._hash(pw, salt)
        prof = json.dumps({"avatar": 0, "city": 34})
        with self.lock:
            row = self.db.execute("SELECT id FROM users WHERE name=?", (name,)).fetchone()
            if row:
                uid = row["id"]
                self.db.execute("UPDATE users SET salt=?,hash=?,pwset=1,profile=COALESCE(profile,?) WHERE id=?",
                                (salt, h, prof, uid))
            else:
                uid = self.db.execute("INSERT INTO users(name,salt,hash,created,profile,pwset) VALUES(?,?,?,?,?,1)",
                                      (name, salt, h, time(), prof)).lastrowid
            self.db.commit()
        key = hashlib.sha256(("mm-test-session|" + name + "|" + pw).encode("utf-8")).digest()
        self.tester = (uid, name, key)
        return uid

    def _tester_token(self):
        return "t1." + hmac.new(self.tester[2], self.tester[1].encode("utf-8"), hashlib.sha256).hexdigest()

    # ---- hesap
    @staticmethod
    def _hash(pw, salt):
        return hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, PBKDF2_ITER)

    def register(self, name, pw, email=None, google_sub=None):
        """Yeni hesap. pw None ise (Google) parola yoktur. name None ise geçici 'oyuncuNNNNN' verilir;
        oyuncu adını profil adımında seçer."""
        salt = secrets.token_bytes(16)
        h = self._hash(pw if pw is not None else secrets.token_hex(16), salt)
        with self.lock:
            for _ in range(20):
                nm = name or "oyuncu%05d" % secrets.randbelow(100000)
                try:
                    cur = self.db.execute(
                        "INSERT INTO users(name,salt,hash,created,email,google_sub,pwset) VALUES(?,?,?,?,?,?,?)",
                        (nm, salt, h, time(), email, google_sub, int(pw is not None)))
                    self.db.commit()
                    return cur.lastrowid
                except sqlite3.IntegrityError:
                    if name or (email and self.db.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone()):
                        return None
            return None

    def login(self, ident, pw):
        """ident: kullanıcı adı ya da e-posta."""
        col = "email" if "@" in ident else "name"
        with self.lock:
            row = self.db.execute(f"SELECT id,salt,hash,pwset FROM users WHERE {col}=?",
                                  (ident.lower() if col == "email" else ident,)).fetchone()
        if not row or not row["pwset"]:
            self._hash(pw, b"\0" * 16)          # zamanlama farkını azalt
            return None
        return row["id"] if hmac.compare_digest(self._hash(pw, row["salt"]), row["hash"]) else None

    def google_user(self, sub, email, accept):
        """Google hesabına bağlı kullanıcıyı bulur; yoksa aynı e-postalı hesaba bağlar ya da (şartlar kabul
        edildiyse) yeni hesap açar. Dönüş: (uid, yeni_mi) ya da (None, hata)."""
        with self.lock:
            row = self.db.execute("SELECT id FROM users WHERE google_sub=?", (sub,)).fetchone()
            if row:
                return row["id"], False
            row = email and self.db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
            if row:
                self.db.execute("UPDATE users SET google_sub=? WHERE id=?", (sub, row["id"]))
                self.db.commit()
                return row["id"], False
        if not accept:
            return None, "accept"
        uid = self.register(None, None, email, sub)
        return (uid, True) if uid else (None, "fail")

    def account(self, uid):
        with self.lock:
            u = self.db.execute("SELECT name,email,google_sub,profile,pwset FROM users WHERE id=?", (uid,)).fetchone()
        prof = json.loads(u["profile"]) if u["profile"] else None
        return {"name": u["name"], "email": u["email"], "google": bool(u["google_sub"]), "password": bool(u["pwset"]),
                "profile": prof, "needProfile": prof is None}

    def set_profile(self, uid, name, avatar, city):
        prof = {"avatar": avatar, "city": city}
        with self.lock:
            try:
                self.db.execute("UPDATE users SET name=?,profile=? WHERE id=?",
                                (name, json.dumps(prof, ensure_ascii=False), uid))
                self.db.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def new_session(self, uid):
        if self.tester and uid == self.tester[0]:
            return self._tester_token()
        token = secrets.token_urlsafe(32)
        with self.lock:
            self.db.execute("DELETE FROM sessions WHERE expires<?", (time(),))
            self.db.execute("INSERT INTO sessions VALUES(?,?,?)",
                            (hashlib.sha256(token.encode()).hexdigest(), uid, time() + TOKEN_TTL))
            self.db.commit()
        return token

    def user_for(self, token):
        if not token:
            return None
        if token.startswith("t1."):
            if not self.tester or not hmac.compare_digest(token, self._tester_token()):
                return None
            with self.lock:
                return self.db.execute("SELECT id,name,pwset FROM users WHERE id=?", (self.tester[0],)).fetchone()
        with self.lock:
            return self.db.execute(
                "SELECT u.id,u.name,u.pwset FROM sessions s JOIN users u ON u.id=s.user_id "
                "WHERE s.token_hash=? AND s.expires>?",
                (hashlib.sha256(token.encode()).hexdigest(), time())).fetchone()

    def logout(self, token):
        with self.lock:
            self.db.execute("DELETE FROM sessions WHERE token_hash=?", (hashlib.sha256(token.encode()).hexdigest(),))
            self.db.commit()

    # ---- kayıt
    def get_save(self, uid):
        with self.lock:
            return self.db.execute("SELECT data,rev,updated,day,stores FROM saves WHERE user_id=?", (uid,)).fetchone()

    def put_save(self, uid, data, summary, base_rev, force):
        with self.lock:
            row = self.db.execute("SELECT rev,day,stores,updated FROM saves WHERE user_id=?", (uid,)).fetchone()
            cur_rev = row["rev"] if row else 0
            if row and not force and base_rev != cur_rev:
                return False, dict(rev=cur_rev, day=row["day"], stores=row["stores"], updated=row["updated"])
            rev = cur_rev + 1
            self.db.execute(
                "INSERT INTO saves(user_id,data,rev,updated,brand,color,stores,provinces,worth,day,ranked) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET "
                "data=excluded.data,rev=excluded.rev,updated=excluded.updated,brand=excluded.brand,"
                "color=excluded.color,stores=excluded.stores,provinces=excluded.provinces,"
                "worth=excluded.worth,day=excluded.day,ranked=excluded.ranked",
                (uid, data, rev, time(), summary["brand"], summary["color"], summary["stores"],
                 summary["provinces"], summary["worth"], summary["day"], summary["ranked"]))
            if summary["ranked"]:   # v2.26: haftalık lig — haftanın ilk kaydındaki değer başlangıçtır
                self.db.execute("INSERT INTO league(week,user_id,w0,w,updated) VALUES(?,?,?,?,?) "
                                "ON CONFLICT(week,user_id) DO UPDATE SET w=excluded.w,updated=excluded.updated",
                                (league_week(), uid, summary["worth"], summary["worth"], time()))
            self.db.commit()
            return True, dict(rev=rev)

    # ---- KVKK (v2.0)
    def export_account(self, uid):
        with self.lock:
            u = self.db.execute("SELECT name,created,email,google_sub,profile FROM users WHERE id=?", (uid,)).fetchone()
            s = self.db.execute("SELECT data,rev,updated FROM saves WHERE user_id=?", (uid,)).fetchone()
        return {"account": {"name": u["name"], "created": u["created"], "email": u["email"],
                            "google_linked": bool(u["google_sub"]),
                            "profile": json.loads(u["profile"]) if u["profile"] else None},
                "cloud_save": ({"rev": s["rev"], "updated": s["updated"], "data": json.loads(s["data"])} if s else None)}

    def delete_account(self, uid, eco):
        """Hesabı ve ona bağlı tüm verileri tek işlemde siler (oturumlar dahil)."""
        with self.lock, self.db:
            eco.delete_user(uid)
            self.db.execute("DELETE FROM sessions WHERE user_id=?", (uid,))
            self.db.execute("DELETE FROM saves WHERE user_id=?", (uid,))
            self.db.execute("DELETE FROM users WHERE id=?", (uid,))

    # ---- haftalık lig (v2.26)
    def _league_rows(self, week, tier):
        rows = self.db.execute(
            "SELECT l.user_id,l.w0,l.w,u.name,u.profile,s.brand,s.color FROM league l JOIN users u ON u.id=l.user_id "
            "LEFT JOIN saves s ON s.user_id=l.user_id WHERE l.week=?", (week,)).fetchall()
        out = [dict(r) for r in rows if league_tier(r["w0"]) == tier]
        for d in out:
            d["growth"] = d["w"] - d["w0"]
            prof = json.loads(d.pop("profile") or "null") or {}
            d["avatar"] = prof.get("avatar", 0)
        out.sort(key=lambda d: -d["growth"])
        return out

    def league(self, uid, claimed_fn):
        wk, prev = league_week(), league_week(-1)
        with self.lock:
            me = self.db.execute("SELECT w0 FROM league WHERE week=? AND user_id=?", (wk, uid)).fetchone()
            tier = league_tier(me["w0"]) if me else 0
            rows = self._league_rows(wk, tier)
            rank = next((i + 1 for i, d in enumerate(rows) if d["user_id"] == uid), None)
            last = None
            pm = self.db.execute("SELECT w0 FROM league WHERE week=? AND user_id=?", (prev, uid)).fetchone()
            if pm:
                pr = self._league_rows(prev, league_tier(pm["w0"]))
                r = next((i + 1 for i, d in enumerate(pr) if d["user_id"] == uid), None)
                g = next((d["growth"] for d in pr if d["user_id"] == uid), 0)
                last = {"week": prev, "tier": league_tier(pm["w0"]), "rank": r, "of": len(pr),
                        "gems": league_reward(r, g), "claimed": claimed_fn(uid, "league:" + prev)}
        now = datetime.now(TR)
        nxt = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=7)
        pub = [{k: d[k] for k in ("name", "brand", "color", "avatar", "growth", "w")} | {"me": d["user_id"] == uid}
               for d in rows[:20]]
        return {"week": wk, "tier": tier, "tiers": LEAGUE_TIERS, "rows": pub, "rank": rank, "of": len(rows),
                "joined": bool(me), "ends_in": int((nxt - now).total_seconds()), "rewards": LEAGUE_REWARDS, "last": last}

    def leaderboard(self, limit=25):
        with self.lock:
            rows = self.db.execute(
                "SELECT u.name,u.profile,s.brand,s.color,s.stores,s.provinces,s.worth,s.day FROM saves s "
                "JOIN users u ON u.id=s.user_id WHERE s.ranked=1 ORDER BY s.worth DESC LIMIT ?", (limit,)).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            prof = json.loads(d.pop("profile") or "null") or {}
            d["avatar"] = prof.get("avatar", 0)
            out.append(d)
        return out


def verify_google(cred, client_id, sandbox, transport=None):
    """Google kimlik jetonunu (ID token) Google'a sordurup doğrular. Dönüş {"sub","email"} ya da None.
    TEST modunda "test:ad@ornek.com" biçimi kabul edilir."""
    if not isinstance(cred, str) or not (10 <= len(cred) <= 4096 or cred.startswith("test:")):
        return None
    if sandbox and cred.startswith("test:"):
        email = cred[5:].strip().lower()
        return {"sub": "test-" + email, "email": email} if EMAIL_RE.fullmatch(email) else None
    if not client_id:
        return None
    url = "https://oauth2.googleapis.com/tokeninfo?" + urlencode({"id_token": cred})
    try:
        if transport:
            info = transport(url)
        else:
            with urlopen(url, timeout=8) as r:
                info = json.loads(r.read(65536))
    except (OSError, ValueError):
        return None
    if (info.get("aud") != client_id or info.get("iss") not in ("accounts.google.com", "https://accounts.google.com")
            or float(info.get("exp", 0)) < time() or str(info.get("email_verified")).lower() != "true"
            or not info.get("sub")):
        return None
    return {"sub": str(info["sub"]), "email": str(info.get("email", "")).lower() or None}


TR = timezone(timedelta(hours=3))
LEAGUE_TIERS = [["Mahalle Ligi", 0], ["Şehir Ligi", 25e6], ["Bölge Ligi", 250e6], ["Ülke Ligi", 2.5e9]]
LEAGUE_REWARDS = [[1, 30], [2, 20], [3, 12], [10, 6]]   # sıra ≤ n → elmas; büyüyen herkes en az 2


def league_week(offset=0):
    d = datetime.now(TR) + timedelta(weeks=offset)
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def league_tier(w0):
    t = 0
    for i, (_, lo) in enumerate(LEAGUE_TIERS):
        if w0 >= lo:
            t = i
    return t


def league_reward(rank, growth):
    if not rank or growth <= 0:
        return 0
    for n, g in LEAGUE_REWARDS:
        if rank <= n:
            return g
    return 2


def summarize(save):
    """Kayıttan liderlik özetini çıkarır; tutarsız kayıtları sıralamaya almaz.
    Not: kayıt istemcide üretilir, bu yüzden bu kontrol yalnızca kaba bir hile filtresidir."""
    G = save.get("G") if isinstance(save, dict) else None
    if not isinstance(G, dict) or G.get("v") not in SAVE_VERSIONS:
        raise ValueError("Geçersiz kayıt biçimi")
    stores = G.get("stores") or []
    if not isinstance(stores, list):
        raise ValueError("Geçersiz kayıt biçimi")
    brand = " ".join(str(G.get("brand", "")).split())[:16]   # v2.4: 2–16 karakter
    color = str(G.get("color", "#888"))
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        color = "#888888"
    def num(v, default=0.0):
        return float(v) if isinstance(v, (int, float)) and v == v else default
    cash, debt, infl, day = num(G.get("cash")), num(G.get("debt")), num(G.get("infl"), 1.0), int(num(G.get("day")))
    provinces = len({s.get("p") for s in stores if isinstance(s, dict)})
    worth = cash - debt + len(stores) * 1.5e6 * infl
    ranked = int(0 <= day <= 36500 and len(stores) <= 3000 and abs(cash) < 1e13 and 0.5 <= infl < 1e4
                 and not G.get("over"))
    return dict(brand=brand, color=color, stores=len(stores), provinces=provinces,
                worth=round(worth), day=day, ranked=ranked)


class Handler(BaseHTTPRequestHandler):
    server_version = "MarketManager/" + VERSION

    # ---- yardımcılar
    def _ip(self):
        return self.client_address[0]

    def _send(self, code, obj=None, ctype="application/json; charset=utf-8", body=None):
        if body is None:
            body = json.dumps(obj if obj is not None else {}, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _err(self, code, msg):
        self._send(code, {"error": msg})

    def _json(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_BODY:
            raise ValueError("Gövde boyutu geçersiz")
        return json.loads(self.rfile.read(n).decode("utf-8"))

    def _token(self):
        h = self.headers.get("Authorization", "")
        return h[7:].strip() if h.startswith("Bearer ") else ""

    def _user(self):
        u = self.server.store.user_for(self._token())
        if not u:
            self._err(401, "Oturum geçersiz, tekrar giriş yapın.")
        return u

    def log_message(self, fmt, *args):     # parola/anahtar içermeyen kısa log
        print("%s %s" % (self._ip(), fmt % args))

    def _moved(self, code):
        """Eski alan adından gelen isteği yeni adrese yönlendirir; yönlendirdiyse True."""
        host = (self.headers.get("Host") or "").split(":")[0].strip().lower()
        if host not in OLD_HOSTS or urlsplit(self.path).path == "/api/health":
            return False
        self.send_response(code)
        self.send_header("Location", NEW_ORIGIN + self.path)
        self.send_header("Content-Length", "0")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        return True

    # ---- yönlendirme
    def do_GET(self):
        if self._moved(301):
            return
        path = urlsplit(self.path).path
        if path in STATIC:
            fname, ctype = STATIC[path]
            return self._send(200, ctype=ctype, body=(ROOT / fname).read_bytes())
        if path == "/.well-known/assetlinks.json":
            # Play Store (TWA) için alan adı doğrulaması: mobil/assetlinks.json varsa sunulur
            f = ROOT / "mobil" / "assetlinks.json"
            if f.is_file():
                return self._send(200, ctype="application/json", body=f.read_bytes())
        if path == "/olcum":
            return self._send(200, ctype="text/html; charset=utf-8", body=metrics.PAGE.encode("utf-8"))
        if path == "/api/metrics/report":
            if not self.server.admin_key:
                return self._err(404, "Ölçüm raporu kapalı: sunucuda UCHARF_ADMIN_KEY ayarlı değil.")
            if not self.server.admin_limit.allow(self._ip()):
                return self._err(429, "Çok fazla deneme. Biraz sonra tekrar dene.")
            if not metrics.key_ok(self.server.admin_key, self.headers.get("X-Admin-Key", "")):
                return self._err(403, "Anahtar yanlış.")
            st = self.server.store
            return self._send(200, {"report": metrics.report(st.db, st.lock), "persist": bool(getattr(self.server, "persist", False))})
        if path == "/api/health":
            return self._send(200, {"ok": True, "version": VERSION, "persist": bool(getattr(self.server, "persist", False))})
        if path == "/api/leaderboard":
            return self._send(200, {"rows": self.server.store.leaderboard()})
        if path == "/api/league":
            u = self._user()
            return u and self._send(200, self.server.store.league(u["id"], self.server.eco.has_ref))
        try:
            if path == "/api/wallet":
                u = self._user()
                return u and self._send(200, self.server.eco.wallet(u["id"]))
            if path == "/api/quests":
                u = self._user()
                return u and self._send(200, self.server.eco.quests(u["id"]))
            if path.startswith("/api/orders/"):
                u = self._user()
                return u and self._send(200, self.server.eco.order_status(u["id"], path[12:]))
            if path.startswith("/pay/sandbox/"):
                return self._sandbox_page(path[13:])
        except EcoError as e:
            return self._err(e.status, str(e))
        if path == "/api/config":
            return self._send(200, {"google": self.server.google_id, "google_test": self.server.google_sandbox,
                                    "avatars": AVATARS})
        if path in ("/api/me", "/api/profile"):
            u = self._user()
            return u and self._send(200, self.server.store.account(u["id"]))
        if path == "/api/account/export":
            u = self._user()
            if not u:
                return
            data = {"format": "ucharf-export-1", "exported": time(), **self.server.store.export_account(u["id"]),
                    **self.server.eco.export_user(u["id"])}
            body = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="ucharf-verilerim.json"')
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return self.wfile.write(body)
        if path == "/api/save":
            u = self._user()
            if not u:
                return
            row = self.server.store.get_save(u["id"])
            if not row:
                return self._send(200, {"save": None, "rev": 0})
            return self._send(200, {"save": json.loads(row["data"]), "rev": row["rev"],
                                    "updated": row["updated"], "day": row["day"], "stores": row["stores"]})
        self._err(404, "Bulunamadı")

    def _form(self):
        n = int(self.headers.get("Content-Length") or 0)
        require_n = 0 <= n <= 10_000
        return parse_qs(self.rfile.read(n).decode("utf-8", "replace")) if require_n else {}

    def _html(self, code, html):
        self._send(code, ctype="text/html; charset=utf-8", body=html.encode("utf-8"))

    def _sandbox_page(self, oid, note=""):
        o = self.server.eco.sandbox_order(oid)
        if o["status"] == "pending" and not o["expired"]:
            body = (f'{note}<form method="post"><button class="p" name="a" value="ok">✓ Test ödemesini onayla</button>'
                    f'<button name="a" value="no">İptal</button></form>')
        else:
            body = note or ("<p>✅ Ödeme tamamlandı. Bu sekmeyi kapatıp oyuna dönebilirsin.</p>" if o["status"] == "paid"
                            else "<p>Bu sipariş kapandı.</p>")
        self._html(200, SANDBOX_PAGE.format(name=escape(o["product"]), amount=escape(o["amount"]), body=body))

    def do_POST(self):
        if self._moved(308):
            return
        path = urlsplit(self.path).path
        eco = self.server.eco
        try:
            if path.startswith("/pay/sandbox/"):
                oid = path[13:]
                eco.sandbox_decide(oid, self._form().get("a", [""])[0] == "ok")
                return self._sandbox_page(oid)
            if path == "/payment/callback":
                ok = eco.iyzico_callback(self._form().get("token", [""])[0])
                return self._html(200, '<meta charset="utf-8"><p>' + ("✅ Ödeme doğrulandı, elmasların yüklendi." if ok else
                                  "Ödeme henüz doğrulanamadı.") + '</p><p>Bu sekmeyi kapatıp oyuna dönebilirsin.</p>')
        except EcoError as e:
            return self._err(e.status, str(e))
        try:
            body = self._json()
        except (ValueError, UnicodeDecodeError):
            return self._err(400, "Geçersiz istek")
        if not isinstance(body, dict):
            return self._err(400, "Geçersiz istek")
        st = self.server.store
        if path == "/api/clientlog":
            return self._clientlog(body)
        if path == "/api/metric":
            if not self.server.metric_limit.allow(self._ip()):
                return self._send(200, {"ok": False})
            return self._send(200, {"ok": metrics.put(st.db, st.lock, body.get("aid"), body.get("m"))})
        if path == "/api/account/delete":
            # oturum anahtarı veya kullanıcı adı ile; her durumda parola tekrar istenir
            if not self.server.login_limit.allow(self._ip()):
                return self._err(429, "Çok fazla deneme. 10 dakika sonra tekrar deneyin.")
            pw = str(body.get("password", ""))
            u = st.user_for(self._token()) if self._token() else None
            name = u["name"] if u else str(body.get("name", "")).strip()
            if u and not u["pwset"]:
                # Google ile açılmış (parolasız) hesap: oturum + kullanıcı adını yazarak onay
                if str(body.get("confirm", "")).strip().lower() != u["name"].lower():
                    return self._err(401, "Onay için oyuncu adını doğru yazın.")
                st.delete_account(u["id"], self.server.eco)
                return self._send(200, {"ok": True, "deleted": u["name"]})
            uid = st.login(name, pw) if name and PW_MIN <= len(pw) <= PW_MAX else None
            if uid is None or (u and uid != u["id"]):
                return self._err(401, "Kullanıcı adı / e-posta veya parola hatalı.")
            st.delete_account(uid, self.server.eco)
            return self._send(200, {"ok": True, "deleted": name})
        if path in ("/api/register", "/api/login") and "email" in body:
            # v2.6: e-posta + parola
            email, pw = str(body.get("email", "")).strip().lower(), str(body.get("password", ""))
            if len(email) > 254 or not EMAIL_RE.fullmatch(email):
                return self._err(400, "Geçerli bir e-posta adresi yazın.")
            if not (PW_MIN <= len(pw) <= PW_MAX):
                return self._err(400, f"Parola en az {PW_MIN} karakter olmalı.")
            if path == "/api/register":
                if body.get("accept") is not True:
                    return self._err(400, "Devam etmek için Kullanım Şartları'nı kabul etmelisiniz.")
                if not self.server.reg_limit.allow(self._ip()):
                    return self._err(429, "Çok fazla kayıt denemesi. Daha sonra tekrar deneyin.")
                uid = st.register(None, pw, email)
                if uid is None:
                    return self._err(409, "Bu e-posta ile zaten bir hesap var. Giriş yapmayı deneyin.")
            else:
                if not self.server.login_limit.allow(self._ip()):
                    return self._err(429, "Çok fazla giriş denemesi. 10 dakika sonra tekrar deneyin.")
                uid = st.login(email, pw)
                if uid is None:
                    return self._err(401, "E-posta veya parola hatalı.")
            return self._send(200, {"token": st.new_session(uid), **st.account(uid)})
        if path == "/api/auth/google":
            if not (self.server.google_id or self.server.google_sandbox):
                return self._err(503, "Google ile giriş bu sunucuda açık değil.")
            if not self.server.login_limit.allow(self._ip()):
                return self._err(429, "Çok fazla giriş denemesi. 10 dakika sonra tekrar deneyin.")
            g = verify_google(body.get("credential"), self.server.google_id, self.server.google_sandbox)
            if not g:
                return self._err(401, "Google girişi doğrulanamadı. Tekrar deneyin.")
            accept = body.get("accept") is True
            if accept and not self.server.reg_limit.allow(self._ip()):
                return self._err(429, "Çok fazla kayıt denemesi. Daha sonra tekrar deneyin.")
            uid, why = st.google_user(g["sub"], g["email"], accept)
            if uid is None:
                return self._err(400 if why == "accept" else 409,
                                 "Devam etmek için Kullanım Şartları'nı kabul etmelisiniz." if why == "accept"
                                 else "Hesap açılamadı.")
            return self._send(200, {"token": st.new_session(uid), "created": why, **st.account(uid)})
        if path == "/api/profile":
            u = self._user()
            if not u:
                return
            name = " ".join(str(body.get("name", "")).split())
            if not USER_RE.fullmatch(name):
                return self._err(400, "Oyuncu adı 3–20 karakter olmalı (harf, rakam, _ . -; boşluksuz).")
            av, city = body.get("avatar"), body.get("city")
            if not (isinstance(av, int) and 0 <= av < AVATARS):
                return self._err(400, "Geçersiz avatar.")
            if not (isinstance(city, int) and 1 <= city <= 81):
                return self._err(400, "Geçersiz şehir.")
            if not st.set_profile(u["id"], name, av, city):
                return self._err(409, "Bu oyuncu adı alınmış.")
            return self._send(200, st.account(u["id"]))
        if path in ("/api/register", "/api/login"):
            name, pw = str(body.get("name", "")).strip(), str(body.get("password", ""))
            if path == "/api/login" and "@" in name:
                if not self.server.login_limit.allow(self._ip()):
                    return self._err(429, "Çok fazla giriş denemesi. 10 dakika sonra tekrar deneyin.")
                uid = st.login(name, pw) if PW_MIN <= len(pw) <= PW_MAX else None
                if uid is None:
                    return self._err(401, "E-posta veya parola hatalı.")
                return self._send(200, {"token": st.new_session(uid), **st.account(uid)})
            if not USER_RE.fullmatch(name):
                return self._err(400, "Kullanıcı adı 3–20 karakter olmalı (harf, rakam, _ . -).")
            if not (PW_MIN <= len(pw) <= PW_MAX):
                return self._err(400, f"Parola en az {PW_MIN} karakter olmalı.")
            if path == "/api/register":
                if body.get("accept") is not True:
                    return self._err(400, "Devam etmek için Kullanım Şartları'nı kabul etmelisiniz.")
                if not self.server.reg_limit.allow(self._ip()):
                    return self._err(429, "Çok fazla kayıt denemesi. Daha sonra tekrar deneyin.")
                uid = st.register(name, pw)
                if uid is None:
                    return self._err(409, "Bu kullanıcı adı alınmış.")
            else:
                if not self.server.login_limit.allow(self._ip()):
                    return self._err(429, "Çok fazla giriş denemesi. 10 dakika sonra tekrar deneyin.")
                uid = st.login(name, pw)
                if uid is None:
                    return self._err(401, "Kullanıcı adı veya parola hatalı.")
            return self._send(200, {"token": st.new_session(uid), **st.account(uid)})
        if path == "/api/league/claim":
            u = self._user()
            if not u:
                return
            st = self.server.store
            L = st.league(u["id"], eco.has_ref)["last"]
            if not L or not L["gems"]:
                return self._err(409, "Geçen haftadan alınacak lig ödülü yok.")
            if not eco.grant(u["id"], L["gems"], "league", "league:" + L["week"]):
                return self._err(409, "Bu haftanın lig ödülü zaten alındı.")
            return self._send(200, {"gems": L["gems"], **eco.wallet(u["id"])})
        if path.startswith(("/api/cash/", "/api/wallet", "/api/gems", "/api/ads", "/api/orders", "/api/store/", "/api/quests/", "/api/pass/")):
            u = self._user()
            if not u:
                return
            try:
                if path == "/api/cash/claim":
                    return self._send(200, eco.cash_claim(u["id"]))
                if path == "/api/wallet/sync":
                    granted = eco.sync(u["id"], body.get("ach"))
                    return self._send(200, {"granted": granted, **eco.wallet(u["id"])})
                if path == "/api/gems/spend":
                    eco.spend(u["id"], str(body.get("item", "")))
                    return self._send(200, eco.wallet(u["id"]))
                if path == "/api/ads/start":
                    return self._send(200, eco.ad_start(u["id"]))
                if path == "/api/ads/claim":
                    eco.ad_claim(u["id"], body.get("ad"))
                    return self._send(200, eco.wallet(u["id"]))
                if path == "/api/quests/claim":
                    return self._send(200, {**eco.quest_claim(u["id"], body.get("i")), "wallet": eco.wallet(u["id"])})
                if path == "/api/pass/claim":
                    return self._send(200, {**eco.pass_claim(u["id"], body.get("tier"), str(body.get("track", ""))),
                                            "wallet": eco.wallet(u["id"])})
                if path == "/api/pass/buy":
                    eco.pass_buy_gems(u["id"])
                    return self._send(200, {**eco.quests(u["id"]), "wallet": eco.wallet(u["id"])})
                if path == "/api/store/verify":
                    if not self.server.order_limit.allow(self._ip()):
                        return self._err(429, "Çok fazla deneme. Biraz sonra tekrar dene.")
                    res = eco.store_verify(u["id"], str(body.get("platform", "")), str(body.get("product", "")),
                                           body.get("token"))
                    return self._send(200, {**res, **eco.wallet(u["id"])})
                if path == "/api/orders":
                    if not self.server.order_limit.allow(self._ip()):
                        return self._err(429, "Çok fazla sipariş denemesi. Biraz sonra tekrar dene.")
                    return self._send(200, eco.create_order(u["id"], str(body.get("product", "")), body.get("buyer"),
                                                            self._ip(), ""))
            except EcoError as e:
                return self._err(e.status, str(e))
            return self._err(404, "Bulunamadı")
        if path == "/api/logout":
            if self._token():
                st.logout(self._token())
            return self._send(200, {"ok": True})
        if path == "/api/save":
            u = self._user()
            if not u:
                return
            save = body.get("save")
            try:
                summary = summarize(save)
            except ValueError as e:
                return self._err(400, str(e))
            base_rev = body.get("rev") if isinstance(body.get("rev"), int) else -1
            ok, info = st.put_save(u["id"], json.dumps(save, ensure_ascii=False, separators=(",", ":")),
                                   summary, base_rev, bool(body.get("force")))
            return self._send(200 if ok else 409, info if ok else {"error": "conflict", **info})
        self._err(404, "Bulunamadı")


    def _clientlog(self, body):
        """İstemci JavaScript hataları. Kişisel veri tutulmaz (IP, kullanıcı adı, kayıt yok); boyut sınırlı."""
        if not self.server.log_limit.allow(self._ip()):
            return self._send(200, {"ok": False})
        clean = lambda v, n: re.sub(r"[\x00-\x1f]", " ", str(v or ""))[:n]
        rec = {"t": round(time()), "v": clean(body.get("v"), 12), "m": clean(body.get("m"), 300),
               "s": clean(body.get("s"), 120), "l": body.get("l") if isinstance(body.get("l"), int) else 0,
               "st": clean(body.get("st"), 800), "lay": clean(body.get("lay"), 20)}
        f = self.server.log_path
        with self.server.log_lock:
            if f.exists() and f.stat().st_size > CLIENTLOG_MAX:
                f.replace(f.with_suffix(".log.1"))
            with f.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return self._send(200, {"ok": True})


def make_server(host, port, state_dir, payments="off", config=None, store_sandbox=False, stores=None,
                google_sandbox=False):
    state_dir.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer((host, port), Handler)
    srv.store = Store(state_dir / "ucharf.sqlite3")
    srv.persist = state_dir.resolve() != (ROOT / "state").resolve() and not str(state_dir.resolve()).startswith(str(ROOT.resolve()))
    cfg = os.environ if config is None else config
    srv.eco = Economy(srv.store.db, srv.store.lock, payments, cfg,
                      stores=appstores.from_config(cfg, store_sandbox) if stores is None else stores)
    srv.order_limit = Limiter(20, 600)      # IP başına 10 dk'da 20 sipariş
    srv.login_limit = Limiter(10, 600)      # IP başına 10 dk'da 10 giriş denemesi
    srv.reg_limit = Limiter(5, 3600)        # IP başına saatte 5 hesap
    srv.log_limit = Limiter(20, 600)        # IP başına 10 dk'da 20 hata kaydı
    srv.metric_limit = Limiter(60, 600)     # IP başına 10 dk'da 60 ölçüm (aynı ağdaki birkaç oyuncu)
    srv.admin_limit = Limiter(10, 600)      # rapor anahtarı denemesi
    srv.admin_key = str(cfg.get("UCHARF_ADMIN_KEY", "") or "").strip()
    srv.log_path, srv.log_lock = state_dir / "client-errors.log", RLock()
    srv.google_id = str(cfg.get("GOOGLE_CLIENT_ID", "") or "").strip()
    srv.google_sandbox = bool(google_sandbox)
    tu, tp = str(cfg.get("UCHARF_TEST_USER", "") or "").strip(), str(cfg.get("UCHARF_TEST_PASS", "") or "")
    if tu or tp:
        if USER_RE.match(tu) and PW_MIN <= len(tp) <= PW_MAX:
            srv.store.ensure_tester(tu, tp)
            print(f"Test hesabı hazır: {tu} (oturumu yeniden başlatmalarda korunur)")
        else:
            print("UYARI: UCHARF_TEST_USER/UCHARF_TEST_PASS geçersiz (ad 3-20 harf/rakam, parola en az 6 karakter); test hesabı açılmadı.")
    return srv


def main():
    ap = argparse.ArgumentParser(description="Market Manager oyun sunucusu")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8765)))
    # v2.26.1: Render kalıcı diski /var/data'ya bağlıysa ortam değişkeni olmasa da orası kullanılır
    disk = Path("/var/data")
    ap.add_argument("--state", default=os.environ.get("UCHARF_STATE_DIR") or (str(disk) if disk.is_dir() else str(ROOT / "state")))
    ap.add_argument("--payments", choices=["off", "sandbox", "iyzico"], default=os.environ.get("UCHARF_PAYMENTS", "off"))
    ap.add_argument("--store-sandbox", action="store_true", default=os.environ.get("UCHARF_STORE_SANDBOX") == "1",
                    help="TEST: sahte Google Play/App Store satın alması (gerçek para alınmaz, yayında kullanmayın)")
    ap.add_argument("--google-sandbox", action="store_true", default=os.environ.get("UCHARF_GOOGLE_SANDBOX") == "1",
                    help="TEST: sahte Google girişi (herkes istediği e-postayla girer, yayında kullanmayın)")
    a = ap.parse_args()
    srv = make_server(a.host, a.port, Path(a.state), a.payments, store_sandbox=a.store_sandbox,
                      google_sandbox=a.google_sandbox)
    print(f"Market Manager sunucusu: http://{a.host}:{a.port}  (veri: {a.state}, ödeme: {srv.eco.pay_mode}, "
          f"mağazalar: {', '.join(srv.eco.stores) or 'kapalı'})")
    if "fake" in srv.eco.stores:
        print("UYARI: TEST mağaza modu açık — herkes ücretsiz elmas alabilir. Yayında kullanmayın.")
    if srv.google_sandbox:
        print("UYARI: TEST Google girişi açık — herkes istediği e-postayla girebilir. Yayında kullanmayın.")
    if srv.eco.pay_mode == "sandbox":
        print("UYARI: TEST ödeme modu açık — herkes ücretsiz elmas alabilir. Yayında kullanmayın.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
