"""Anonim kullanım ölçümü (v2.50).

Her cihaz rastgele bir kimlikle (aid) oyundaki ilerlemesinin küçük bir görüntüsünü gönderir.
Sunucu her cihazın yalnızca SON görüntüsünü saklar; IP, kullanıcı adı, e-posta ve oyun kaydı tutulmaz.
Görüntü her gönderimde baştan yazıldığı için veri kaybolsa bile geri dönen oyuncular kendiliğinden yeniden sayılır.
Rapor yalnızca UCHARF_ADMIN_KEY ortam değişkeni ayarlıysa ve doğru anahtarla açılır.
"""
import hmac
import json
import re
from statistics import median
from time import time

AID_RE = re.compile(r"^[a-z0-9]{8,32}$")
SPECS = ("gece", "organik", "toptan", "mahalle")
LAYS = ("phone", "mob", "desk")
MAX_ROWS = 200_000
KEEP_DAYS = 365
TUT_STEPS = ["Demirbaş al", "Sipariş ver", "Mağazayı aç", "Personel", "Sevkiyat", "Mağazaya gir",
             "Hız", "Tedarik", "Gelen kutusu", "Hedefler"]

SCHEMA = """CREATE TABLE IF NOT EXISTS metrics(
    aid TEXT PRIMARY KEY, first REAL NOT NULL, updated REAL NOT NULL, data TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS metrics_upd ON metrics(updated);"""


def _int(v, lo, hi, default=0):
    try:
        v = int(v)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, v))


def clean(m):
    """İstemciden gelen görüntüden yalnızca bilinen alanları, sınırlanmış sayılar olarak alır."""
    if not isinstance(m, dict):
        return None
    sp = m.get("sp") if isinstance(m.get("sp"), dict) else {}
    v = str(m.get("v") or "")[:12]
    out = {
        "v": v if re.match(r"^[0-9.]{1,12}$", v) else "",
        "lay": m.get("lay") if m.get("lay") in LAYS else "desk",
        "li": 1 if m.get("li") else 0,          # hesapla mı oynuyor (evet/hayır)
        "ses": _int(m.get("ses"), 0, 100_000),  # oturum sayısı
        "min": _int(m.get("min"), 0, 10_000_000),  # toplam oynama dakikası
        "g": 1 if m.get("g") else 0,            # şirket kuruldu
        "ti": _int(m.get("ti"), -1, len(TUT_STEPS)),  # eğitimde tamamlanan adım sayısı (-1: başlamadı)
        "td": 1 if m.get("td") else 0,          # eğitim bitti
        "st": _int(m.get("st"), 0, 10_000),     # şube sayısı
        "op": _int(m.get("op"), 0, 10_000),     # açık şube sayısı
        "pv": _int(m.get("pv"), 0, 81),         # il sayısı
        "gd": _int(m.get("gd"), 0, 1_000_000),  # oyun günü
        "fo": _int(m.get("fo"), -1, 1_000_000, -1),  # ilk şubenin açıldığı oyun günü (-1: bilinmiyor/yok)
        "sp": {k: _int(sp.get(k), 0, 10_000) for k in SPECS},
        "sb": _int(m.get("sb"), 0, 100_000),    # en uzun giriş serisi
        "wc": _int(m.get("wc"), 0, 100_000),    # kazanılan haftalık meydan okuma
        "ipo": _int(m.get("ipo"), 0, 1000),     # halka arz sayısı
    }
    return out


def put(db, lock, aid, m):
    if not isinstance(aid, str) or not AID_RE.match(aid):
        return False
    data = clean(m)
    if data is None:
        return False
    now = time()
    with lock:
        row = db.execute("SELECT first FROM metrics WHERE aid=?", (aid,)).fetchone()
        if row:
            db.execute("UPDATE metrics SET updated=?, data=? WHERE aid=?", (now, json.dumps(data), aid))
        else:
            if db.execute("SELECT COUNT(*) FROM metrics").fetchone()[0] >= MAX_ROWS:
                return False
            db.execute("INSERT INTO metrics(aid, first, updated, data) VALUES(?,?,?,?)", (aid, now, now, json.dumps(data)))
            if int(now) % 50 == 0:   # ara sıra: 12 aydır görülmeyenleri sil
                db.execute("DELETE FROM metrics WHERE updated<?", (now - KEEP_DAYS * 86400,))
        db.commit()
    return True


def key_ok(cfg_key, given):
    return bool(cfg_key) and bool(given) and hmac.compare_digest(str(cfg_key).encode(), str(given).encode())


def _buckets(vals, edges, labels):
    out = [0] * len(labels)
    for v in vals:
        for i, e in enumerate(edges):
            if v < e:
                out[i] += 1
                break
        else:
            out[-1] += 1
    return list(zip(labels, out))


def _q(vals):
    if not vals:
        return None
    s = sorted(vals)
    return {"p25": s[len(s) // 4], "med": median(s), "p75": s[(len(s) * 3) // 4], "n": len(s)}


def report(db, lock):
    now = time()
    with lock:
        rows = db.execute("SELECT first, updated, data FROM metrics").fetchall()
    R = []
    for f, u, d in rows:
        try:
            x = json.loads(d)
        except ValueError:
            continue
        x["_f"], x["_u"] = f, u
        R.append(x)
    n = len(R)
    act = lambda days: sum(1 for x in R if now - x["_u"] < days * 86400)
    new = lambda days: sum(1 for x in R if now - x["_f"] < days * 86400)
    started = [x for x in R if x["g"]]
    funnel = [("Oyunu açtı", n), ("Şirket kurdu", len(started)),
              ("Dükkân kiraladı", sum(1 for x in R if x["st"] >= 1))]
    for i, name in enumerate(TUT_STEPS):
        funnel.append((f"Eğitim {i + 1}. adım: {name}", sum(1 for x in R if x["td"] or x["ti"] > i)))
    funnel += [("Eğitimi bitirdi", sum(1 for x in R if x["td"])),
               ("İlk şube açık", sum(1 for x in R if x["op"] >= 1)),
               ("2+ şube", sum(1 for x in R if x["st"] >= 2)),
               ("5+ şube", sum(1 for x in R if x["st"] >= 5)),
               ("10+ şube", sum(1 for x in R if x["st"] >= 10)),
               ("15+ şube (halka arza hazır)", sum(1 for x in R if x["st"] >= 15)),
               ("Halka arz yaptı", sum(1 for x in R if x["ipo"] >= 1))]
    sp_tot = {k: sum(x["sp"].get(k, 0) for x in R) for k in SPECS}
    sp_users = sum(1 for x in R if any(x["sp"].values()))
    vers = {}
    for x in R:
        vers[x["v"] or "?"] = vers.get(x["v"] or "?", 0) + 1
    # oturum başına süre: eski görüntülerde oturum yoksa sayılmaz
    played = [x for x in R if x["ses"] > 0]
    return {
        "n": n, "act1": act(1), "act7": act(7), "act30": act(30), "new1": new(1), "new7": new(7),
        "funnel": funnel,
        "first_open_day": _q([x["fo"] for x in R if x["fo"] >= 0]),
        "game_days": _buckets([x["gd"] for x in started], [30, 90, 180, 365, 730],
                              ["0–29 gün", "30–89", "90–179", "180–364", "1–2 yıl", "2+ yıl"]),
        "stores": _buckets([x["st"] for x in started], [1, 2, 5, 10, 15],
                           ["0", "1", "2–4", "5–9", "10–14", "15+"]),
        "spec": {"totals": sp_tot, "users": sp_users, "eligible": sum(1 for x in R if x["op"] >= 1)},
        "streak": _buckets([x["sb"] for x in R if x["g"]], [1, 2, 4, 7, 14],
                           ["0", "1 gün", "2–3", "4–6", "7–13", "14+"]),
        "weekly": {"won1": sum(1 for x in R if x["wc"] >= 1), "won4": sum(1 for x in R if x["wc"] >= 4)},
        "sessions": _buckets([x["ses"] for x in played], [2, 3, 6, 11, 31],
                             ["1 oturum", "2", "3–5", "6–10", "11–30", "31+"]),
        "minutes": _q([x["min"] for x in played]),
        "lay": {k: sum(1 for x in R if x["lay"] == k) for k in LAYS},
        "login": sum(1 for x in R if x["li"]),
        "versions": sorted(vers.items(), key=lambda kv: -kv[1])[:6],
    }


PAGE = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Market Manager · Ölçüm</title>
<style>body{font:14px/1.45 system-ui,sans-serif;background:#0b131b;color:#e8eef5;margin:0;padding:20px;max-width:980px;margin:auto}
h1{font-size:20px}h2{font-size:15px;margin:22px 0 8px;color:#9fd8ff}.mut{color:#8ea3b7}
.k{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}.k div{background:#13202d;border:1px solid #ffffff1a;border-radius:10px;padding:10px}
.k b{display:block;font-size:20px}.k small{color:#8ea3b7}
table{width:100%;border-collapse:collapse;background:#13202d;border-radius:10px;overflow:hidden}td{padding:5px 10px;border-top:1px solid #ffffff12;white-space:nowrap}
td.bar{width:50%}td.bar i{display:block;height:10px;border-radius:5px;background:#57c7ff}td.r{text-align:right;font-variant-numeric:tabular-nums}
input,button{font:inherit;padding:8px 12px;border-radius:8px;border:1px solid #ffffff2a;background:#13202d;color:inherit}button{background:#e5484d;border:0;color:#fff;cursor:pointer}
.note{background:#2a2414;border:1px solid #ffd43b55;border-radius:10px;padding:10px;font-size:12.5px;margin:10px 0}</style></head><body>
<h1>📊 Market Manager · Anonim ölçüm</h1>
<form id="f"><input id="key" type="password" placeholder="Yönetici anahtarı" autocomplete="current-password"> <button>Raporu aç</button> <span id="msg" class="mut"></span></form>
<div id="out"></div>
<script>
const $=s=>document.querySelector(s), pc=(a,b)=>b?Math.round(a/b*100)+"%":"–", fm=n=>n==null?"–":Number(n).toLocaleString("tr-TR");
function tbl(rows,tot){ const mx=Math.max(1,...rows.map(r=>r[1])); return `<table>${rows.map(([l,v])=>`<tr><td>${l}</td><td class="r">${fm(v)}</td><td class="r mut">${pc(v,tot)}</td><td class="bar"><i style="width:${v/mx*100}%"></i></td></tr>`).join("")}</table>`; }
function q(o,u){ return o?`ortanca <b>${fm(o.med)}</b> ${u} <span class="mut">(çeyrekler ${fm(o.p25)} – ${fm(o.p75)}, ${fm(o.n)} oyuncu)</span>`:"<span class='mut'>veri yok</span>"; }
function show(r,persist){ const N=r.n;
  $("#out").innerHTML=`${persist?"":`<div class="note">⚠️ Sunucu verileri kalıcı diskte değil: sunucu yeniden başlayınca sayılar sıfırlanır. Oyuna geri dönen oyuncular kendiliğinden yeniden sayılır, dönmeyenler sayılmaz.</div>`}
  <div class="k"><div><small>Toplam cihaz</small><b>${fm(N)}</b></div><div><small>Son 24 saat aktif</small><b>${fm(r.act1)}</b></div><div><small>Son 7 gün aktif</small><b>${fm(r.act7)}</b></div>
   <div><small>Son 30 gün aktif</small><b>${fm(r.act30)}</b></div><div><small>Yeni (7 gün)</small><b>${fm(r.new7)}</b></div><div><small>Hesapla oynayan</small><b>${pc(r.login,N)}</b></div></div>
  <h2>Oyuncu hunisi: kaç kişi nereye kadar geldi?</h2>${tbl(r.funnel,N)}
  <h2>İlk şube kaçıncı oyun gününde açıldı?</h2><p>${q(r.first_open_day,"gün")}</p>
  <h2>Ulaşılan oyun günü</h2>${tbl(r.game_days,r.game_days.reduce((a,x)=>a+x[1],0))}
  <h2>Şube sayısı</h2>${tbl(r.stores,r.stores.reduce((a,x)=>a+x[1],0))}
  <h2>Şube uzmanlığı</h2><p>Uzmanlık seçen oyuncu: <b>${fm(r.spec.users)}</b> <span class="mut">/ şubesi açık ${fm(r.spec.eligible)} oyuncu (${pc(r.spec.users,r.spec.eligible)})</span></p>
   ${tbl(Object.entries({"🌙 Gece marketi":r.spec.totals.gece,"🥬 Organik":r.spec.totals.organik,"📦 Toptan":r.spec.totals.toptan,"🏘️ Mahalle":r.spec.totals.mahalle}),Object.values(r.spec.totals).reduce((a,b)=>a+b,0))}
  <h2>Giriş serisi (en uzun)</h2>${tbl(r.streak,r.streak.reduce((a,x)=>a+x[1],0))}
   <p>Haftalık meydan okumayı en az 1 kez kazanan: <b>${fm(r.weekly.won1)}</b> · en az 4 kez: <b>${fm(r.weekly.won4)}</b></p>
  <h2>Oturum sayısı</h2>${tbl(r.sessions,r.sessions.reduce((a,x)=>a+x[1],0))}
  <h2>Toplam oynama süresi</h2><p>${q(r.minutes,"dakika")}</p>
  <h2>Cihaz ve sürüm</h2>${tbl([["📱 Telefon",r.lay.phone],["📟 Tablet / dar ekran",r.lay.mob],["🖥️ Masaüstü",r.lay.desk]],N)}
   <p class="mut">Sürümler: ${r.versions.map(([v,c])=>`${v} (${c})`).join(" · ")}</p>`; }
$("#f").onsubmit=async e=>{ e.preventDefault(); $("#msg").textContent="Yükleniyor…";
  const res=await fetch("/api/metrics/report",{headers:{"X-Admin-Key":$("#key").value}}); const j=await res.json().catch(()=>({}));
  if(!res.ok){ $("#msg").textContent=j.error||"Açılamadı"; return; } $("#msg").textContent=""; show(j.report,j.persist); };
</script></body></html>"""
