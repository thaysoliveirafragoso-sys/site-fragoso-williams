"""Gera as ilustrações do site (SVG -> WebP) com Playwright. Uso: python3 tools/ilustracoes.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import io

OUT = Path(__file__).resolve().parent.parent / "static" / "img" / "ilu"
OUT.mkdir(parents=True, exist_ok=True)
N, N2, G, G2, CR, W = "#03263B", "#0E3D5E", "#D8C87A", "#C9B66A", "#F5F1E6", "#FFFFFF"
LI, BL, CO, TE = "#87FF00", "#6FA8DC", "#E07A5F", "#2A9D8F"

def frame(inner, a=N, b="#0B4A70", dark=True):
    deco = (f'<circle cx="1050" cy="90" r="220" fill="{W}" opacity=".05"/>'
            f'<circle cx="120" cy="620" r="260" fill="{W}" opacity=".04"/>'
            f'<circle cx="980" cy="560" r="90" fill="{G}" opacity=".10"/>') if dark else \
           (f'<circle cx="1050" cy="90" r="220" fill="{N}" opacity=".05"/>'
            f'<circle cx="120" cy="620" r="260" fill="{N}" opacity=".04"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
<linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9DC98"/><stop offset="1" stop-color="{G2}"/></linearGradient></defs>
<rect width="1200" height="675" fill="url(#bg)"/>{deco}
<ellipse cx="600" cy="590" rx="360" ry="26" fill="#000" opacity=".18"/>{inner}</svg>'''

def doc(x, y, w=230, h=300, lines=6, fill=W):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}"/>'
    for i in range(lines):
        s += f'<rect x="{x+28}" y="{y+50+i*34}" width="{w-56 - (60 if i%3==2 else 0)}" height="12" rx="6" fill="#C9D3DB"/>'
    return s

ILU = {
"acao-contra-plano": frame(f'''{doc(690,170,240,320)}<rect x="718" y="196" width="90" height="16" rx="8" fill="{G2}"/>
<rect x="420" y="190" width="14" height="360" rx="7" fill="url(#gd)"/><rect x="330" y="540" width="194" height="26" rx="13" fill="url(#gd)"/>
<rect x="250" y="210" width="354" height="12" rx="6" fill="url(#gd)"/><circle cx="427" cy="196" r="20" fill="{G}"/>
<path d="M270 222 L220 380 M270 222 L320 380" stroke="{G}" stroke-width="4"/><path d="M200 380 Q270 440 340 380 Z" fill="{G}"/>
<path d="M584 222 L534 360 M584 222 L634 360" stroke="{G}" stroke-width="4"/><path d="M514 360 Q584 420 654 360 Z" fill="{G}"/>
<circle cx="860" cy="440" r="40" fill="{TE}"/><path d="M843 440 h34 M860 423 v34" stroke="{W}" stroke-width="9" stroke-linecap="round"/>'''),
"medicamento": frame(f'''<g transform="rotate(-28 430 360)"><rect x="300" y="300" width="270" height="110" rx="55" fill="{W}"/><path d="M435 300 h80 a55 55 0 0 1 0 110 h-80 z" fill="{CO}"/></g>
<g transform="rotate(22 760 300)"><rect x="660" y="250" width="200" height="84" rx="42" fill="{G}"/><path d="M760 250 h58 a42 42 0 0 1 0 84 h-58 z" fill="{BL}"/></g>
<rect x="640" y="380" width="250" height="160" rx="18" fill="#D9E2EA"/>{''.join(f'<circle cx="{680+i*58}" cy="{430+j*60}" r="20" fill="{W}" stroke="#AEBBC6" stroke-width="3"/>' for i in range(4) for j in range(2))}
<rect x="250" y="440" width="110" height="140" rx="14" fill="{TE}"/><rect x="262" y="420" width="86" height="34" rx="8" fill="{W}"/><rect x="270" y="490" width="70" height="40" rx="6" fill="{W}" opacity=".85"/>'''),
"cirurgia": frame(f'''<rect x="590" y="60" width="20" height="110" fill="#8FA2B0"/><ellipse cx="600" cy="230" rx="250" ry="80" fill="#D9E2EA"/>
<ellipse cx="600" cy="245" rx="220" ry="58" fill="#EEF3F6"/>{''.join(f'<circle cx="{x}" cy="{y}" r="30" fill="#FFF7C2"/><circle cx="{x}" cy="{y}" r="16" fill="{W}"/>' for x,y in ((500,238),(600,226),(700,238),(550,272),(650,272)))}
<path d="M600 300 L470 560 H730 Z" fill="#FFF7C2" opacity=".14"/>
<rect x="330" y="470" width="540" height="40" rx="14" fill="{TE}"/><rect x="360" y="510" width="16" height="70" fill="#8FA2B0"/><rect x="824" y="510" width="16" height="70" fill="#8FA2B0"/>
<rect x="890" y="330" width="190" height="130" rx="12" fill="#0A1C2A" stroke="#8FA2B0" stroke-width="4"/><path d="M905 400 h40 l15 -35 l20 65 l16 -45 l12 15 h52" stroke="{LI}" stroke-width="5" fill="none" stroke-linejoin="round"/>'''),
"exame": frame(f'''<circle cx="560" cy="330" r="200" fill="#D9E2EA"/><circle cx="560" cy="330" r="118" fill="{N2}"/><circle cx="560" cy="330" r="96" fill="#0A1C2A"/>
<rect x="420" y="410" width="560" height="44" rx="16" fill="{W}"/><rect x="520" y="454" width="24" height="120" fill="#8FA2B0"/><rect x="880" y="454" width="24" height="120" fill="#8FA2B0"/>
<rect x="660" y="140" width="160" height="10" rx="5" fill="{BL}" opacity=".7"/><rect x="250" y="150" width="120" height="160" rx="12" fill="{W}"/>
<path d="M275 260 q35 -80 70 0" stroke="{BL}" stroke-width="6" fill="none"/><circle cx="310" cy="200" r="22" fill="none" stroke="{TE}" stroke-width="6"/>'''),
"tea": frame(f'''<rect x="300" y="420" width="150" height="150" rx="16" fill="{CO}"/><rect x="460" y="420" width="150" height="150" rx="16" fill="{BL}"/><rect x="380" y="260" width="150" height="150" rx="16" fill="{G}"/>
<rect x="620" y="420" width="150" height="150" rx="16" fill="{TE}"/><rect x="540" y="260" width="150" height="150" rx="16" fill="#B388EB"/>
<text x="375" y="525" font-family="Georgia,serif" font-size="90" font-weight="700" fill="{W}" text-anchor="middle">A</text>
<text x="455" y="365" font-family="Georgia,serif" font-size="90" font-weight="700" fill="{N}" text-anchor="middle">B</text>
<text x="535" y="525" font-family="Georgia,serif" font-size="90" font-weight="700" fill="{W}" text-anchor="middle">C</text>
<path d="M800 230 c40 -60 120 -60 120 0 s-80 60 -120 0 s-120 -60 -120 0 s80 60 120 0z" fill="none" stroke="{G}" stroke-width="18" transform="translate(70 30)"/>'''),
"home-care": frame(f'''<path d="M330 330 L560 150 L790 330 V560 H330 Z" fill="{CR}"/><path d="M300 345 L560 140 L820 345" fill="none" stroke="{G}" stroke-width="26" stroke-linejoin="round" stroke-linecap="round"/>
<rect x="510" y="440" width="100" height="120" rx="8" fill="{N2}"/><rect x="390" y="380" width="80" height="70" rx="6" fill="#BFD6E6"/>
<circle cx="680" cy="410" r="58" fill="{TE}"/><path d="M652 410 h56 M680 382 v56" stroke="{W}" stroke-width="14" stroke-linecap="round"/>
<rect x="900" y="190" width="10" height="380" fill="#8FA2B0"/><rect x="860" y="190" width="90" height="10" rx="5" fill="#8FA2B0"/><path d="M870 205 h50 v70 q-25 25 -50 0z" fill="{BL}" opacity=".9"/>'''),
"urgencia": frame(f'''<circle cx="470" cy="340" r="190" fill="{CO}"/><path d="M410 340 h120 M470 280 v120" stroke="{W}" stroke-width="46" stroke-linecap="round"/>
<circle cx="800" cy="360" r="140" fill="{W}"/><circle cx="800" cy="360" r="122" fill="none" stroke="{N}" stroke-width="10"/>
<path d="M800 360 V270 M800 360 L860 395" stroke="{N}" stroke-width="12" stroke-linecap="round"/>
<text x="800" y="460" font-family="Georgia,serif" font-size="44" font-weight="700" fill="{CO}" text-anchor="middle">24h</text>'''),
"tratamento": frame(f'''<rect x="300" y="390" width="520" height="70" rx="16" fill="{W}"/><rect x="300" y="330" width="40" height="230" rx="10" fill="#8FA2B0"/><rect x="780" y="360" width="40" height="200" rx="10" fill="#8FA2B0"/>
<rect x="350" y="350" width="150" height="50" rx="20" fill="#BFD6E6"/><rect x="330" y="460" width="470" height="20" fill="#D9E2EA"/>
<rect x="880" y="140" width="12" height="430" fill="#8FA2B0"/><rect x="840" y="140" width="92" height="10" rx="5" fill="#8FA2B0"/>
<path d="M850 160 h62 v100 q-31 35 -62 0z" fill="{G}" opacity=".95"/><path d="M881 275 C881 340 820 330 760 380" stroke="#D9E2EA" stroke-width="5" fill="none"/>
<circle cx="640" cy="250" r="62" fill="{TE}"/><path d="M610 250 h60 M640 220 v60" stroke="{W}" stroke-width="14" stroke-linecap="round"/>'''),
"faixa-etaria": frame(f'''<rect x="270" y="150" width="360" height="380" rx="20" fill="{W}"/><rect x="270" y="150" width="360" height="90" rx="20" fill="{CO}"/><rect x="270" y="210" width="360" height="30" fill="{CO}"/>
<rect x="330" y="120" width="20" height="70" rx="10" fill="{N2}"/><rect x="550" y="120" width="20" height="70" rx="10" fill="{N2}"/>
<text x="450" y="440" font-family="Georgia,serif" font-size="170" font-weight="700" fill="{N}" text-anchor="middle">59</text>
<path d="M690 500 L780 430 L850 455 L960 300" stroke="{G}" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M915 300 h50 v50" stroke="{G}" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'''),
"idoso": frame(f'''<circle cx="470" cy="230" r="56" fill="{CR}"/><path d="M390 560 V360 q0 -60 80 -60 q80 0 80 60 V560 Z" fill="{BL}"/><path d="M560 560 l20 -170" stroke="{G}" stroke-width="12" stroke-linecap="round"/>
<circle cx="680" cy="245" r="52" fill="{CR}"/><path d="M605 560 V370 q0 -55 75 -55 q75 0 75 55 V560 Z" fill="{TE}"/>
<path d="M880 180 l110 40 v90 c0 80 -60 130 -110 150 c-50 -20 -110 -70 -110 -150 v-90z" fill="{G}"/><path d="M835 330 l35 35 l65 -75" stroke="{N}" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'''),
"notificacao": frame(f'''<rect x="450" y="110" width="300" height="480" rx="40" fill="#0A1C2A" stroke="#8FA2B0" stroke-width="6"/><rect x="472" y="150" width="256" height="400" rx="18" fill="{CR}"/>
<rect x="495" y="200" width="210" height="90" rx="14" fill="{W}"/><circle cx="530" cy="245" r="20" fill="{CO}"/><rect x="565" y="230" width="120" height="12" rx="6" fill="#AEBBC6"/><rect x="565" y="252" width="80" height="12" rx="6" fill="#AEBBC6"/>
<rect x="495" y="310" width="210" height="90" rx="14" fill="{W}"/><circle cx="530" cy="355" r="20" fill="{G2}"/><rect x="565" y="340" width="120" height="12" rx="6" fill="#AEBBC6"/><rect x="565" y="362" width="80" height="12" rx="6" fill="#AEBBC6"/>
<circle cx="770" cy="140" r="48" fill="{CO}"/><text x="770" y="160" font-family="Arial" font-size="56" font-weight="700" fill="{W}" text-anchor="middle">!</text>
<path d="M250 250 h150 v110 h-150z" fill="{W}"/><path d="M250 250 l75 60 l75 -60" fill="none" stroke="{N2}" stroke-width="6"/>'''),
"familia": frame(f'''<circle cx="430" cy="220" r="60" fill="{CR}"/><path d="M340 570 V380 q0 -80 90 -80 q90 0 90 80 V570Z" fill="{BL}"/>
<circle cx="640" cy="230" r="56" fill="{CR}"/><path d="M555 570 V385 q0 -75 85 -75 q85 0 85 75 V570Z" fill="{CO}"/>
<circle cx="535" cy="370" r="40" fill="{CR}"/><path d="M480 570 V470 q0 -50 55 -50 q55 0 55 50 V570Z" fill="{G}"/>
<path d="M860 300 c-40 -60 -130 -30 -110 40 c15 50 110 110 110 110 s95 -60 110 -110 c20 -70 -70 -100 -110 -40z" fill="{TE}"/>'''),
"inclusao": frame(f'''<circle cx="470" cy="230" r="58" fill="{CR}"/><path d="M385 570 V385 q0 -78 85 -78 q85 0 85 78 V570Z" fill="{TE}"/>
<ellipse cx="610" cy="430" rx="80" ry="58" fill="{W}"/><circle cx="610" cy="390" r="44" fill="{CR}"/><path d="M560 450 q50 40 100 0" stroke="#F3C6C6" stroke-width="18" fill="none"/>
<circle cx="860" cy="330" r="110" fill="{G}"/><path d="M810 330 h100 M860 280 v100" stroke="{N}" stroke-width="22" stroke-linecap="round"/>'''),
"falso-coletivo": frame(f'''<rect x="250" y="230" width="200" height="330" rx="10" fill="#BFD6E6"/>{''.join(f'<rect x="{275+i*60}" y="{260+j*60}" width="34" height="34" rx="4" fill="{N2}"/>' for i in range(3) for j in range(4))}
{doc(520,150,260,360,7)}<text x="650" y="210" font-family="Arial" font-size="34" font-weight="700" fill="{N}" text-anchor="middle">CNPJ</text>
<circle cx="900" cy="330" r="38" fill="{CR}"/><path d="M845 560 V430 q0 -55 55 -55 q55 0 55 55 V560Z" fill="{CO}"/><circle cx="1000" cy="380" r="30" fill="{CR}"/><path d="M958 560 V470 q0 -45 42 -45 q42 0 42 45 V560Z" fill="{G}"/>'''),
"reajuste": frame(f'''<rect x="280" y="450" width="90" height="110" rx="8" fill="#BFD6E6"/><rect x="400" y="390" width="90" height="170" rx="8" fill="#9CC0DA"/><rect x="520" y="310" width="90" height="250" rx="8" fill="{BL}"/><rect x="640" y="210" width="90" height="350" rx="8" fill="{CO}"/>
<path d="M300 420 L430 360 L560 280 L690 170" stroke="{G}" stroke-width="10" fill="none" stroke-linecap="round"/>
<circle cx="880" cy="300" r="110" fill="{G}"/><text x="880" y="340" font-family="Georgia,serif" font-size="120" font-weight="700" fill="{N}" text-anchor="middle">%</text>'''),
"cassi": frame(f'''{doc(300,140,280,400,8)}<rect x="330" y="170" width="120" height="18" rx="9" fill="{G2}"/>
<rect x="640" y="230" width="230" height="320" rx="22" fill="#0A1C2A" stroke="#8FA2B0" stroke-width="5"/><rect x="665" y="260" width="180" height="70" rx="10" fill="{LI}" opacity=".85"/>
{''.join(f'<rect x="{668+i*60}" y="{350+j*58}" width="46" height="44" rx="8" fill="{G if (i==2 and j==2) else "#3D5566"}"/>' for i in range(3) for j in range(3))}'''),
"negativa": frame(f'''{doc(360,130,330,420,8)}<g transform="rotate(-14 690 420)"><rect x="560" y="370" width="270" height="100" rx="12" fill="none" stroke="{CO}" stroke-width="10"/>
<text x="695" y="440" font-family="Arial" font-size="52" font-weight="700" fill="{CO}" text-anchor="middle">NEGADO</text></g>
<circle cx="880" cy="220" r="60" fill="{G}"/><path d="M880 190 v38 M880 248 v4" stroke="{N}" stroke-width="14" stroke-linecap="round"/>'''),
}

def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 675})
        for name, svg in ILU.items():
            pg.set_content(f'<html><body style="margin:0">{svg}</body></html>')
            png = pg.screenshot(clip={"x": 0, "y": 0, "width": 1200, "height": 675})
            im = Image.open(io.BytesIO(png)).convert("RGB")
            im.save(OUT / f"{name}.webp", "WEBP", quality=82)
        b.close()
    print(len(ILU), "ilustrações")

if __name__ == "__main__":
    main()
