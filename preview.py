"""Gera uma cópia da pasta dist com caminhos relativos, para prévia fora do domínio."""
import re, shutil
from pathlib import Path
src, dst = Path("dist"), Path("dist-preview")
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(src, dst)
for f in dst.rglob("*.html"):
    depth = len(f.relative_to(dst).parts) - 1
    pre = "../" * depth or "./"
    t = f.read_text(encoding="utf-8")
    def fix(m):
        attr, path = m.group(1), m.group(2)
        frag = ""
        if "#" in path: path, frag = path.split("#", 1); frag = "#" + frag
        p = path.lstrip("/")
        if path.endswith("/") or path == "/": p = p + "index.html"
        return f'{attr}="{pre}{p}{frag}"'
    t = re.sub(r'(href|src)="(/(?!/)[^"]*)"', fix, t)
    t = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(^|, )/', lambda n: n.group(1) + pre, m.group(1)) + '"', t)
    t = t.replace("<head>", f'<head>\n<meta name="claude:search" content="Prévia do site da Fragoso Williams Advocacia da Saúde, escritório de advocacia para beneficiários de planos de saúde. Páginas sobre reajustes, falso coletivo, CASSI Família, negativas, dependentes e cancelamentos, com botões de WhatsApp.">', 1)
    f.write_text(t, encoding="utf-8")
css = dst / "css" / "site.css"
css.write_text(css.read_text().replace("url(/fonts/", "url(../fonts/"))
js = dst / "js" / "site.js"
js.write_text(js.read_text().replace("fetch('/busca.json')", "fetch((document.querySelector('link[rel=stylesheet]').getAttribute('href').split('css/')[0])+'busca.json')"))
import json
b = json.loads((dst/"busca.json").read_text())
for x in b: x["u"] = x["u"].lstrip("/") + ("index.html" if x["u"].endswith("/") else "")
(dst/"busca.json").write_text(json.dumps(b, ensure_ascii=False))
print("ok")
# página auxiliar só da prévia: comparação de fontes
(dst / "opcoes-de-fonte").mkdir(exist_ok=True)
shutil.copy("tools/opcoes_fonte.html", dst / "opcoes-de-fonte" / "index.html")
