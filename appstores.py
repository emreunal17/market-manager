"""Market Manager · uygulama mağazası satın alma doğrulaması (v1.2)

Mağaza sürümlerinde (Google Play / App Store) elmas paketleri mağazanın kendi ödeme sistemiyle satılır.
Oyun satın almadan sonra mağazanın verdiği kimliği (Play: purchaseToken, Apple: transactionId) sunucuya yollar;
sunucu bunu mağazanın sunucusuna KENDİSİ sorar, ancak doğrulanırsa elmas verir. İstemcinin "aldım" demesine güvenilmez.

    play   — Google Play Developer API (purchases.products.get + acknowledge), servis hesabı ile RS256 JWT
    apple  — App Store Server API (Get Transaction Info), App Store Connect API anahtarı ile ES256 JWT
    fake   — TEST: sahte mağaza (yalnızca --store-sandbox ile açılır; gerçek para alınmaz)

Yalnızca Python standart kütüphanesi: RSA ve ECDSA P-256 imzalama burada yazılıdır (doğrulama gerekmez,
çünkü mağaza yanıtını kendi açtığımız TLS bağlantısı üzerinden alıyoruz).
"""
import base64
import hashlib
import json
import secrets
from time import time
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen


class StoreError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def http(request):
    """(durum kodu, gövde) döndürür; 4xx/5xx istisna değil, durum olarak gelir."""
    try:
        with urlopen(request, timeout=10) as r:
            return r.status, r.read(1_048_577)
    except HTTPError as e:
        return e.code, e.read(65536)


def b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def b64u_dec(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


# ---------------------------------------------------------------- DER / PEM
def _der(b, i=0):
    tag, ln = b[i], b[i + 1]
    i += 2
    if ln & 0x80:
        n = ln & 0x7F
        ln = int.from_bytes(b[i:i + n], "big")
        i += n
    return tag, b[i:i + ln], i + ln


def _der_seq(b):
    out, i = [], 0
    while i < len(b):
        tag, val, i = _der(b, i)
        out.append((tag, val))
    return out


def _pem(text):
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip() and not ln.startswith("-----")]
    return base64.b64decode("".join(lines))


def _pkcs8_inner(pem_text):
    tag, body, _ = _der(_pem(pem_text))
    parts = _der_seq(body)              # version, algorithm, privateKey
    if tag != 0x30 or len(parts) < 3 or parts[2][0] != 0x04:
        raise StoreError("Özel anahtar PKCS#8 biçiminde değil.", 500)
    return parts[2][1]


# ---------------------------------------------------------------- RSA (RS256)
_SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


def rsa_key(pem_text):
    _, body, _ = _der(_pkcs8_inner(pem_text))
    ints = [int.from_bytes(v, "big") for t, v in _der_seq(body) if t == 0x02]
    return ints[1], ints[3]             # n, d


def rs256(key, data):
    n, d = key
    k = (n.bit_length() + 7) // 8
    t = _SHA256_PREFIX + hashlib.sha256(data).digest()
    em = b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t
    return pow(int.from_bytes(em, "big"), d, n).to_bytes(k, "big")


# ---------------------------------------------------------------- ECDSA P-256 (ES256)
_P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
_A = _P - 3
_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
_G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
      0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)


def _add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    if p[0] == q[0] and (p[1] + q[1]) % _P == 0:
        return None
    if p == q:
        lam = (3 * p[0] * p[0] + _A) * pow(2 * p[1], -1, _P) % _P
    else:
        lam = (q[1] - p[1]) * pow(q[0] - p[0], -1, _P) % _P
    x = (lam * lam - p[0] - q[0]) % _P
    return x, (lam * (p[0] - x) - p[1]) % _P


def _mul(k, p):
    r = None
    while k:
        if k & 1:
            r = _add(r, p)
        p = _add(p, p)
        k >>= 1
    return r


def ec_key(pem_text):
    _, body, _ = _der(_pkcs8_inner(pem_text))
    parts = _der_seq(body)              # version, privateKey(OCTET), [0] params, [1] public
    return int.from_bytes(parts[1][1], "big")


def es256(d, data):
    z = int.from_bytes(hashlib.sha256(data).digest(), "big")
    while True:
        k = secrets.randbelow(_N - 1) + 1
        r = _mul(k, _G)[0] % _N
        s = pow(k, -1, _N) * (z + r * d) % _N
        if r and s:
            return r.to_bytes(32, "big") + s.to_bytes(32, "big")


def jwt(header, claims, signer):
    msg = (b64u(json.dumps(header, separators=(",", ":")).encode()) + "." +
           b64u(json.dumps(claims, separators=(",", ":")).encode())).encode()
    return msg.decode() + "." + b64u(signer(msg))


def _json(status, body, what):
    try:
        data = json.loads(body or b"{}")
    except ValueError:
        raise StoreError(f"{what} yanıtı okunamadı.", 502) from None
    if not isinstance(data, dict):
        raise StoreError(f"{what} yanıtı geçersiz.", 502)
    return data


# ---------------------------------------------------------------- Google Play
class PlayVerifier:
    SCOPE = "https://www.googleapis.com/auth/androidpublisher"
    API = "https://androidpublisher.googleapis.com/androidpublisher/v3/applications/"

    def __init__(self, package, service_account, transport=http):
        sa = service_account if isinstance(service_account, dict) else json.loads(service_account)
        self.package, self.email = package, sa["client_email"]
        self.token_uri = sa.get("token_uri", "https://oauth2.googleapis.com/token")
        self.kid, self.key = sa.get("private_key_id", ""), rsa_key(sa["private_key"])
        self.transport, self._tok = transport, (None, 0)

    def _access_token(self):
        tok, exp = self._tok
        if tok and exp > time() + 60:
            return tok
        now = int(time())
        assertion = jwt({"alg": "RS256", "typ": "JWT", "kid": self.kid},
                        {"iss": self.email, "scope": self.SCOPE, "aud": self.token_uri, "iat": now, "exp": now + 3600},
                        lambda m: rs256(self.key, m))
        st, body = self.transport(Request(self.token_uri, method="POST", data=urlencode(
            {"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": assertion}).encode(),
            headers={"Content-Type": "application/x-www-form-urlencoded"}))
        data = _json(st, body, "Google")
        if st != 200 or not isinstance(data.get("access_token"), str):
            raise StoreError("Google Play'e bağlanılamadı (yetki).", 502)
        self._tok = (data["access_token"], now + int(data.get("expires_in", 3600)))
        return self._tok[0]

    def _url(self, product, token, suffix=""):
        return f"{self.API}{quote(self.package)}/purchases/products/{quote(product, safe='')}/tokens/{quote(token, safe='')}{suffix}"

    def verify(self, product, token):
        if not (isinstance(token, str) and 10 <= len(token) <= 4096):
            raise StoreError("Satın alma kimliği geçersiz.")
        st, body = self.transport(Request(self._url(product, token),
                                          headers={"Authorization": "Bearer " + self._access_token()}))
        if st in (400, 404, 410):
            raise StoreError("Google Play bu satın almayı tanımıyor.", 404)
        data = _json(st, body, "Google Play")
        if st != 200 or data.get("kind") != "androidpublisher#productPurchase":
            raise StoreError("Google Play doğrulaması başarısız.", 502)
        state = data.get("purchaseState")
        if state == 2:
            raise StoreError("Ödeme henüz tamamlanmadı (beklemede). Tamamlanınca elmasların yüklenecek.", 202)
        if state != 0:
            raise StoreError("Bu satın alma iptal edilmiş.", 409)
        qty = data.get("quantity") or 1
        return {"txid": hashlib.sha256(token.encode()).hexdigest()[:40], "order": str(data.get("orderId") or ""),
                "qty": qty if isinstance(qty, int) and 1 <= qty <= 10 else 1,
                "test": data.get("purchaseType") == 0, "acked": data.get("acknowledgementState") == 1}

    def after(self, product, token, info):
        """Satın almayı onayla (3 gün içinde onaylanmayan satın almaları Google iade eder). Hata oyunu durdurmaz."""
        if info.get("acked"):
            return
        try:
            self.transport(Request(self._url(product, token, ":acknowledge"), method="POST", data=b"{}",
                                   headers={"Authorization": "Bearer " + self._access_token(),
                                            "Content-Type": "application/json"}))
        except (OSError, StoreError):
            pass


# ---------------------------------------------------------------- App Store
class AppleVerifier:
    HOSTS = {"production": "https://api.storekit.itunes.apple.com", "sandbox": "https://api.storekit-sandbox.itunes.apple.com"}

    def __init__(self, bundle_id, issuer_id, key_id, private_key, env="production", prefix="", transport=http):
        self.bundle, self.issuer, self.kid = bundle_id, issuer_id, key_id
        self.key, self.prefix, self.transport = ec_key(private_key), prefix, transport
        self.envs = ["production", "sandbox"] if env == "production" else ["sandbox"]

    def _jwt(self):
        now = int(time())
        return jwt({"alg": "ES256", "kid": self.kid, "typ": "JWT"},
                   {"iss": self.issuer, "iat": now, "exp": now + 1200, "aud": "appstoreconnect-v1", "bid": self.bundle},
                   lambda m: es256(self.key, m))

    def verify(self, product, txid):
        if not (isinstance(txid, str) and txid.isdigit() and len(txid) <= 32):
            raise StoreError("Satın alma kimliği geçersiz.")
        # Apple incelemesi sandbox'ta satın alır: önce canlı, bulunamazsa sandbox sorgulanır (Apple'ın önerisi)
        for env in self.envs:
            st, body = self.transport(Request(f"{self.HOSTS[env]}/inApps/v1/transactions/{txid}",
                                              headers={"Authorization": "Bearer " + self._jwt()}))
            if st == 404:
                continue
            data = _json(st, body, "App Store")
            if st != 200 or not isinstance(data.get("signedTransactionInfo"), str):
                raise StoreError("App Store doğrulaması başarısız.", 502)
            try:
                tx = json.loads(b64u_dec(data["signedTransactionInfo"].split(".")[1]))
            except (ValueError, IndexError):
                raise StoreError("App Store yanıtı okunamadı.", 502) from None
            if not (tx.get("bundleId") == self.bundle and tx.get("productId") == self.prefix + product
                    and str(tx.get("transactionId")) == txid):
                raise StoreError("Satın alma bu ürüne ait değil.", 409)
            if tx.get("revocationDate"):
                raise StoreError("Bu satın alma iade edilmiş.", 409)
            qty = tx.get("quantity") or 1
            return {"txid": txid, "order": str(tx.get("originalTransactionId") or txid),
                    "qty": qty if isinstance(qty, int) and 1 <= qty <= 10 else 1,
                    "test": tx.get("environment") != "Production"}
        raise StoreError("App Store bu satın almayı tanımıyor.", 404)

    def after(self, product, token, info):
        pass                                # Apple'da işlemi uygulama bitirir (finishTransaction)


# ---------------------------------------------------------------- TEST mağazası
class FakeVerifier:
    """TEST: 'fake:<ürün>:<rastgele>' biçimindeki her kimliği kabul eder. Yalnızca geliştirme içindir."""

    def verify(self, product, token):
        parts = str(token).split(":")
        if len(parts) != 3 or parts[0] != "fake" or parts[1] != product or not 8 <= len(parts[2]) <= 64:
            raise StoreError("Test satın alma kimliği geçersiz.")
        return {"txid": hashlib.sha256(str(token).encode()).hexdigest()[:40], "order": "", "qty": 1, "test": True}

    def after(self, product, token, info):
        pass


def from_config(cfg, sandbox=False, transport=http):
    """Ortam değişkenlerinden hangi mağazaların açık olduğunu belirler. Eksik ayar → o mağaza kapalı."""
    out = {}
    try:
        if cfg.get("UCHARF_PLAY_PACKAGE") and cfg.get("UCHARF_PLAY_SERVICE_ACCOUNT"):
            with open(cfg["UCHARF_PLAY_SERVICE_ACCOUNT"], encoding="utf-8") as f:
                out["play"] = PlayVerifier(cfg["UCHARF_PLAY_PACKAGE"], json.load(f), transport)
    except (OSError, ValueError, KeyError, IndexError) as e:
        print("Google Play ayarı okunamadı:", type(e).__name__)
    try:
        need = ("UCHARF_APPLE_BUNDLE_ID", "UCHARF_APPLE_ISSUER_ID", "UCHARF_APPLE_KEY_ID", "UCHARF_APPLE_KEY_FILE")
        if all(cfg.get(k) for k in need):
            with open(cfg["UCHARF_APPLE_KEY_FILE"], encoding="utf-8") as f:
                out["apple"] = AppleVerifier(cfg["UCHARF_APPLE_BUNDLE_ID"], cfg["UCHARF_APPLE_ISSUER_ID"],
                                             cfg["UCHARF_APPLE_KEY_ID"], f.read(),
                                             cfg.get("UCHARF_APPLE_ENV", "production"),
                                             cfg.get("UCHARF_APPLE_PRODUCT_PREFIX", ""), transport)
    except (OSError, ValueError, KeyError, IndexError) as e:
        print("App Store ayarı okunamadı:", type(e).__name__)
    if sandbox:
        out["fake"] = FakeVerifier()
    return out
