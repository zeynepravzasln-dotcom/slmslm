# -*- coding: utf-8 -*-
"""
BASSS:)  ->  her dilde "seni seviyorum" yazilarindan olusan kalp

- Sari kutucuga basinca siyah zeminli yeni bir pencere acilir.
- Butun yazilar kalbin icinde 5 kez yazilir, kalp distan ice dogru olusur.
- Yazilar kalbin egrisini takip eder, pembe bir golgeleri vardir.
- Kalp tamamlaninca yazilar parlayarak yanip soner.

Bilgisayarda :  python bas_kalp.py
Telefonda    :  Pydroid 3 (Android) uygulamasinda dosyayi ac ve calistir
"""
import math
import time
import tkinter as tk
import tkinter.font as tkfont

LACIVERT = "#0a1a5c"
SARI = "#ffd400"
SIYAH = "#000000"
KOYU_KIRMIZI = (168, 0, 0)       # yazinin normal rengi
PARLAK = (255, 95, 130)          # yanip sonerken ulastigi renk
GOLGE = (92, 18, 52)             # pembeye kacan golge
GOLGE_PARLAK = (205, 70, 125)    # golgenin parladigi renk

SOZLER = [
    "Seni seviyorum", "I love you", "Je t'aime", "Te amo", "Ich liebe dich",
    "Ti amo", "Eu te amo", "Я тебя люблю", "Σ'αγαπώ", "愛してる",
    "我爱你", "사랑해", "Ik hou van jou", "Jag älskar dig", "Jeg elsker deg",
    "Kocham cię", "Miluji tě", "Szeretlek", "Te iubesc", "Volim te",
    "Обичам те", "Я тебе кохаю", "Nakupenda", "Mahal kita", "Aku cinta kamu",
    "Anh yêu em", "Të dua", "Ég elska þig", "T'estimo", "Maite zaitut",
    "Es tevi mīlu", "Aš tave myliu", "Ľúbim ťa", "Ljubim te", "Те сакам",
    "მიყვარხარ", "Mi amas vin",
]

TEKRAR = 5          # butun yazilar kalbin icinde kac kez yazilsin
SURE_MS = 8000      # kalbin tamamlanma suresi
SATIR = 1.08        # halkalar arasi mesafe (yazi boyunun kati)
BOSLUK = 0.3        # iki yazi arasindaki en az bosluk (yazi boyunun kati)
YANIP_SONME_MS = 1100
P = math.pi


def renk(a, b, t):
    """a ile b arasinda, t (0..1) oraninda karisik renk."""
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ------------------------------------------------------------------ kalp sekli
def nokta(t):
    """Klasik kalp egrisi. x: -16..16, y: -17..12 (yukari pozitif)."""
    return (16 * math.sin(t) ** 3,
            13 * math.cos(t) - 5 * math.cos(2 * t)
            - 2 * math.cos(3 * t) - math.cos(4 * t))


def ic_normal(t):
    """Egrinin o noktasinda kalbin icine bakan birim vektor."""
    ax, ay = nokta(t - 0.002)
    bx, by = nokta(t + 0.002)
    dx, dy = bx - ax, by - ay
    u = math.hypot(dx, dy) or 1.0
    return dy / u, -dx / u


DIS = [nokta(2 * P * i / 240) for i in range(240)]


def kenara_yakin_mi(x, y, d):
    """Nokta kalbin kenarina d'den daha yakinsa True."""
    sinir = (d * 0.97) ** 2
    for px, py in DIS:
        if (x - px) ** 2 + (y - py) ** 2 < sinir:
            return True
    return False


# Kalbin dort yayi; her biri yazi soldan saga, bas asagi olmadan okunacak yonde.
YAYLAR = [
    (1.5 * P, 2 * P, "son"),   # sol ust: sol kenardan ust girintiye
    (0.0, 0.5 * P, "bas"),     # sag ust: ust girintiden sag kenara
    (1.5 * P, P, None),        # sol alt: sol kenardan alt uca
    (P, 0.5 * P, None),        # sag alt: alt uctan sag kenara
]


def ic_yay(yay, d, kay):
    """Kalbin kenarindan d kadar iceride, kenara paralel giden yay."""
    t0, t1, girinti = yay
    # Yaylarin birlestigi yan noktayi halkadan halkaya kaydir (dikisler ust uste gelmesin)
    if t0 == 0.5 * P: t0 += kay
    if t1 == 0.5 * P: t1 += kay
    if t0 == 1.5 * P: t0 -= kay
    if t1 == 1.5 * P: t1 -= kay

    ham, N = [], 44
    if girinti == "bas":
        for i in range(10):
            th = 0.8 * P * i / 10
            ham.append((d * math.sin(th), 5 - d * math.cos(th)))
    for i in range(N + 1):
        t = t0 + (t1 - t0) * i / N
        if abs(math.sin(t)) < 0.03 and math.cos(t) > 0:
            continue                       # girintinin tam ucu
        (x, y), (nx, ny) = nokta(t), ic_normal(t)
        ham.append((x + nx * d, y + ny * d))
    if girinti == "son":
        for i in range(9, -1, -1):
            th = 0.8 * P * i / 10
            ham.append((-d * math.sin(th), 5 - d * math.cos(th)))

    # Yalnizca kenara gercekten d uzaklikta kalan noktalari tut
    en_iyi, simdiki = [], []
    for x, y in ham:
        if not kenara_yakin_mi(x, y, d):
            simdiki.append((x, y))
        elif not girinti:
            if len(simdiki) > len(en_iyi):
                en_iyi = simdiki
            simdiki = []
    if len(simdiki) > len(en_iyi):
        en_iyi = simdiki
    uz = sum(math.dist(en_iyi[i], en_iyi[i - 1]) for i in range(1, len(en_iyi)))
    return {"pts": en_iyi, "uz": uz}


def halkalar(fs):
    """Verilen yazi boyu icin icten disa butun yaylar."""
    yaylar, d, h = [], fs * 0.6, 0
    while d < 12:
        bulundu = False
        for yay in YAYLAR:
            a = ic_yay(yay, d, (h % 3 - 1) * 0.3)
            if len(a["pts"]) > 3 and a["uz"] > fs * 3:
                yaylar.append(a)
                bulundu = True
        if not bulundu:
            break
        d += fs * SATIR
        h += 1
    yaylar.reverse()
    return yaylar


def doldur(yaylar, fs, bosluk, gen):
    """Her yaya kac yazi sigdigini hesapla, toplami dondur."""
    no = toplam = 0
    for a in yaylar:
        dolu, adet = 0.0, 0
        while True:
            g = (gen[(no + adet) % len(gen)] + bosluk) * fs
            if dolu + g > a["uz"]:
                break
            dolu += g
            adet += 1
        a["adet"] = adet
        no += adet
        toplam += adet
    return toplam


def yerlesim(gen):
    """Butun yazilarin tam TEKRAR kez sigdigi yazi boyunu ve yaylari bul."""
    hedef = len(SOZLER) * TEKRAR
    fs = 0.62
    for _ in range(8):
        yaylar = halkalar(fs)
        sigan = doldur(yaylar, fs, BOSLUK, gen)
        if hedef <= sigan <= hedef * 1.07:
            break
        fs *= math.sqrt(sigan / float(hedef)) * (0.985 if sigan < hedef else 0.995)
    while sigan < hedef:
        fs *= 0.97
        yaylar = halkalar(fs)
        sigan = doldur(yaylar, fs, BOSLUK, gen)

    # Kalan bos yeri, yazi aralarini her yerde esit miktarda acarak kapat
    alt, ust = BOSLUK, 2.0
    for _ in range(12):
        orta = (alt + ust) / 2
        if doldur(yaylar, fs, orta, gen) >= hedef:
            alt = orta
        else:
            ust = orta
    fazla = doldur(yaylar, fs, alt, gen) - hedef
    for a in yaylar:                       # artan bir iki yaziyi en icten eksilt
        eksilt = min(fazla, a["adet"])
        a["adet"] -= eksilt
        fazla -= eksilt
    return fs, yaylar


# ------------------------------------------------------------------ pencereler
def pencere_boyutu(pencere):
    """Telefonda tam ekran, bilgisayarda telefon oraninda bir pencere."""
    sw, sh = pencere.winfo_screenwidth(), pencere.winfo_screenheight()
    if sw < sh:                            # dik ekran -> telefon
        return sw, sh
    h = int(sh * 0.85)
    return int(h * 0.6), h


def ilk_pencere():
    basildi = {"deger": False}
    kok = tk.Tk()
    kok.title("BASSS:)")
    w, h = pencere_boyutu(kok)
    kok.geometry("%dx%d" % (w, h))
    kok.configure(bg="#ffffff")

    def bas(_olay=None):
        basildi["deger"] = True
        kok.destroy()

    kutu = tk.Label(
        kok, text="BASSS:)", fg=LACIVERT, bg=SARI,
        font=("Helvetica", -max(28, w // 9), "bold"),
        padx=w // 10, pady=w // 14, cursor="hand2",
    )
    kutu.place(relx=0.5, rely=0.5, anchor="center")
    kutu.bind("<Button-1>", bas)
    kok.mainloop()
    return basildi["deger"]


def kalp_penceresi():
    kok = tk.Tk()
    kok.title("♥")
    w, h = pencere_boyutu(kok)
    kok.geometry("%dx%d" % (w, h))
    kok.configure(bg=SIYAH)
    tuval = tk.Canvas(kok, bg=SIYAH, highlightthickness=0)
    tuval.pack(fill="both", expand=True)

    def baslat():
        W, H = tuval.winfo_width(), tuval.winfo_height()
        birim = min(W / 33.0, H / 31.0)
        cx, cy = W / 2.0, H / 2.0

        olcu = tkfont.Font(family="Helvetica", size=-100, weight="bold")
        gen = [olcu.measure(s) / 100.0 for s in SOZLER]
        fs, yaylar = yerlesim(gen)

        punto = max(6, int(fs * birim))
        yazi_tipi = tkfont.Font(family="Helvetica", size=-punto, weight="bold")
        harf_gen = {}

        def gen_olc(harf):
            if harf not in harf_gen:
                harf_gen[harf] = yazi_tipi.measure(harf)
            return harf_gen[harf]

        # Her yazi icin harflerin konumu ve acisi (icten disa sirayla)
        yazilar, no = [], 0
        for a in yaylar:
            if not a["adet"]:
                continue
            pts = [(cx + x * birim, cy - (y + 2.5) * birim) for x, y in a["pts"]]
            kum = [0.0]
            for i in range(1, len(pts)):
                kum.append(kum[-1] + math.dist(pts[i], pts[i - 1]))
            uz = kum[-1]
            sozler = [SOZLER[(no + n) % len(SOZLER)] for n in range(a["adet"])]
            no += a["adet"]
            dolu = sum(sum(gen_olc(c) for c in s) for s in sozler)
            ara = max(0.0, (uz - dolu) / len(sozler))
            konum, j = ara / 2.0, 0
            for s in sozler:
                harfler = []
                for c in s:
                    g = gen_olc(c)
                    hedef = min(konum + g / 2.0, uz)
                    while j < len(pts) - 2 and kum[j + 1] < hedef:
                        j += 1
                    (x0, y0), (x1, y1) = pts[j], pts[j + 1]
                    oran = (hedef - kum[j]) / ((kum[j + 1] - kum[j]) or 1.0)
                    aci = -math.degrees(math.atan2(y1 - y0, x1 - x0))
                    if c != " ":
                        harfler.append((x0 + (x1 - x0) * oran,
                                        y0 + (y1 - y0) * oran, c, aci))
                    konum += g
                yazilar.append(harfler)
                konum += ara

        yazilar.reverse()                  # distan ice dogru belirsin
        ana = renk(KOYU_KIRMIZI, PARLAK, 0)
        golge = renk(GOLGE, GOLGE_PARLAK, 0)
        adim = max(1, int(SURE_MS / max(len(yazilar), 1)))
        # Golge: yazinin arkasina, yazi boyuyla orantili kaydirilmis pembe kopyalar.
        # Cok kucuk yazida (dusuk cozunurluklu ekran) golge yaziyi bogar, o yuzden cizilmez.
        k = max(1, punto // 9)
        kaymalar = ((-k, -k), (k, -k), (-k, k), (k, k)) if punto >= 10 else ()

        def yanip_son(baslangic=None):
            # 0 -> 1 -> 0: normal renkten parlak renge cikip geri doner, hic sonuklesmez
            if baslangic is None:
                baslangic = time.time()
            t = (time.time() - baslangic) * 1000.0 / YANIP_SONME_MS
            k = (1 - math.cos(2 * P * t)) / 2.0
            tuval.itemconfigure("yazi", fill=renk(KOYU_KIRMIZI, PARLAK, k))
            tuval.itemconfigure("golge", fill=renk(GOLGE, GOLGE_PARLAK, k))
            kok.after(60, yanip_son, baslangic)

        def ciz(i=0):
            if i >= len(yazilar):
                kok.after(600, yanip_son)
                return
            for x, y, c, aci in yazilar[i]:
                for dx, dy in kaymalar:
                    tuval.create_text(x + dx, y + dy, text=c, fill=golge,
                                      font=yazi_tipi, angle=aci, tags="golge")
            for x, y, c, aci in yazilar[i]:
                tuval.create_text(x, y, text=c, fill=ana, font=yazi_tipi,
                                  angle=aci, tags="yazi")
            tuval.tag_lower("golge")
            kok.after(adim, ciz, i + 1)

        ciz()

    kok.after(300, baslat)   # pencere gercek boyutunu alsin diye kisa bekleme
    kok.mainloop()


if __name__ == "__main__":
    if ilk_pencere():
        kalp_penceresi()