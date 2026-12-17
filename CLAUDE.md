# Site Fragoso Williams Advocacia da Saúde

Site estático gerado por `build.py` (Python + Jinja2 + Markdown) e publicado no GitHub Pages a partir do branch `gh-pages` (gerado por `tools/publicar.sh`, que só roda após aprovação da Dra. Thays). Domínio: fragosowilliamsadvocacia.com.br.

## Regras
- Nada é publicado sem aprovação expressa da Dra. Thays. Artigos ficam em `content/artigos/` com `status: revisao` até ela aprovar; só `status: publicado` entra no site.
- Linguagem informativa, conforme o Provimento 205/2021 da OAB: sem promessa de resultado, sem uso de casos próprios como propaganda.
- Citar apenas normas e julgados vigentes e verificáveis, com link para fonte oficial.
- Não tratar de descredenciamento de rede.
- Cada página tem mensagem de WhatsApp própria (`wa_msg`, `wa_tema`) identificando o assunto.

## Estrutura
- `content/areas/` páginas principais (nichos); `content/noticias/` uma página de explicação por notícia do Judiciário (só STJ e Tribunais de Justiça, com link oficial e processo no fim; `status: revisao` até aprovação; 9 por página na listagem); `content/paginas/` institucionais; `content/dados.yaml` menus, FAQ, decisões; `config.yaml` telefone e IDs de medição (GA4, Google Ads, Pixel do Meta).
- `python3 build.py` gera `dist/`; `python3 preview.py` gera uma cópia com caminhos relativos para prévia.

## Imagens e textos
- Imagens: fotos reais ou imagens enviadas pela Dra. Thays (Canva), em 16:9 (enviar em 1920 × 1080), registradas em `content/fotos.yaml` e salvas em `static/img/fotos/` (640 e 1200 px, WebP e JPG). Não citar fonte nem autor: toda imagem leva só a legenda "Imagem meramente ilustrativa.". Não usar ícones ou vetores como capa.
- Páginas-artigo começam com a tarja "Entenda o caso" (`entenda:`). Não usar "Resumo rápido" nem copiar estrutura ou textos de outros escritórios.
- Fonte dos títulos: variável `--hf` em `static/css/site.css` (opções comparadas em `tools/opcoes_fonte.html`).
