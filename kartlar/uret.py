"""Profil README'sindeki proje kartlarını üretir.

Kullanım: python kartlar/uret.py [dal]   (Pillow ve Windows'ta Segoe UI gerekir)
Her kart için açık ve koyu temada birer SVG yazar, README'deki KART bloklarını yeniler.
Amblemler: Phosphor Icons (MIT); kurt amblemi gokturk-bypass deposundan (GokturkFK). Teknoloji logoları: Simple Icons (CC0); iki genel simge Phosphor Icons.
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
G, Y, BOSLUK = 400, 181, 6  # BOSLUK: kartın altındaki saydam pay (telefonda kartlar bitişmesin)

ACIK = dict(zemin="#FFFFFF", cerceve="#D1D9E0", baslik="#1F2328", metin="#59636E", vurgu="#0B6B4F", kutu="#123F31", amblem="#FFFFFF")
KOYU = dict(zemin="#151B23", cerceve="#3D444D", baslik="#F0F6FC", metin="#9198A1", vurgu="#56C596", kutu="#1C4D3D", amblem="#EAF6F1")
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
    "Linux": ("linux", None, None), "Bash": ("gnubash", "#3B8A1E", "#6CCB4A"),
    "Wireshark": ("wireshark", "#1679A7", "#4FB0DC"), "Cloudflare": ("cloudflare", "#E06C10", "#F79A4A"),
    "GitHub Actions": ("githubactions", "#2088FF", "#5EA9FF"),
    "IDS / IPS": ("shield-check", "#0B6B4F", "#56C596"), "IBM System x": ("hard-drives", "#1F5FBF", "#7DA7F0"),
    "MCP": ("modelcontextprotocol", None, None),
}
GOKTURK = "https://github.com/GokturkFK"
# dosya, alan, ad, durum, kullanılabilir mi, açıklama, teknolojiler, bağlantı
CALISILAN = [
    ("otuken", "Oyun", "Ötüken", "iOS'ta yayında", True,
     "Göktürk döneminde geçen tarihî yönetim ve strateji oyunu. Android sürümü hazırlanıyor.",
     ["TypeScript", "React", "Capacitor"], "https://apps.apple.com/tr/app/id6840317157"),
    ("isg", "Kurumsal SaaS", "İSG Platformu", "Geliştiriliyor", False,
     "Çok kiracılı iş sağlığı ve güvenliği yönetimi: web paneli ve mobil saha uygulaması.",
     ["Next.js", "Expo", "PostgreSQL"], GOKTURK),
    ("dershane", "Eğitim SaaS", "Dershane ve Öğrenci Koçluğu", "Geliştiriliyor", False,
     "Kurum, koç, öğrenci ve velileri aynı akışta buluşturan eğitim platformu.",
     ["NestJS", "Next.js", "Flutter", "Redis"], GOKTURK),
    ("iskur", "Üniversite", "İŞKUR Görev Takip", "Demo aşamasında", True,
     "Hoca ile öğrenci arasında görev, aylık çalışma planı ve puantaj takibi.",
     ["ASP.NET Core", "Docker"], None),
    ("strateji", "Oyun", "Yeni mobil strateji oyunu", "Erken aşama", False,
     "Ortak simülasyon çekirdeği ve yetkili sunucu üzerine kurulan çevrim içi oyun.",
     ["Unity", "C#"], None),
    ("unsw", "Büyük veri", "Ağ Saldırısı Tespiti", "Ders projesi", False,
     "UNSW-NB15 ağ kayıtlarında saldırı analizi. Ekipte Spark analizini üstleniyorum.",
     ["Apache Spark", "Python"], None),
]
GUVENLIK = [
    ("mesh", "Aldatma teknolojisi", "gokturk-deception-mesh", "v0.1.0", True,
     "Sahte kimlik bilgisi eker; saldırgan kullandığı anda SOC'a alarm düşer. Air-gapped çalışır.",
     ["Go", "NATS", "PostgreSQL"], GOKTURK + "/gokturk-deception-mesh"),
    ("gokkalkan", "Yapay zekâ güvenliği", "gokkalkan", "Çalışır durumda", True,
     "Yapay zekâ ajanlarının yetkisiz çıkışını ve zehirli araç çağrılarını çalışma anında keser.",
     ["Go", "MCP", "PostgreSQL"], GOKTURK + "/gokkalkan"),
    ("gokzincir", "Kimlik güvenliği", "gokzincir", "Çalışır durumda", True,
     "Servis hesabı ele geçerse saldırganın nerelere ulaşabileceğini grafikle gösterir.",
     ["Go", "PostgreSQL", "Docker"], GOKTURK + "/gokzincir"),
    ("av", "Otomotiv güvenliği", "gokturk-av", "v0.2.0", True,
     "Otonom araçlar için siber güvenlik testi ve ISO/SAE 21434 risk raporlaması.",
     ["Python", "Streamlit", "SQLite"], GOKTURK + "/gokturk-av"),
    ("honeypot", "Aktif savunma", "gokturk-honeypot-soc", "Tamamlandı", True,
     "SSH, FTP, MySQL ve web tuzaklarına gelen saldırıları canlı SOC panelinde sınıflandırır.",
     ["Python", "Streamlit", "SQLite"], GOKTURK + "/gokturk-honeypot-soc"),
    ("bypass", "Güvenlik araştırması", "gokturk-bypass", "Araştırma", False,
     "İzin verilen hedeflerde WAF ve CDN korumasının atlatılıp atlatılamadığını kanıtlar.",
     ["Python"], GOKTURK + "/gokturk-bypass"),
]

# dosya, alan, başlık, teknolojiler (3 sütun x 2 satır)
TEKNOLOJI = [
    ("tekno_guvenlik", "Tespit, analiz ve otomasyon", "Güvenlik ve ağ",
     ["Python", "Go", "Bash", "Linux", "Wireshark", "IDS / IPS"]),
    ("tekno_sunucu", "API, veritabanı ve mesajlaşma", "Sunucu ve veri",
     ["ASP.NET Core", "NestJS", "PostgreSQL", "Redis", "NATS", "Apache Spark"]),
    ("tekno_arayuz", "Panel, site ve telefon uygulaması", "Web ve mobil",
     ["TypeScript", "React", "Next.js", "Flutter", "Expo", "Capacitor"]),
    ("tekno_altyapi", "Oyun motoru, dağıtım ve donanım", "Oyun ve altyapı",
     ["Unity", "C#", "Docker", "Cloudflare", "GitHub Actions", "IBM System x"]),
]
# dosya, alan, başlık, [(sertifika, kurum, tarih)]
SERTIFIKA = [
    ("sertifika_guvenlik", "4 sertifika", "Siber güvenlik", [
        ("IBM Ethical Hacking with Open Source Tools", "IBM / Coursera", "Nisan 2026"),
        ("Python for Cybersecurity Specialization", "Infosec / Coursera", "Mart 2026"),
        ("IBM Generative AI for Cybersecurity Professionals", "IBM / Coursera", "Mart 2026"),
        ("Google Cybersecurity Professional Certificate", "Google / Coursera", "Şubat 2026")]),
    ("sertifika_temel", "3 sertifika", "Ağ, sistem ve yapay zekâ", [
        ("Yapay Zekâ Uzmanlık Programı Temel Eğitimi", "T.C. Sanayi ve Teknoloji Bakanlığı", "Şubat 2026"),
        ("The Bits and Bytes of Computer Networking", "Google / Coursera", "Şubat 2026"),
        ("Operating Systems and You: Becoming a Power User", "Google / Coursera", "Şubat 2026")]),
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


def logo_ciz(t, x, y, koyu):
    """Logo ve adını çizer; y yazının taban çizgisidir."""
    logo, acik, koyu_renk = TEKNO[t]
    r = KOYU if koyu else ACIK
    renk = (koyu_renk if koyu else acik) or r["baslik"]
    olcek = .0703 if logo in ("shield-check", "hard-drives") else .75
    return (f'<g transform="translate({x:.1f} {y-13.5}) scale({olcek})" fill="{renk}">{ic(f"logo/{logo}.svg")}</g>'
            f'<text x="{x+25:.1f}" y="{y}" font-size="13" fill="{r["baslik"]}">{escape(t)}</text>')


def govde(dosya, alan, ad, yukseklik, koyu):
    """Bütün kartların ortak üst kısmı: çerçeve, çizim, alan ve ad."""
    r = KOYU if koyu else ACIK
    # Phosphor 256x256; kurt amblemi 64 birim genişliğinde
    yer = "translate(27.5 23) scale(.5156)" if dosya == "otuken" else "translate(28.5 26.5) scale(.1211)"
    assert en(ad, 18, True) <= G - 108, ad
    tum = yukseklik + BOSLUK
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{G}" height="{tum}" viewBox="0 0 {G} {tum}" role="img" '
            f'aria-label="{escape(ad)}" font-family="-apple-system,\'Segoe UI\',Roboto,Helvetica,Arial,sans-serif">',
            f'<rect x=".5" y=".5" width="{G-1}" height="{yukseklik-1}" rx="10" fill="{r["zemin"]}" stroke="{r["cerceve"]}"/>',
            f'<rect x="20" y="18" width="48" height="48" rx="11" fill="{r["kutu"]}"/>',
            f'<g transform="{yer}" fill="{r["amblem"]}">{ic(f"amblem/{dosya}.svg").replace("currentColor", r["amblem"])}</g>',
            f'<text x="82" y="36" font-size="13" fill="{r["metin"]}">{escape(alan)}</text>',
            f'<text x="82" y="60" font-size="18" font-weight="600" fill="{r["baslik"]}">{escape(ad)}</text>']


def tekno_kart(k, koyu):
    dosya, alan, ad, liste = k
    p = govde(dosya, alan, ad, 156, koyu)
    for i, t in enumerate(liste):
        assert en(t, 13) + 25 <= 122, t
        p.append(logo_ciz(t, 20 + i % 3 * 124, 104 + i // 3 * 32, koyu))
    return "\n".join(p + ["</svg>", ""])


def sertifika_kart(k, koyu):
    dosya, alan, ad, liste = k
    r = KOYU if koyu else ACIK
    p = govde(dosya, alan, ad, 284, koyu)
    for i, (sertifika, kurum, tarih) in enumerate(liste):
        y = 104 + i * 48
        assert en(sertifika, 14, True) <= G - 36, sertifika
        p.append(f'<text x="20" y="{y}" font-size="14" font-weight="600" fill="{r["baslik"]}">{escape(sertifika)}</text>'
                 f'<text x="20" y="{y+19}" font-size="13" fill="{r["metin"]}">{escape(kurum)}</text>'
                 f'<text x="{G-20}" y="{y+19}" text-anchor="end" font-size="13" fill="{r["metin"]}">{escape(tarih)}</text>')
    return "\n".join(p + ["</svg>", ""])


def kart(k, koyu):
    dosya, alan, ad, durum, hazir, aciklama, tekno, _ = k
    r = KOYU if koyu else ACIK
    satirlar = satirla(aciklama, 14.5, G - 40)
    assert len(satirlar) <= 2, (ad, satirlar)
    p = govde(dosya, alan, ad, Y, koyu)
    p.append(f'<text x="{G-20}" y="36" text-anchor="end" font-size="13" fill="{r["metin"]}">{escape(durum)}</text>')
    # dolu nokta: kullanılabilir, halka: sürüyor
    x = G - 20 - en(durum, 13) - 9
    p.append(f'<circle cx="{x:.1f}" cy="31.5" r="3.5" fill="{r["vurgu"] if hazir else "none"}" stroke="{r["vurgu"]}" stroke-width="1.5"/>')
    for i, s in enumerate(satirlar):
        p.append(f'<text x="20" y="{98+i*21}" font-size="14.5" fill="{r["metin"]}">{escape(s)}</text>')
    x = 20
    for t in tekno:
        p.append(logo_ciz(t, x, 157.5, koyu))
        x += 25 + en(t, 13) + 16
    assert x - 16 <= G - 16, (ad, x)
    return "\n".join(p + ["</svg>", ""])


def resim(dosya, alt):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{ADRES}/{dosya}-koyu.svg">'
            f'<img src="{ADRES}/{dosya}-acik.svg" width="412" alt="{escape(alt)}"></picture>')


def proje_resmi(k):
    dosya, _, ad, durum, _, aciklama, tekno, bag = k
    g = resim(dosya, f"{ad} ({durum}): {aciklama} Teknolojiler: {', '.join(tekno)}.")
    return f'<a href="{bag}">{g}</a>' if bag else g


def tekno_resmi(k):
    return resim(k[0], f"{k[2]}: {', '.join(k[3])}")


def sertifika_resmi(k):
    return resim(k[0], f"{k[2]}: " + "; ".join(f"{a} ({b}, {c})" for a, b, c in k[3]))


BLOKLAR = [
    ("CALISILAN", CALISILAN, kart, proje_resmi),
    ("GUVENLIK", GUVENLIK, kart, proje_resmi),
    ("TEKNOLOJI", TEKNOLOJI, tekno_kart, tekno_resmi),
    ("SERTIFIKA", SERTIFIKA, sertifika_kart, sertifika_resmi),
]

if __name__ == "__main__":
    s = README.read_bytes().decode("utf-8")
    for ad, liste, ciz, html in BLOKLAR:
        for k in liste:
            for koyu in (False, True):
                (KOK / f"{k[0]}-{'koyu' if koyu else 'acik'}.svg").write_text(ciz(k, koyu), encoding="utf-8", newline="\n")
        bas, son = f"<!-- KART:{ad} -->", f"<!-- /KART:{ad} -->"
        i, j = s.index(bas) + len(bas), s.index(son)
        s = s[:i] + '\n<p align="center">\n' + "\n".join("  " + html(k) for k in liste) + "\n</p>\n" + s[j:]
    README.write_bytes(s.encode("utf-8"))
