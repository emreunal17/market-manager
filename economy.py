"""Market Manager · sunucu tarafı ekonomi (v0.5, mağaza satın almaları v1.2)

- Elmas cüzdanı: bakiye yalnızca sunucuda tutulur; her hareket `ledger` tablosuna yazılır.
- Elmas kazanımı: başarım (her biri bir kez), günlük giriş, ödüllü reklam (günde sınırlı).
- Elmas harcama: fiyatlar sunucudaki listeden gelir; istemcinin söylediği fiyata güvenilmez.
- Satın alma (IAP): sipariş → ödeme sağlayıcısı → sunucu doğrulaması → elmas yüklenir.
  Sağlayıcılar:  off      — satın alma kapalı (varsayılan)
                 sandbox  — TEST: sahte ödeme sayfası, gerçek para alınmaz (yalnızca geliştirme)
                 iyzico   — iyzico Checkout Form (HARFİNGO sunucusundaki entegrasyondan uyarlandı)
- Görevler ve Sezon Kartı (v1.3): her gün hesap başına 3 görev (Türkiye günü), görev → XP; aylık 20 kademeli kart,
  ücretsiz ve premium ödüller. Görev ilerlemesi oyunda tutulur; sunucu günlük görev ve kademe ödüllerini sınırlar.
- Mağaza satın alması (v1.2): Google Play / App Store sürümlerinde paketler mağazanın ödeme sistemiyle alınır,
  sunucu satın almayı mağazaya sorup doğrular (appstores.py). Her mağaza satın alması dünyada bir kez kullanılabilir.
"""
import base64
import hashlib
import hmac
import json
import random
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from threading import RLock
from time import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from appstores import StoreError

TR = timezone(timedelta(hours=3))           # günlük ödül ve reklam sınırı Türkiye saatine göre

# --- elmasla alınan öğeler (istemcideki mağaza ile aynı anahtarlar)
GEM_ITEMS = {
    "x8":      {"cost": 25,  "ent": "x8"},        # kalıcı
    "manager": {"cost": 150, "ent": "manager"},   # kalıcı: Bölge Müdürü otomasyonu
    "stock":   {"cost": 3},
    "sat":     {"cost": 8},
    "cash":    {"cost": 20},
    "color":   {"cost": 5},
    "truck":   {"cost": 1},
    "hunt":    {"cost": 10},                      # v1.6: kafa avcısı (deneyimli müdür adayları)
}
# v1.7 kozmetik: kalıcı, yalnızca görünüş. Kimlik cos_<tür>_<id>, hak cos:<tür>:<id>
COSMETICS = {"sign": {"gradyan": 15, "ahsap": 25, "neon": 30, "isikli": 40},
             "theme": {"bahar": 30, "kis": 30, "gece": 35, "mermer": 60},
             "mascot": {"kedi": 20, "ayi": 25, "baykus": 25, "ari": 30, "robot": 40}}
for _g, _items in COSMETICS.items():
    for _id, _cost in _items.items():
        GEM_ITEMS[f"cos_{_g}_{_id}"] = {"cost": _cost, "ent": f"cos:{_g}:{_id}"}
# --- gerçek parayla alınan ürünler (fiyat TL, iyzico'ya bu değer gider)
PRODUCTS = {
    "gems50":   {"name": "50 Elmas",          "price": "29.99",  "gems": 50},
    "gems150":  {"name": "150 Elmas",         "price": "79.99",  "gems": 150},
    "gems500":  {"name": "500 Elmas",         "price": "199.99", "gems": 500},
    "gems1200": {"name": "1200 Elmas",        "price": "399.99", "gems": 1200},
    "starter":  {"name": "Başlangıç Paketi",  "price": "89.99",  "gems": 120, "ent": ["x8", "starter"], "once": "starter",
                 "desc": "120 Elmas + kalıcı Hız ×8 + 3 Mn ₺ kasa (tek seferlik)"},
    # v2.6: başlangıç sermayesi paketleri (tüketilebilir; "cash" Mn ₺ oyunda kasaya bir kez eklenir)
    "cap1":     {"name": "Girişimci Sermayesi", "price": "49.99",  "gems": 0, "cash": 1,
                 "desc": "Kasaya +1 Mn ₺ sermaye (daha büyük dükkân ve demirbaşla başla)"},
    "cap3":     {"name": "Yatırımcı Sermayesi", "price": "119.99", "gems": 20, "cash": 3,
                 "desc": "Kasaya +3 Mn ₺ sermaye + 20 Elmas"},
    "cap10":    {"name": "Holding Sermayesi",   "price": "299.99", "gems": 60, "cash": 10,
                 "desc": "Kasaya +10 Mn ₺ sermaye + 60 Elmas"},
    "pass":     {"name": "Sezon Kartı",       "price": "99.99",  "gems": 0, "pass": True,
                 "desc": "Bu ayın Sezon Kartı: premium ödüller (≈160 elmas, kasa desteği, Altın Tabela)"},
}
# --- görevler ve Sezon Kartı (v1.3)
QUEST_POOL = [("days", [30, 60, 90]), ("profitday", [15, 30]), ("satday", [10, 20]), ("stockok", [20, 40]),
              ("open", [1, 2]), ("nego", [1]), ("camp", [1]), ("upgrade", [1, 2]), ("view", [1])]
QUESTS_PER_DAY, QUEST_XP, QUEST_ALL_GEMS = 3, 100, 3
PASS_TIERS, TIER_XP, PASS_GEMS = 20, 250, 200


def pass_reward(tier, track):
    """Kademe ödülü: {"gems": n} | {"cash": Mn ₺ (oyunda enflasyonla çarpılır)} | {"gems": n, "ent": "gold"}"""
    if track == "free":
        if tier == PASS_TIERS:
            return {"gems": 10}
        if tier % 5 == 0:
            return {"cash": tier // 5}
        return {"gems": 3} if tier % 2 == 0 else None
    if tier == PASS_TIERS:
        return {"gems": 30, "ent": "gold"}
    if tier % 5 == 0:
        return {"cash": 2 * (tier // 5)}
    return {"gems": 8}
# --- başarım ödülleri (istemcideki ACH listesiyle aynı)
ACH_GEMS = {"s2": 5, "s5": 10, "s10": 15, "s25": 25, "s50": 40, "s100": 80, "p3": 8, "p10": 20, "p40": 50,
            "p81": 150, "dep1": 10, "dep7": 60, "lvl5": 15, "c10": 10, "c100": 30, "y1": 20,
            "neg4": 15, "pl1": 10, "pl3": 20,
            "ss1": 10, "ss3": 25, "ss10": 50,
            "war1": 15, "war5": 40, "acq1": 10, "lead1": 20,
            "mgr1": 5, "mgr5": 20, "mgr10": 15, "tut": 10}
START_GEMS = 10
DAILY_GEMS = 2
AD_GEMS, AD_PER_DAY, AD_SECONDS = 1, 5, 15
ORDER_TTL = 1800

INIT = "/payment/iyzipos/checkoutform/initialize/auth/ecom"
RESULT = "/payment/iyzipos/checkoutform/auth/ecom/detail"
BUYER_FIELDS = ("name", "surname", "email", "identityNumber", "registrationAddress", "city", "country")


class EcoError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def require(ok, message, status=400):
    if not ok:
        raise EcoError(message, status)


def remote_json(request):
    with urlopen(request, timeout=8) as r:
        return json.loads(r.read(1_048_577))


def today():
    return datetime.now(TR).strftime("%Y-%m-%d")


def month():
    return datetime.now(TR).strftime("%Y-%m")


def daily_quests(uid, day):
    """Kullanıcıya ve güne özgü, sunucuda yeniden üretilebilen 3 görev."""
    rnd = random.Random(f"ucharf:{uid}:{day}")
    return [{"i": i, "type": t, "n": rnd.choice(ns)} for i, (t, ns) in enumerate(rnd.sample(QUEST_POOL, QUESTS_PER_DAY))]


class Economy:
    def __init__(self, db, lock, mode="off", config=None, transport=remote_json, stores=None):
        self.db, self.lock = db, lock
        self.stores = stores or {}          # {"play": PlayVerifier, "apple": AppleVerifier, "fake": FakeVerifier}
        self.mode = mode if mode in ("off", "sandbox", "iyzico") else "off"
        self.config = config or {}
        self.transport = transport
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS wallets(user_id INTEGER PRIMARY KEY, gems INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS ledger(
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, delta INTEGER NOT NULL,
            reason TEXT NOT NULL, ref TEXT, day TEXT NOT NULL, created REAL NOT NULL,
            UNIQUE(user_id, ref));
        CREATE TABLE IF NOT EXISTS entitlements(user_id INTEGER NOT NULL, name TEXT NOT NULL, created REAL NOT NULL,
            PRIMARY KEY(user_id, name));
        CREATE TABLE IF NOT EXISTS ads(token TEXT PRIMARY KEY, user_id INTEGER NOT NULL, started REAL NOT NULL, used INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS orders(
            id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, product TEXT NOT NULL, amount TEXT NOT NULL,
            provider TEXT NOT NULL, status TEXT NOT NULL, token TEXT UNIQUE, url TEXT,
            provider_id TEXT UNIQUE, created REAL NOT NULL, expires REAL NOT NULL, paid_at REAL);
        CREATE TABLE IF NOT EXISTS quest_claims(user_id INTEGER NOT NULL, day TEXT NOT NULL, idx INTEGER NOT NULL,
            created REAL NOT NULL, PRIMARY KEY(user_id, day, idx));
        CREATE TABLE IF NOT EXISTS pass_xp(user_id INTEGER NOT NULL, month TEXT NOT NULL, xp INTEGER NOT NULL,
            PRIMARY KEY(user_id, month));
        CREATE TABLE IF NOT EXISTS pass_claims(user_id INTEGER NOT NULL, month TEXT NOT NULL, tier INTEGER NOT NULL,
            track TEXT NOT NULL, created REAL NOT NULL, PRIMARY KEY(user_id, month, tier, track));
        CREATE TABLE IF NOT EXISTS cash_grants(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, mn INTEGER NOT NULL,
            ref TEXT UNIQUE, claimed REAL, created REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS store_purchases(
            platform TEXT NOT NULL, txid TEXT NOT NULL, user_id INTEGER NOT NULL, product TEXT NOT NULL,
            store_order TEXT, qty INTEGER NOT NULL, test INTEGER NOT NULL, created REAL NOT NULL,
            PRIMARY KEY(platform, txid));
        """)
        self.db.commit()

    # ------------------------------------------------------------------ yardımcılar
    @property
    def iyzico_ready(self):
        c = self.config
        return all(c.get(k) for k in ("IYZICO_API_KEY", "IYZICO_SECRET_KEY", "UCHARF_PUBLIC_URL")) \
            and c.get("UCHARF_PUBLIC_URL", "").startswith("https://")

    @property
    def pay_mode(self):
        if self.mode == "iyzico" and not self.iyzico_ready:
            return "off"
        return self.mode

    def _ensure(self, uid):
        self.db.execute("INSERT OR IGNORE INTO wallets(user_id,gems) VALUES(?,?)", (uid, 0))
        if self.db.execute("SELECT 1 FROM ledger WHERE user_id=? AND ref='start'", (uid,)).fetchone() is None:
            self._credit(uid, START_GEMS, "start", "start")

    def _credit(self, uid, delta, reason, ref=None):
        """Bakiye hareketi. ref verilirse aynı ref ikinci kez işlenmez (idempotent). Kilit ve işlem çağıranda."""
        try:
            self.db.execute("INSERT INTO ledger(user_id,delta,reason,ref,day,created) VALUES(?,?,?,?,?,?)",
                            (uid, delta, reason, ref, today(), time()))
        except sqlite3.IntegrityError:
            return False
        self.db.execute("UPDATE wallets SET gems=gems+? WHERE user_id=?", (delta, uid))
        return True

    def has_ref(self, uid, ref):
        with self.lock:
            return self.db.execute("SELECT 1 FROM ledger WHERE user_id=? AND ref=?", (uid, ref)).fetchone() is not None

    def grant(self, uid, gems, reason, ref):
        """Sunucunun hesapladığı bir ödülü (ör. haftalık lig) bir kez verir."""
        with self.lock, self.db:
            self._ensure(uid)
            return self._credit(uid, int(gems), reason, ref)

    def _ents(self, uid):
        return [r[0] for r in self.db.execute("SELECT name FROM entitlements WHERE user_id=? ORDER BY name", (uid,))]

    @staticmethod
    def _owned(p, ents):
        if p.get("pass"):
            return "pass:" + month() in ents
        return bool(p.get("once") and p["once"] in ents)

    def _grant_ents(self, uid, p):
        ents = list(p.get("ent", [])) + (["pass:" + month()] if p.get("pass") else [])
        for e in ents:
            self.db.execute("INSERT OR IGNORE INTO entitlements VALUES(?,?,?)", (uid, e, time()))

    def _grant_cash(self, uid, p, ref):
        """Sermaye paketi: oyunda kasaya eklenecek parayı bekleyen hak olarak yazar (ref ile bir kez)."""
        if p.get("cash"):
            self.db.execute("INSERT OR IGNORE INTO cash_grants(user_id,mn,ref,created) VALUES(?,?,?,?)",
                            (uid, p["cash"], ref, time()))

    def cash_claim(self, uid):
        """Bekleyen sermayeyi teslim eder: dönen Mn ₺ istemcide kasaya eklenir. Aynı hak ikinci kez verilmez."""
        with self.lock, self.db:
            rows = self.db.execute("SELECT id,mn FROM cash_grants WHERE user_id=? AND claimed IS NULL", (uid,)).fetchall()
            for r in rows:
                self.db.execute("UPDATE cash_grants SET claimed=? WHERE id=?", (time(), r[0]))
            return {"mn": sum(r[1] for r in rows), "ids": [r[0] for r in rows]}

    def _ads_left(self, uid):
        n = self.db.execute("SELECT COUNT(*) FROM ledger WHERE user_id=? AND reason='ad' AND day=?", (uid, today())).fetchone()[0]
        return max(0, AD_PER_DAY - n)

    def wallet(self, uid):
        with self.lock, self.db:
            self._ensure(uid)
            gems = self.db.execute("SELECT gems FROM wallets WHERE user_id=?", (uid,)).fetchone()[0]
            ents = self._ents(uid)
            cash = self.db.execute("SELECT COALESCE(SUM(mn),0) FROM cash_grants WHERE user_id=? AND claimed IS NULL",
                                   (uid,)).fetchone()[0]
            return {"gems": gems, "ent": ents, "ads_left": self._ads_left(uid), "ad_seconds": AD_SECONDS, "cash_mn": cash,
                    "items": {k: v["cost"] for k, v in GEM_ITEMS.items()},
                    "pay": {"mode": self.pay_mode, "store": {k: True for k in self.stores},
                            "products": [{"id": k, "name": p["name"], "price": p["price"], "gems": p["gems"],
                                          "desc": p.get("desc", ""), "cash": p.get("cash", 0),
                                          "owned": self._owned(p, ents)}
                                         for k, p in PRODUCTS.items()]}}

    # ------------------------------------------------------------------ kazanım
    def sync(self, uid, ach_ids):
        """Başarım ödüllerini (her biri bir kez) ve günlük giriş ödülünü verir."""
        granted = []
        with self.lock, self.db:
            self._ensure(uid)
            for a in ach_ids if isinstance(ach_ids, list) else []:
                if isinstance(a, str) and a in ACH_GEMS and self._credit(uid, ACH_GEMS[a], "ach", "ach:" + a):
                    granted.append({"why": "ach", "id": a, "gems": ACH_GEMS[a]})
            if self._credit(uid, DAILY_GEMS, "daily", "daily:" + today()):
                granted.append({"why": "daily", "gems": DAILY_GEMS})
        return granted

    def ad_start(self, uid):
        with self.lock, self.db:
            self._ensure(uid)
            require(self._ads_left(uid) > 0, "Bugünlük reklam hakkın bitti. Yarın tekrar gel!", 429)
            tok = secrets.token_urlsafe(16)
            self.db.execute("DELETE FROM ads WHERE started<?", (time() - 3600,))
            self.db.execute("INSERT INTO ads(token,user_id,started) VALUES(?,?,?)", (tok, uid, time()))
            return {"ad": tok, "seconds": AD_SECONDS}

    def ad_claim(self, uid, tok):
        with self.lock, self.db:
            row = self.db.execute("SELECT started,used FROM ads WHERE token=? AND user_id=?", (str(tok), uid)).fetchone()
            require(row and not row[1], "Reklam bulunamadı.", 404)
            require(time() - row[0] >= AD_SECONDS - 0.5, "Reklam henüz bitmedi.", 409)
            require(self._ads_left(uid) > 0, "Bugünlük reklam hakkın bitti.", 429)
            self.db.execute("UPDATE ads SET used=1 WHERE token=?", (str(tok),))
            self._credit(uid, AD_GEMS, "ad", "ad:" + str(tok))

    # ------------------------------------------------------------------ harcama
    def spend(self, uid, item):
        it = GEM_ITEMS.get(item)
        require(it, "Bilinmeyen ürün.")
        with self.lock, self.db:
            self._ensure(uid)
            if it.get("ent"):
                require(it["ent"] not in self._ents(uid), "Bu öğe zaten sende.", 409)
            gems = self.db.execute("SELECT gems FROM wallets WHERE user_id=?", (uid,)).fetchone()[0]
            require(gems >= it["cost"], "Yeterli elmasın yok.", 402)
            self._credit(uid, -it["cost"], "spend:" + item)
            if it.get("ent"):
                self.db.execute("INSERT OR IGNORE INTO entitlements VALUES(?,?,?)", (uid, it["ent"], time()))

    # ------------------------------------------------------------------ görevler ve Sezon Kartı (v1.3)
    def quests(self, uid):
        with self.lock:
            return self._quests(uid)

    def _quests(self, uid):
        day, mon = today(), month()
        claimed = {r[0] for r in self.db.execute("SELECT idx FROM quest_claims WHERE user_id=? AND day=?", (uid, day))}
        row = self.db.execute("SELECT xp FROM pass_xp WHERE user_id=? AND month=?", (uid, mon)).fetchone()
        got = {(r[0], r[1]) for r in self.db.execute("SELECT tier,track FROM pass_claims WHERE user_id=? AND month=?", (uid, mon))}
        now = datetime.now(TR)
        nxt = (now.replace(day=28) + timedelta(days=4)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        tomorrow = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return {"day": day, "resets_in": int((tomorrow - now).total_seconds()), "xp_each": QUEST_XP, "all_gems": QUEST_ALL_GEMS,
                "quests": [{**q, "claimed": q["i"] in claimed} for q in daily_quests(uid, day)],
                "pass": {"month": mon, "xp": row[0] if row else 0, "tier_xp": TIER_XP, "days_left": (nxt - now).days,
                         "premium": "pass:" + mon in self._ents(uid), "price_gems": PASS_GEMS,
                         "tiers": [{"t": t, "free": pass_reward(t, "free"), "prem": pass_reward(t, "prem"),
                                    "got_free": (t, "free") in got, "got_prem": (t, "prem") in got}
                                   for t in range(1, PASS_TIERS + 1)]}}

    def quest_claim(self, uid, idx):
        require(isinstance(idx, int) and 0 <= idx < QUESTS_PER_DAY, "Görev bulunamadı.", 404)
        day = today()
        with self.lock, self.db:
            self._ensure(uid)
            try:
                self.db.execute("INSERT INTO quest_claims VALUES(?,?,?,?)", (uid, day, idx, time()))
            except sqlite3.IntegrityError:
                raise EcoError("Bu görevin ödülü zaten alındı.", 409) from None
            self.db.execute("INSERT INTO pass_xp VALUES(?,?,?) ON CONFLICT(user_id,month) DO UPDATE SET xp=xp+excluded.xp",
                            (uid, month(), QUEST_XP))
            n = self.db.execute("SELECT COUNT(*) FROM quest_claims WHERE user_id=? AND day=?", (uid, day)).fetchone()[0]
            bonus = QUEST_ALL_GEMS if n == QUESTS_PER_DAY and self._credit(uid, QUEST_ALL_GEMS, "quests", "quests:" + day) else 0
            return {"xp": QUEST_XP, "bonus": bonus, **self._quests(uid)}

    def pass_claim(self, uid, tier, track):
        require(isinstance(tier, int) and 1 <= tier <= PASS_TIERS and track in ("free", "prem"), "Kademe bulunamadı.", 404)
        rw = pass_reward(tier, track)
        require(rw, "Bu kademede ödül yok.", 404)
        mon = month()
        with self.lock, self.db:
            self._ensure(uid)
            row = self.db.execute("SELECT xp FROM pass_xp WHERE user_id=? AND month=?", (uid, mon)).fetchone()
            require((row[0] if row else 0) >= tier * TIER_XP, "Bu kademeye henüz ulaşmadın.", 409)
            if track == "prem":
                require("pass:" + mon in self._ents(uid), "Premium ödüller için Sezon Kartı gerekir.", 402)
            try:
                self.db.execute("INSERT INTO pass_claims VALUES(?,?,?,?,?)", (uid, mon, tier, track, time()))
            except sqlite3.IntegrityError:
                raise EcoError("Bu ödül zaten alındı.", 409) from None
            if rw.get("gems"):
                self._credit(uid, rw["gems"], "pass", f"pass:{mon}:{track}:{tier}")
            if rw.get("ent"):
                self.db.execute("INSERT OR IGNORE INTO entitlements VALUES(?,?,?)", (uid, rw["ent"], time()))
            return {"reward": rw, "claim_id": f"{mon}:{track}:{tier}", **self._quests(uid)}

    def pass_buy_gems(self, uid):
        mon = month()
        with self.lock, self.db:
            self._ensure(uid)
            require("pass:" + mon not in self._ents(uid), "Bu ayın Sezon Kartı zaten sende.", 409)
            gems = self.db.execute("SELECT gems FROM wallets WHERE user_id=?", (uid,)).fetchone()[0]
            require(gems >= PASS_GEMS, "Yeterli elmasın yok.", 402)
            self._credit(uid, -PASS_GEMS, "spend:pass", "passbuy:" + mon)
            self.db.execute("INSERT OR IGNORE INTO entitlements VALUES(?,?,?)", (uid, "pass:" + mon, time()))

    # ------------------------------------------------------------------ satın alma
    def create_order(self, uid, product, buyer, ip, base_url):
        p = PRODUCTS.get(product)
        require(p, "Bilinmeyen paket.")
        mode = self.pay_mode
        require(mode != "off", "Satın alma henüz açık değil.", 503)
        with self.lock, self.db:
            self._ensure(uid)
            if p.get("once") or p.get("pass"):
                require(not self._owned(p, self._ents(uid)), "Bu paketi zaten aldın.", 409)
            # aynı ürün için bekleyen sipariş varsa onu kullan
            pend = self.db.execute("SELECT id,url FROM orders WHERE user_id=? AND product=? AND status='pending' AND expires>? "
                                   "ORDER BY created DESC", (uid, product, time())).fetchone()
            if pend:
                return {"order": pend[0], "url": pend[1], "mode": mode}
        oid = secrets.token_urlsafe(18)
        if mode == "sandbox":
            url, token = "/pay/sandbox/" + oid, None
        else:
            url, token = self._iyzico_init(oid, uid, p, product, buyer, ip)
        with self.lock, self.db:
            self.db.execute("INSERT INTO orders(id,user_id,product,amount,provider,status,token,url,created,expires) "
                            "VALUES(?,?,?,?,?,?,?,?,?,?)",
                            (oid, uid, product, p["price"], mode, "pending", token, url, time(), time() + ORDER_TTL))
        return {"order": oid, "url": url, "mode": mode}

    def order_status(self, uid, oid):
        with self.lock:
            row = self.db.execute("SELECT product,status FROM orders WHERE id=? AND user_id=?", (str(oid), uid)).fetchone()
        require(row, "Sipariş bulunamadı.", 404)
        return {"status": row[1], "product": row[0]}

    def _fulfill(self, oid, provider_id):
        """Ödenmiş siparişi bir kez teslim eder (elmas + haklar). Kilit ve işlem çağıranda."""
        cur = self.db.execute("UPDATE orders SET status='paid',paid_at=?,provider_id=? WHERE id=? AND status='pending'",
                              (time(), provider_id, oid))
        if cur.rowcount != 1:
            return False
        uid, product = self.db.execute("SELECT user_id,product FROM orders WHERE id=?", (oid,)).fetchone()
        p = PRODUCTS[product]
        self._ensure(uid)
        self._credit(uid, p["gems"], "buy:" + product, "order:" + oid)
        self._grant_ents(uid, p)
        self._grant_cash(uid, p, "order:" + oid)
        return True

    # --- KVKK: kişisel veri dökümü ve silme (v2.0)
    def export_user(self, uid):
        """Kullanıcının ekonomi verilerinin okunur dökümü (veri taşınabilirliği / KVKK md.11)."""
        q = lambda sql: [dict(zip([c[0] for c in cur.description], r)) for cur in [self.db.execute(sql, (uid,))] for r in cur.fetchall()]
        with self.lock:
            return {
                "wallet": self.wallet(uid),
                "gem_ledger": q("SELECT delta,reason,day,created FROM ledger WHERE user_id=? ORDER BY id"),
                "orders": q("SELECT id,product,amount,provider,status,created,paid_at FROM orders WHERE user_id=? ORDER BY created"),
                "store_purchases": q("SELECT platform,product,store_order,qty,test,created FROM store_purchases WHERE user_id=? ORDER BY created"),
                "capital_grants": q("SELECT mn,claimed,created FROM cash_grants WHERE user_id=? ORDER BY id"),
                "quest_claims": q("SELECT day,idx,created FROM quest_claims WHERE user_id=? ORDER BY day,idx"),
                "season_pass_xp": q("SELECT month,xp FROM pass_xp WHERE user_id=? ORDER BY month"),
                "season_pass_claims": q("SELECT month,tier,track,created FROM pass_claims WHERE user_id=? ORDER BY month,tier"),
            }

    def delete_user(self, uid):
        """Hesap silinirken ekonomi verilerini siler. Ödeme kayıtları (sipariş, mağaza satın alması) yasal saklama
        süresi için kişiden ayrılarak (user_id=0) tutulur; aynı satın alma makbuzu başka hesapta tekrar kullanılamaz.
        Kilit ve işlem çağıranda."""
        for t in ("wallets", "ledger", "entitlements", "ads", "quest_claims", "pass_xp", "pass_claims", "cash_grants"):
            self.db.execute(f"DELETE FROM {t} WHERE user_id=?", (uid,))
        self.db.execute("UPDATE orders SET status='cancelled' WHERE user_id=? AND status='pending'", (uid,))
        self.db.execute("UPDATE orders SET user_id=0, url=NULL WHERE user_id=?", (uid,))
        self.db.execute("UPDATE store_purchases SET user_id=0 WHERE user_id=?", (uid,))

    # --- uygulama mağazası (Google Play / App Store)
    def store_verify(self, uid, platform, product, token):
        """Mağaza satın almasını mağazaya sorup doğrular, elmasları bir kez yükler.
        Dönüş: {"credited": bool, "added": eklenen elmas}. Aynı satın alma aynı hesaba tekrar gelirse sessizce kabul edilir
        (oyun yeniden denemiş olabilir); başka bir hesaba gelirse reddedilir."""
        p = PRODUCTS.get(product)
        require(p, "Bilinmeyen paket.")
        v = self.stores.get(platform)
        require(v, "Bu mağaza için satın alma açık değil.", 503)
        try:
            info = v.verify(product, token)          # ağ çağrısı: kilit dışında
        except StoreError as e:
            raise EcoError(str(e), e.status) from None
        except (OSError, ValueError):
            raise EcoError("Mağazaya ulaşılamadı. Daha sonra tekrar dene; satın alman kaybolmaz.", 502) from None
        credited, new = 0, False
        with self.lock, self.db:
            self._ensure(uid)
            row = self.db.execute("SELECT user_id FROM store_purchases WHERE platform=? AND txid=?",
                                  (platform, info["txid"])).fetchone()
            if row:
                require(row[0] == uid, "Bu satın alma başka bir hesaba ait.", 409)
            else:
                self.db.execute("INSERT INTO store_purchases VALUES(?,?,?,?,?,?,?,?)",
                                (platform, info["txid"], uid, product, info.get("order", ""), info["qty"],
                                 int(info["test"]), time()))
                credited, new = p["gems"] * info["qty"], True
                self._credit(uid, credited, "store:" + product, f"store:{platform}:{info['txid']}")
                # tek seferlik paket tekrar alınmışsa (ödeme yapıldı) yine elmaslar verilir; haklar zaten var
                self._grant_ents(uid, p)
                for i in range(info["qty"]):
                    self._grant_cash(uid, p, f"store:{platform}:{info['txid']}:{i}")
        v.after(product, token, info)                # Play: onay (acknowledge); hata satın almayı bozmaz
        return {"credited": new, "added": credited, "cash_mn": p.get("cash", 0) * info["qty"] if new else 0, "test": bool(info["test"])}

    # --- sandbox (TEST) sağlayıcı
    def sandbox_order(self, oid):
        require(self.pay_mode == "sandbox", "Test ödeme modu kapalı.", 404)
        with self.lock:
            row = self.db.execute("SELECT product,amount,status,expires FROM orders WHERE id=? AND provider='sandbox'",
                                  (str(oid),)).fetchone()
        require(row, "Sipariş bulunamadı.", 404)
        return {"product": PRODUCTS[row[0]]["name"], "amount": row[1], "status": row[2], "expired": row[3] < time()}

    def sandbox_decide(self, oid, approve):
        o = self.sandbox_order(oid)
        require(o["status"] == "pending" and not o["expired"], "Bu sipariş artık açık değil.", 409)
        with self.lock, self.db:
            if approve:
                self._fulfill(str(oid), "sandbox-" + secrets.token_hex(6))
            else:
                self.db.execute("UPDATE orders SET status='cancelled' WHERE id=? AND status='pending'", (str(oid),))

    # --- iyzico Checkout Form
    def _iyzico(self, route, payload):
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
        nonce = secrets.token_hex(16)
        sig = hmac.new(self.config["IYZICO_SECRET_KEY"].encode(), (nonce + route).encode() + raw, hashlib.sha256).hexdigest()
        auth = base64.b64encode(f"apiKey:{self.config['IYZICO_API_KEY']}&randomKey:{nonce}&signature:{sig}".encode()).decode()
        endpoint = "https://api.iyzipay.com" if self.config.get("IYZICO_MODE") == "live" else "https://sandbox-api.iyzipay.com"
        try:
            res = self.transport(Request(endpoint + route, data=raw, headers={
                "Authorization": "IYZWSv2 " + auth, "x-iyzi-rnd": nonce, "Content-Type": "application/json"}))
        except (OSError, ValueError):
            raise EcoError("Ödeme sağlayıcısına ulaşılamadı. Daha sonra tekrar dene.", 502) from None
        require(isinstance(res, dict), "Ödeme sağlayıcısının yanıtı geçersiz.", 502)
        return res

    def _iyzico_init(self, oid, uid, p, product, buyer, ip):
        b = {k: str((buyer or {}).get(k, "")).strip() for k in BUYER_FIELDS}
        require(all(0 < len(v) <= 200 for v in b.values()) and re.fullmatch(r"\d{11}", b["identityNumber"])
                and "@" in b["email"], "Fatura bilgilerini kontrol et.")
        price = f"{Decimal(p['price']):.2f}"
        res = self._iyzico(INIT, dict(
            locale="tr", conversationId=oid, basketId=oid, price=price, paidPrice=price, currency="TRY",
            paymentGroup="PRODUCT", enabledInstallments=[1],
            callbackUrl=self.config["UCHARF_PUBLIC_URL"].rstrip("/") + "/payment/callback",
            buyer={**b, "id": hashlib.sha256(str(uid).encode()).hexdigest(), "ip": ip},
            billingAddress={"contactName": b["name"] + " " + b["surname"], "address": b["registrationAddress"],
                            "city": b["city"], "country": b["country"]},
            basketItems=[dict(id=product, name=p["name"], category1="Oyun içi elmas", itemType="VIRTUAL", price=price)]))
        token, url = res.get("token"), res.get("paymentPageUrl")
        host = urlsplit(url if isinstance(url, str) else "").hostname or ""
        require(res.get("status") == "success" and res.get("conversationId") == oid and isinstance(token, str)
                and 0 < len(token) <= 160 and str(url).startswith("https://")
                and (host.endswith(".iyzipay.com") or host.endswith(".iyzico.com")),
                "iyzico ödeme sayfası açılamadı.", 502)
        return url, token

    def iyzico_callback(self, token):
        """iyzico ödeme sonrası buraya döner; sonucu iyzico'dan tekrar sorgulayıp doğrularız."""
        require(self.pay_mode == "iyzico", "Ödeme yapılandırılmadı.", 503)
        with self.lock:
            row = self.db.execute("SELECT id,amount,status FROM orders WHERE token=? AND provider='iyzico'",
                                  (str(token),)).fetchone()
        require(row, "Ödeme bulunamadı.", 404)
        oid, amount, status = row
        if status == "paid":
            return True
        res = self._iyzico(RESULT, {"locale": "tr", "conversationId": oid, "token": token})
        pid = res.get("paymentId")
        try:
            same_amount = Decimal(str(res.get("paidPrice"))) == Decimal(amount)
        except ArithmeticError:
            same_amount = False
        if not (res.get("status") == "success" and res.get("paymentStatus") == "SUCCESS" and res.get("fraudStatus") == 1
                and res.get("conversationId") == oid and res.get("basketId") == oid and res.get("token") == token
                and res.get("currency") == "TRY" and isinstance(pid, str) and pid and same_amount):
            return False
        with self.lock, self.db:
            try:
                self._fulfill(oid, pid)
            except sqlite3.IntegrityError:
                return False
        return True


SANDBOX_PAGE = """<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TEST ödeme</title>
<style>body{{font-family:system-ui,sans-serif;background:#0e1620;color:#e7eef5;display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0}}
.c{{background:#152230;border:1px solid #2a3d52;border-radius:14px;padding:22px;max-width:380px;width:92vw}}
.t{{background:#f5a524;color:#000;font-weight:800;border-radius:6px;padding:3px 8px;display:inline-block}}
button{{font:inherit;border-radius:8px;padding:9px 14px;border:1px solid #2a3d52;background:#1c2c3d;color:#e7eef5;cursor:pointer;margin-right:6px}}
.p{{background:#2ec27e;border-color:#2ec27e;color:#012;font-weight:700}}</style>
<div class="c"><span class="t">TEST MODU</span>
<h2>{name}</h2><p>Tutar: <b>{amount} ₺</b></p>
<p style="color:#8ea3b7;font-size:13px">Bu bir test ödeme sayfasıdır. <b>Gerçek para alınmaz</b>, kart bilgisi istenmez. Gerçek yayında bu sayfanın yerine iyzico ödeme sayfası açılır.</p>
{body}</div></html>"""
