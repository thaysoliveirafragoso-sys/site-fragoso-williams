"""Processa as fotos baixadas do Pexels: recorta em 16:9, gera 640 e 1200 px (WebP e JPG)
e preenche o autor a partir do nome do arquivo (pexels-<usuario>-<id>.jpg).
Uso: python3 tools/fotos.py <pasta-com-as-fotos>"""
import sys, re, yaml
from pathlib import Path
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parent.parent
man_p = ROOT / "content" / "fotos.yaml"
man = yaml.safe_load(man_p.read_text(encoding="utf-8"))
by_id = {str(v["id"]): k for k, v in man.items()}
out = ROOT / "static" / "img" / "fotos"; out.mkdir(parents=True, exist_ok=True)
FOCO = {}  # chave -> posição vertical do recorte (0 = topo, 0.5 = centro)
feitos = []
for f in sorted(Path(sys.argv[1]).iterdir()):
    m = re.search(r"(\d{5,})", f.name)
    if not m or m.group(1) not in by_id: continue
    k = by_id[m.group(1)]
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    w, h = im.size; th = round(w * 9 / 16)
    if th <= h:
        y = round((h - th) * FOCO.get(k, 0.4)); im = im.crop((0, y, w, y + th))
    else:
        tw = round(h * 16 / 9); x = (w - tw) // 2; im = im.crop((x, 0, x + tw, h))
    for W in (640, 1200):
        r = im.resize((W, round(W * 9 / 16)), Image.LANCZOS)
        r.save(out / f"{k}-{W}.webp", quality=80); r.save(out / f"{k}-{W}.jpg", quality=82, progressive=True)
    u = re.match(r"pexels-(.+?)-\d+", f.stem)
    if u and not man[k].get("autor"):
        man[k]["autor"] = " ".join(p.capitalize() for p in re.sub(r"-\d+$", "", u.group(1)).split("-"))
    feitos.append(k)
lines = ["# Fotos reais (Pexels), com crédito. Arquivos gerados por tools/fotos.py em static/img/fotos/."]
for k, v in man.items():
    lines.append(f"{k}: " + yaml.safe_dump(v, allow_unicode=True, default_flow_style=True, width=1000).strip())
man_p.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("processadas:", feitos); print("faltam:", [k for k in man if k not in feitos and not (out / f"{k}-1200.webp").exists()])
