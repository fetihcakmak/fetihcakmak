"""Profil README'sindeki proje kartlarını üretir.

Kullanım: python kartlar/uret.py [dal]   (Pillow ve Windows'ta Segoe UI gerekir)
Her kart için açık ve koyu temada birer SVG yazar, README'deki KART bloklarını yeniler.
Proje simgeleri: Phosphor Icons (MIT). Teknoloji logoları: Simple Icons (CC0).
"""
import re
import sys
from html import escape
from pathlib import Path
from PIL import ImageFont

KOK = Path(__file__).resolve().parent
README = KOK.parent / "README.md"
DAL = sys.argv[1] if len(sys.argv) > 1 else "main"
ADRES = f"https://raw.githubusercontent.com/fetihcakmak/fetihcakmak/{DAL}/kartlar"
G, Y, BOSLUK = 400, 172, 6  # BOSLUK: kartın altındaki saydam pay (telefonda kartlar bitişmesin)

ACIK = dict(zemin="#FFFFFF", cerceve="#D1D9E0", baslik="#1F2328", metin="#59636E", vurgu="#0B6B4F")
KOYU = dict(zemin="#151B23", cerceve="#3D444D", baslik="#F0F6FC", metin="#9198A1", vurgu="#56C596")
# teknoloji: (logo dosyası, açık temada renk, koyu temada renk); None = yazı rengi
TEKNO = {
    "TypeScript": ("typescript", "#3178C6", "#5A9BE0"), "React": ("react", "#0E8FB5", "#61DAFB"),
    "Capacitor": ("capacitor", "#119EFF", "#53B9FF"), "Next.js": ("nextdotjs", None, None),
    "Expo": ("expo", None, None), "PostgreSQL": ("postgresql", "#4169E1", "#7E9BF0"),
    "NestJS": ("nestjs", "#E0234E", "#F0597B"), "Flutter": ("flutter", "#02569B", "#54C5F8"),
    "Redis": ("redis", "#D9281F", "#FF6A5E"), "ASP.NET Core": ("dotnet", "#512BD4", "#A08BF0"), "C#": ("dotnet", "#512BD4", "#A08BF0"),
    "Docker": ("docker", "#2496ED", "#55B0F5"), "Unity": ("unity", None, None),
    "Apache Spark": ("apachespark", "#E25A1C", "#F28550"), "Python": ("python", "#3776AB", "#6FA8D6"),
    "Go": ("go", "#0092B3", "#29C5E6"), "NATS": ("natsdotio", "#1E94C9", "#4DBBEB"),
    "Streamlit": ("streamlit", "#FF4B4B", "#FF7070"), "SQLite": ("sqlite", "#0F6A93", "#5FB4DA"),
    "MCP": ("modelcontextprotocol", None, None),
}
GOKTURK = "https://github.com/GokturkFK"
# dosya, simge, alan, ad, durum, kullanılabilir mi, açıklama, teknolojiler, bağlantı
CALISILAN = [
    ("otuken", "horse", "Oyun", "Ötüken", "iOS'ta yayında", True,
     "Göktürk döneminde geçen tarihî yönetim ve strateji oyunu. Android sürümü hazırlanıyor.",
     ["TypeScript", "React", "Capacitor"], "https://apps.apple.com/tr/app/id6840317157"),
    ("isg", "hard-hat", "Kurumsal SaaS", "İSG Platformu", "Geliştiriliyor", False,
     "Çok kiracılı iş sağlığı ve güvenliği yönetimi: web paneli ve mobil saha uygulaması.",
     ["Next.js", "Expo", "PostgreSQL"], GOKTURK),
    ("dershane", "graduation-cap", "Eğitim SaaS", "Dershane ve Öğrenci Koçluğu", "Geliştiriliyor", False,
     "Kurum, koç, öğrenci ve velileri aynı akışta buluşturan eğitim platformu.",
     ["NestJS", "Next.js", "Flutter", "Redis"], GOKTURK),
    ("iskur", "clipboard-text", "Üniversite", "İŞKUR Görev Takip", "Demo aşamasında", True,
     "Hoca ile öğrenci arasında görev, aylık çalışma planı ve puantaj takibi.",
     ["ASP.NET Core", "Docker"], None),
    ("strateji", "castle-turret", "Oyun", "Yeni mobil strateji oyunu", "Erken aşama", False,
     "Ortak simülasyon çekirdeği ve yetkili sunucu üzerine kurulan çevrim içi oyun.",
     ["Unity", "C#"], None),
    ("unsw", "pulse", "Büyük veri", "Ağ Saldırısı Tespiti", "Ders projesi", False,
     "UNSW-NB15 ağ kayıtlarında saldırı analizi. Ekipte Spark analizini üstleniyorum.",
     ["Apache Spark", "Python"], None),
]
GUVENLIK = [
    ("mesh", "fingerprint", "Aldatma teknolojisi", "gokturk-deception-mesh", "v0.1.0", True,
     "Sahte kimlik bilgisi eker; saldırgan kullandığı anda SOC'a alarm düşer. Air-gapped çalışır.",
     ["Go", "NATS", "PostgreSQL"], GOKTURK + "/gokturk-deception-mesh"),
    ("gokkalkan", "robot", "Yapay zekâ güvenliği", "gokkalkan", "Çalışır durumda", True,
     "Yapay zekâ ajanlarının yetkisiz çıkışını ve zehirli araç çağrılarını çalışma anında keser.",
     ["Go", "MCP", "PostgreSQL"], GOKTURK + "/gokkalkan"),
    ("gokzincir", "graph", "Kimlik güvenliği", "gokzincir", "Çalışır durumda", True,
     "Servis hesabı ele geçerse saldırganın nerelere ulaşabileceğini grafikle gösterir.",
     ["Go", "PostgreSQL", "Docker"], GOKTURK + "/gokzincir"),
    ("av", "car-profile", "Otomotiv güvenliği", "gokturk-av", "v0.2.0", True,
     "Otonom araçlar için siber güvenlik testi ve ISO/SAE 21434 risk raporlaması.",
     ["Python", "Streamlit", "SQLite"], GOKTURK + "/gokturk-av"),
    ("honeypot", "bug-beetle", "Aktif savunma", "gokturk-honeypot-soc", "Tamamlandı", True,
     "SSH, FTP, MySQL ve web tuzaklarına gelen saldırıları canlı SOC panelinde sınıflandırır.",
     ["Python", "Streamlit", "SQLite"], GOKTURK + "/gokturk-honeypot-soc"),
    ("bypass", "wall", "Güvenlik araştırması", "gokturk-bypass", "Araştırma", False,
     "İzin verilen hedeflerde WAF ve CDN korumasının atlatılıp atlatılamadığını kanıtlar.",
     ["Python"], GOKTURK + "/gokturk-bypass"),
]


def en(metin, boy, kalin=False):
    yazi = ImageFont.truetype("seguisb.ttf" if kalin else "segoeui.ttf", 100)
    return yazi.getlength(metin) * boy / 100 * 1.07  # başka sistem yazı tipleri için pay


def satirla(metin, boy, azami):
    satirlar, simdi = [], ""
    for k in metin.split():
        if simdi and en(f"{simdi} {k}", boy) > azami:
            satirlar.append(simdi)
            simdi = k
        else:
            simdi = f"{simdi} {k}".strip()
    return satirlar + [simdi]


def ic(yol):
    """SVG dosyasının path içeriğini döndürür."""
    return "".join(re.findall(r"<path[^>]*/>", (KOK / yol).read_text(encoding="utf-8")))


def kart(k, koyu):
    dosya, simge, alan, ad, durum, hazir, aciklama, tekno, _ = k
    r = KOYU if koyu else ACIK
    satirlar = satirla(aciklama, 14.5, G - 40)
    assert len(satirlar) <= 2, (ad, satirlar)
    assert en(ad, 18, True) <= G - 100, ad
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{G}" height="{Y+BOSLUK}" viewBox="0 0 {G} {Y+BOSLUK}" role="img" '
         f'aria-label="{escape(ad)}" font-family="-apple-system,\'Segoe UI\',Roboto,Helvetica,Arial,sans-serif">',
         f'<rect x=".5" y=".5" width="{G-1}" height="{Y-1}" rx="10" fill="{r["zemin"]}" stroke="{r["cerceve"]}"/>',
         f'<g transform="translate(17 15) scale(.1875)" fill="{r["vurgu"]}">{ic(f"simge/{simge}.svg")}</g>',
         f'<text x="78" y="33" font-size="13" fill="{r["metin"]}">{escape(alan)}</text>',
         f'<text x="78" y="56" font-size="18" font-weight="600" fill="{r["baslik"]}">{escape(ad)}</text>',
         f'<text x="{G-20}" y="33" text-anchor="end" font-size="13" fill="{r["metin"]}">{escape(durum)}</text>']
    # dolu nokta: kullanılabilir, halka: sürüyor
    x = G - 20 - en(durum, 13) - 9
    p.append(f'<circle cx="{x:.1f}" cy="28.5" r="3.5" fill="{r["vurgu"] if hazir else "none"}" stroke="{r["vurgu"]}" stroke-width="1.5"/>')
    for i, s in enumerate(satirlar):
        p.append(f'<text x="20" y="{87+i*21}" font-size="14.5" fill="{r["metin"]}">{escape(s)}</text>')
    x = 20
    for t in tekno:
        logo, acik, koyu_renk = TEKNO[t]
        renk = (koyu_renk if koyu else acik) or r["baslik"]
        p.append(f'<g transform="translate({x:.1f} 135) scale(.75)" fill="{renk}">{ic(f"logo/{logo}.svg")}</g>'
                 f'<text x="{x+25:.1f}" y="148.500" font-size="13" fill="{r["baslik"]}">{escape(t)}</text>')
        x += 25 + en(t, 13) + 16
    assert x - 16 <= G - 16, (ad, x)
    return "\n".join(p + ["</svg>", ""])


def blok(kartlar):
    c = ['<p align="center">']
    for k in kartlar:
        dosya, ad, durum, aciklama, tekno, bag = k[0], k[3], k[4], k[6], k[7], k[8]
        alt = escape(f"{ad} ({durum}): {aciklama} Teknolojiler: {', '.join(tekno)}.")
        g = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{ADRES}/{dosya}-koyu.svg">'
             f'<img src="{ADRES}/{dosya}-acik.svg" width="412" alt="{alt}"></picture>')
        c.append(f'  <a href="{bag}">{g}</a>' if bag else f"  {g}")
    return "\n".join(c + ["</p>"])


if __name__ == "__main__":
    for k in CALISILAN + GUVENLIK:
        for koyu in (False, True):
            (KOK / f"{k[0]}-{'koyu' if koyu else 'acik'}.svg").write_text(kart(k, koyu), encoding="utf-8", newline="\n")
    s = README.read_bytes().decode("utf-8")
    for ad, liste in (("CALISILAN", CALISILAN), ("GUVENLIK", GUVENLIK)):
        bas, son = f"<!-- KART:{ad} -->", f"<!-- /KART:{ad} -->"
        i, j = s.index(bas) + len(bas), s.index(son)
        s = s[:i] + "\n" + blok(liste) + "\n" + s[j:]
    README.write_bytes(s.encode("utf-8"))
