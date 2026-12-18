#!/usr/bin/env python3
"""Gera o site estático da Fragoso Williams em ./dist.

Uso: python3 build.py            (publicação)
     python3 build.py --preview  (inclui artigos em revisão, marcados como prévia)
"""
import datetime as dt
import html
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
PREVIEW = "--preview" in sys.argv
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


def slugify(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def data_br(d):
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def data_longa(d):
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    return f"{DIAS[d.weekday()]}, {data_br(d)}"


def read_md(path):
    raw = path.read_text(encoding="utf-8")
    _, fm, body = raw.split("---", 2)
    meta = yaml.safe_load(fm) or {}
    return meta, body.strip()


def md(text):
    h = markdown.markdown(text, extensions=["tables", "attr_list", "sane_lists", "md_in_html"])
    # Tabelas largas rolam dentro da própria caixa, sem alargar a página no celular
    return h.replace("<table>", '<div class="table-scroll"><table>').replace(
        "</table>", '</table></div><p class="table-hint">Arraste para o lado para ver a tabela completa →</p>')


def add_ids(h):
    toc = []
    used = set()

    def rep(m):
        text = re.sub(r"<[^>]+>", "", m.group(2))
        base = slugify(text)[:60] or "secao"
        i, sid = 2, base
        while sid in used:
            sid = f"{base}-{i}"; i += 1
        used.add(sid)
        toc.append({"id": sid, "text": html.unescape(text)})
        return f'<h2 id="{sid}"{m.group(1)}>{m.group(2)}</h2>'

    h = re.sub(r"<h2([^>]*)>(.*?)</h2>", rep, h)
    return h, toc


def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    data = yaml.safe_load((ROOT / "content" / "dados.yaml").read_text(encoding="utf-8"))
    site = cfg["site"]
    tracking = {k: v for k, v in cfg.get("tracking", {}).items() if v}
    today = dt.date.today()
    build_id = dt.datetime.now().strftime("%Y%m%d%H%M")

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
    env.filters["urlencode"] = lambda s: __import__("urllib.parse").parse.quote(s or "")

    org = {
        "@context": "https://schema.org", "@type": "LegalService", "@id": site["url"] + "/#escritorio",
        "name": site["name"], "url": site["url"] + "/", "logo": site["url"] + "/img/logo-fw.png",
        "image": site["url"] + "/img/og-fragoso-williams.jpg", "telephone": "+" + site["phone"],
        "areaServed": {"@type": "Country", "name": "Brasil"},
        "address": {"@type": "PostalAddress", "addressRegion": "PE", "addressCountry": "BR"},
        "knowsAbout": ["Direito da Saúde", "Planos de saúde", "Reajuste de plano de saúde",
                       "Plano de saúde falso coletivo", "CASSI", "Negativa de cobertura"],
        "founder": {"@id": site["url"] + "/quem-somos/#thays"},
        "sameAs": site.get("same_as", []),
    }
    person = {
        "@context": "https://schema.org", "@type": "Person", "@id": site["url"] + "/quem-somos/#thays",
        "name": site["lawyer"], "jobTitle": "Advogada especialista em Direito da Saúde", "url": site["url"] + "/quem-somos/",
        "image": site["url"] + "/img/thays-sobre-900.jpg",
        "alumniOf": "Universidade Católica de Pernambuco",
        "hasCredential": {"@type": "EducationalOccupationalCredential", "credentialCategory": "Inscrição profissional",
                          "name": f"OAB/PE {site['oab']}"},
        "worksFor": {"@id": site["url"] + "/#escritorio"},
        "sameAs": site.get("same_as", []),
    }

    # Áreas
    areas = []
    for p in sorted((ROOT / "content" / "areas").glob("*.md")):
        meta, body = read_md(p)
        meta["_src"] = [p]
        st = meta.get("status", "publicado")
        if not (st == "publicado" or (PREVIEW and st == "revisao")):
            continue
        meta["url"] = f"/{meta['slug']}/"
        meta["body"] = body
        areas.append(meta)
    areas.sort(key=lambda a: (a["grupo"], a["ordem"]))
    by_slug = {a["slug"]: a for a in areas}
    nav_groups = []
    for gname in data["grupos"]:
        nav_groups.append({"name": gname, "pages": [a for a in areas if a["grupo_nome"] == gname]})

    fotos = yaml.safe_load((ROOT / "content" / "fotos.yaml").read_text(encoding="utf-8")) or {}
    for k, f in fotos.items():
        f["ok"] = (ROOT / "static" / "img" / "fotos" / f"{k}-1200.webp").exists()
    common = dict(site=site, tracking=tracking, nav_groups=nav_groups, nav_main=data["nav_main"],
                  local_page=by_slug.get("advogada-plano-de-saude-recife-pernambuco"),
                  year=today.year, build_id=build_id, decisions=[], fotos=fotos)

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "static", DIST)
    pages_out = []  # para sitemap e busca

    def crumbs(*items):
        return [{"name": "Início", "url": "/"}] + [{"name": n, "url": u} for n, u in items]

    def crumb_schema(cr):
        return {"@context": "https://schema.org", "@type": "BreadcrumbList",
                "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c["name"],
                                     "item": site["url"] + c["url"]} for i, c in enumerate(cr)]}

    def faq_schema(faqs):
        return {"@context": "https://schema.org", "@type": "FAQPage",
                "mainEntity": [{"@type": "Question", "name": f["q"],
                                "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", f["a_html"])}}
                               for f in faqs]}

    import subprocess
    _gd = {}
    def gitdate(paths):
        """Data da última mudança registrada dos arquivos de origem (hoje, se houver mudança ainda não registrada)."""
        best = None
        for p in paths:
            p = str(p)
            if p not in _gd:
                dirty = subprocess.run(["git", "status", "--porcelain", "--", p], cwd=ROOT, capture_output=True, text=True).stdout.strip()
                if dirty:
                    _gd[p] = today.isoformat()
                else:
                    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", p], cwd=ROOT, capture_output=True, text=True).stdout.strip()
                    _gd[p] = out or today.isoformat()
            best = max(best or _gd[p], _gd[p])
        return best

    def write(url, tpl, page, schemas, extra=None, index=True, keywords="", tipo=None):
        out = DIST / url.strip("/") / "index.html" if url != "/" else DIST / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        ctx = dict(common, page=page, schemas=schemas)
        if extra:
            ctx.update(extra)
        out.write_text(env.get_template(tpl).render(**ctx), encoding="utf-8")
        if index and not page.get("noindex"):
            pages_out.append({"u": url, "t": page.get("h1") or page["title"], "d": page["description"],
                              "k": keywords, "lastmod": gitdate(page["_src"]) if page.get("_src") else None, "tipo": tipo})

    def prep_faq(items):
        return [dict(f, a_html=md(f["a"])) for f in (items or [])]

    def build_article(a, kind, cr):
        h = md(a["body"])
        cta = ('<div class="cta-mid"><div><h3>{t}</h3><p>{p}</p></div>'
               '<a class="btn btn-wa" href="https://wa.me/{ph}?text={msg}" target="_blank" rel="noopener" '
               'data-wa="{tema}" data-pos="meio">{icon}<span>Falar no WhatsApp</span></a></div>')
        icon = env.get_template("macros.html").module.wa_icon()
        h = h.replace("<p>[[CTA]]</p>", cta.format(
            t=html.escape(a.get("cta_mid_title", "Isso parece com o seu caso?")),
            p=html.escape(a.get("cta_mid_text", "Mande uma mensagem pelo WhatsApp com os dados do seu plano.")),
            ph=site["phone"], msg=__import__("urllib.parse").parse.quote(a["wa_msg"]), tema=a["wa_tema"], icon=icon))
        h, toc = add_ids(h)
        if a.get("faq"):
            toc.append({"id": "perguntas-frequentes", "text": "Perguntas frequentes"})
        d = a.get("atualizado", today)
        if isinstance(d, str):
            d = dt.date.fromisoformat(d)
        page = dict(a, kind=kind, html=h, toc=toc, faq=prep_faq(a.get("faq")), crumbs=cr,
                    date_human=data_br(d), lastmod=d.isoformat(),
                    resumo=md(a["resumo"]) if a.get("resumo") else "",
                    entenda=md(a["entenda"]) if a.get("entenda") else "",
                    related_pages=[by_slug[s] for s in a.get("relacionados", []) if s in by_slug])
        art = {"@context": "https://schema.org", "@type": "NewsArticle" if kind == "noticia" else "Article", "headline": a["h1"],
               "description": a["description"], "inLanguage": "pt-BR",
               "datePublished": a.get("publicado", d).isoformat() if hasattr(a.get("publicado", d), "isoformat") else str(a.get("publicado")),
               "dateModified": d.isoformat(), "author": {"@id": person["@id"]},
               "publisher": {"@id": org["@id"]}, "mainEntityOfPage": site["url"] + a["url"],
               "image": site["url"] + "/img/og-fragoso-williams.jpg"}
        schemas = [org, person, crumb_schema(cr), art]
        if page["faq"]:
            schemas.append(faq_schema(page["faq"]))
        write(a["url"], "area.html", page, schemas, keywords=" ".join(a.get("palavras_chave", [])), tipo=kind)

    # Artigos (somente aprovados; em --preview inclui os em revisão)
    artigos = []
    for p in sorted((ROOT / "content" / "artigos").glob("*.md")):
        meta, body = read_md(p)
        meta["_src"] = [p]
        status = meta.get("status", "rascunho")
        if status == "publicado" or (PREVIEW and status == "revisao"):
            meta["url"] = f"/artigos/{meta['slug']}/"
            meta["body"] = body
            pub = meta.get("publicado", today)
            if isinstance(pub, str):
                pub = dt.date.fromisoformat(pub)
            meta["date_human"] = data_br(pub)
            meta.setdefault("atualizado", pub)
            meta["date_long"] = data_longa(pub)
            meta["upd_long"] = data_longa(meta["atualizado"])
            meta["area_page"] = by_slug.get(meta.get("area"))
            artigos.append(meta)
    artigos.sort(key=lambda x: str(x.get("publicado")), reverse=True)

    # Notícias do Judiciário: cada uma tem página própria de explicação
    noticias = []
    for p in sorted((ROOT / "content" / "noticias").glob("*.md")):
        meta, body = read_md(p)
        meta["_src"] = [p]
        status = meta.get("status", "rascunho")
        if status == "publicado" or (PREVIEW and status == "revisao"):
            meta["url"] = f"/noticias-do-judiciario/{meta['slug']}/"
            meta["body"] = body
            d = meta["data_iso"]
            if isinstance(d, str):
                d = dt.date.fromisoformat(d)
            meta["data_iso"] = d
            meta.setdefault("atualizado", d)
            meta["date_long"] = data_longa(d)
            meta.setdefault("publicado", d)
            meta.setdefault("imagem", meta.get("img"))
            meta["area_page"] = by_slug.get(meta.get("area"))
            noticias.append(meta)
    noticias.sort(key=lambda x: x["data_iso"], reverse=True)
    common["decisions"] = noticias

    for a in areas:
        a["artigos_rel"] = [x for x in artigos if x.get("area") == a["slug"]]
        a["noticias_rel"] = [x for x in noticias if x.get("area") == a["slug"]][:4]
        build_article(a, "area", crumbs(("Áreas de atuação", "/areas-de-atuacao/"), (a["menu"], a["url"])))
    for a in artigos:
        a.setdefault("relacionados", [a["area"]] if a.get("area") else [])
        build_article(a, "artigo", crumbs(("Artigos", "/artigos/"), (a["h1"][:40] + "…", a["url"])))
    for a in noticias:
        a.setdefault("relacionados", [a["area"]] if a.get("area") else [])
        a["noticias_rel"] = [x for x in noticias if x.get("area") == a.get("area") and x is not a][:3]
        build_article(a, "noticia", crumbs(("Notícias do Judiciário", "/noticias-do-judiciario/"), (a["h1"][:40] + "…", a["url"])))

    # Páginas institucionais
    for p in sorted((ROOT / "content" / "paginas").glob("*.md")):
        meta, body = read_md(p)
        meta["_src"] = [p]
        url = "/" if meta["slug"] == "inicio" else f"/{meta['slug']}/"
        meta["url"] = url
        if meta["slug"] == "inicio" or meta.get("template_extra") in ("decisoes", "artigos", "areas"):
            # Páginas que listam conteúdo: mudam sempre que um artigo, notícia ou área muda
            meta["_src"] = [meta["_src"][0]] + sorted((ROOT / "content").glob("*/*.md"))
        if meta["slug"] == "inicio":
            faq_home = prep_faq(data["faq_home"])
            page = dict(meta, kind="home")
            schemas = [dict(org, description=meta["description"]), person,
                       {"@context": "https://schema.org", "@type": "WebSite", "name": site["name"],
                        "url": site["url"] + "/", "inLanguage": "pt-BR"}, faq_schema(faq_home)]
            alert = [dict(r, url=by_slug[r["area"]]["url"]) for r in data["alertas"]]
            write("/", "home.html", page, schemas,
                  extra=dict(faq_home=faq_home, alert_rows=alert, artigos_home=artigos[:4], bio_short=data["bio_curta"], bio_short_html=md(data["bio_curta"])),
                  keywords="advogado plano de saude advogada")
            continue
        cr = crumbs((meta["menu"], url))
        page = dict(meta, kind="pagina", html=md(body), crumbs=cr)
        schemas = [org, crumb_schema(cr)]
        extra = {}
        if meta.get("template_extra") == "faq":
            groups = []
            for g in data["faq_grupos"]:
                groups.append({"name": g["nome"], "id": slugify(g["nome"]), "itens": prep_faq(g["itens"])})
            extra["faq_groups"] = groups
            page["_src"] = page["_src"] + [ROOT / "content" / "dados.yaml"]
            schemas.append(faq_schema([f for g in groups for f in g["itens"]]))
        if meta["slug"] == "quem-somos":
            schemas = [org, person, crumb_schema(cr)]
        if meta.get("template_extra") == "videos":
            page["_src"] = page["_src"] + [ROOT / "content" / "dados.yaml"]
            extra["videos"] = data.get("videos") or []
            for v in extra["videos"]:
                v["area_page"] = by_slug.get(v.get("area"))
            # Marcação de vídeo (VideoObject) para o Google reconhecer os vídeos da página
            vids = [v for v in extra["videos"] if v.get("data")]
            if vids:
                schemas.append({"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "item": {
                        "@type": "VideoObject", "name": v["titulo"], "description": v.get("descricao", v["titulo"]),
                        "thumbnailUrl": [f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg"],
                        "uploadDate": v["data"] + "T12:00:00-03:00", "duration": v.get("duracao"),
                        "contentUrl": f"https://www.youtube.com/watch?v={v['id']}",
                        "embedUrl": f"https://www.youtube.com/embed/{v['id']}",
                        "author": {"@id": person["@id"]}}} for i, v in enumerate(vids)]})
        if meta.get("template_extra") == "decisoes":
            # Notícias em páginas de 9, da mais recente para a mais antiga
            por = 9
            lista = noticias
            total = max(1, -(-len(lista) // por))
            def purl(n):
                return url if n == 1 else f"{url}pagina/{n}/"
            for n in range(1, total + 1):
                pg = dict(page, url=purl(n))
                if n > 1:
                    pg["title"] = (meta["title"].replace(" sobre planos de saúde |", f" – página {n} |", 1)
                                   if " sobre planos de saúde |" in meta["title"] else meta["title"].replace(" |", f" – página {n} |", 1))
                    pg["description"] = f"Página {n} das notícias do Judiciário sobre planos de saúde: decisões anteriores do STJ e dos Tribunais de Justiça, com link oficial de cada processo."
                    pg["crumbs"] = crumbs((meta["menu"], url), (f"Página {n}", purl(n)))
                ex = dict(extra, noticias_lista=lista[(n - 1) * por:n * por],
                          pag={"atual": n, "total": total, "urls": [purl(i) for i in range(1, total + 1)],
                               "ant": purl(n - 1) if n > 1 else None, "prox": purl(n + 1) if n < total else None})
                write(purl(n), "page.html", pg, [org, crumb_schema(pg["crumbs"])], extra=ex,
                      keywords=" ".join(meta.get("palavras_chave", [])) if n == 1 else "")
            continue
        write(url, "page.html", page, schemas, extra=extra, keywords=" ".join(meta.get("palavras_chave", [])))

    # Lista de artigos: 6 por página, do mais recente para o mais antigo
    url = "/artigos/"
    base_page = {"title": "Artigos sobre planos de saúde | Fragoso Williams", "h1": "Artigos e conteúdos",
            "lead": "Entenda os seus direitos como beneficiário de plano de saúde.",
            "description": "Artigos sobre contratação, reajustes, falso coletivo, negativas de cobertura e dependentes no plano de saúde, com base em normas e decisões oficiais.",
            "url": url, "kind": "pagina", "template_extra": "artigos", "menu": "Artigos"}
    por = 6
    total = max(1, -(-len(artigos) // por))
    def aurl(n):
        return url if n == 1 else f"{url}pagina/{n}/"
    for n in range(1, total + 1):
        pg = dict(base_page, url=aurl(n))
        pg["crumbs"] = crumbs(("Artigos", url)) if n == 1 else crumbs(("Artigos", url), (f"Página {n}", aurl(n)))
        if n > 1:
            pg["title"] = base_page["title"].replace(" sobre planos de saúde |", f" – página {n} |", 1)
            pg["description"] = f"Página {n} dos artigos sobre planos de saúde: reajustes, contratação, negativas de cobertura e direitos do beneficiário."
        ex = {"artigos_lista": artigos[(n - 1) * por:n * por],
              "pag": {"atual": n, "total": total, "urls": [aurl(i) for i in range(1, total + 1)],
                      "ant": aurl(n - 1) if n > 1 else None, "prox": aurl(n + 1) if n < total else None}}
        write(aurl(n), "page.html", pg, [org, crumb_schema(pg["crumbs"])], extra=ex,
              keywords="artigos plano de saude direitos beneficiario" if n == 1 else "")

    # Página de links da bio do Instagram (só celular, fora do Google e do mapa do site)
    # Tudo embutido no próprio HTML (fontes reduzidas e foto), para a página abrir de uma vez só
    import base64
    def _data(nome, mime):
        return f"data:{mime};base64," + base64.b64encode((ROOT / "assets" / "bio" / nome).read_bytes()).decode()
    bio_assets = {"dmsans": _data("dmsans.woff2", "font/woff2"), "serif": _data("sourceserif4.woff2", "font/woff2"),
                  "italico": _data("playfair-italic.woff2", "font/woff2"), "foto": _data("foto.webp", "image/webp")}
    write("/bio/", "bio.html", {"title": "Bio", "description": "", "url": "/bio/", "noindex": True}, [], index=False,
          extra={"bio": bio_assets})

    # 404
    page = {"title": "Página não encontrada | Fragoso Williams", "h1": "Página não encontrada",
            "description": "A página procurada não existe.", "url": "/404.html", "noindex": True,
            "crumbs": crumbs(("Página não encontrada", "/404.html")), "kind": "pagina",
            "html": '<p>O endereço pode ter mudado. Use o menu ou volte à <a href="/">página inicial</a>.</p>'}
    (DIST / "404.html").write_text(env.get_template("page.html").render(**common, page=page, schemas=[]), encoding="utf-8")

    # Busca, sitemap, robots, manifest, CNAME
    # A busca da página inicial mostra só as áreas de atuação e os artigos publicados
    rotulo = {"area": "Área de atuação", "artigo": "Artigo"}
    busca = [dict({k: p[k] for k in ("u", "t", "d", "k")}, c=rotulo[p["tipo"]])
             for p in pages_out if p.get("tipo") in rotulo]
    busca.sort(key=lambda x: x["c"] != "Área de atuação")
    (DIST / "busca.json").write_text(json.dumps(busca, ensure_ascii=False), encoding="utf-8")
    _ult = max(p["lastmod"] for p in pages_out if p["lastmod"])
    for p in pages_out:
        if not p["lastmod"]:
            p["lastmod"] = _ult
    urls = "".join(f"<url><loc>{site['url']}{p['u']}</loc><lastmod>{p['lastmod']}</lastmod></url>" for p in pages_out)
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>'
                                      f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
                                      encoding="utf-8")
    robots = "User-agent: *\nAllow: /\n" if not PREVIEW else "User-agent: *\nDisallow: /\n"
    (DIST / "robots.txt").write_text(robots + f"Sitemap: {site['url']}/sitemap.xml\n", encoding="utf-8")
    (DIST / "site.webmanifest").write_text(json.dumps({
        "name": site["name"], "short_name": "Fragoso Williams", "start_url": "/", "display": "standalone",
        "background_color": "#03263B", "theme_color": "#03263B",
        "icons": [{"src": "/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/img/icon-512.png", "sizes": "512x512", "type": "image/png"}]}), encoding="utf-8")
    (DIST / "CNAME").write_text(site["url"].replace("https://", "") + "\n")
    (DIST / ".nojekyll").write_text("")
    print(f"OK: {len(pages_out)} páginas indexáveis, {len(artigos)} artigos" + (" (prévia)" if PREVIEW else ""))


if __name__ == "__main__":
    main()
