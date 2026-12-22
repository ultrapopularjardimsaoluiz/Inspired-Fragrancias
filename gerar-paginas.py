#!/usr/bin/env python3
"""Gera uma página individual por perfume do catálogo da Inspired.

Uso:  python3 gerar-paginas.py

Lê os arrays FEM/MASC/UNI e o objeto PREMIUM direto do index.html (a fonte
única do catálogo), e gera:
  - <slug>/index.html   para cada perfume (ex.: le-male/index.html -> /le-male)
  - sitemap.xml         home + todas as páginas de perfume
  - robots.txt          apontando para o sitemap (se ainda não existir)

Slug: nome em minúsculas, sem acento, símbolos/espaços viram hífen.
Se dois nomes gerarem o mesmo slug, o segundo ganha o sufixo do código
(ex.: scandal-n21) — o mesmo algoritmo roda no JS do index.html, então os
links do catálogo sempre batem com as pastas geradas.

Quando entrar perfume novo: adicione nos arrays do index.html e rode este
script de novo. Páginas de perfumes removidos/renomeados são apagadas
(só pastas com o marcador de página gerada).
"""
import html
import os
import re
import shutil
import unicodedata
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://inspiredfragrancias.com.br"
WA = "5511977328070"
MARKER = "<!-- pagina-gerada: gerar-paginas.py -->"

CATNOME = {"fem": "Feminino", "masc": "Masculino", "uni": "Compartilhável"}
PADRAO = {
    "fem": ["vinho", "rosa", "dourado", "lavanda", "marrom"],
    "masc": ["preto", "azul", "verde", "marrom", "vermelho"],
    "uni": ["ambar", "verde", "vermelho", "azulceu", "preto"],
}
PAL = {
    "preto": ("#14161c", "#e3c078", "rgba(201,162,75,.30)"),
    "azul": ("#123a5f", "#8fb8dd", "rgba(70,130,190,.35)"),
    "azulceu": ("#2e6f8e", "#a9d6e8", "rgba(90,170,205,.35)"),
    "vinho": ("#5e1224", "#e3a0a8", "rgba(190,70,95,.32)"),
    "rosa": ("#8e3b52", "#f0c6cf", "rgba(225,140,165,.35)"),
    "dourado": ("#6e5518", "#f0d68d", "rgba(230,195,95,.38)"),
    "vermelho": ("#7c1d1d", "#eda98d", "rgba(215,85,60,.32)"),
    "verde": ("#1f4d3a", "#aed2b6", "rgba(80,165,110,.32)"),
    "marrom": ("#4a2e1c", "#dfba8f", "rgba(190,135,80,.34)"),
    "ambar": ("#7a4416", "#f2cd8f", "rgba(225,160,70,.36)"),
    "lavanda": ("#453a63", "#cdc2e8", "rgba(140,120,200,.30)"),
}


def slugify(nome):
    n = unicodedata.normalize("NFD", nome.lower())
    n = "".join(c for c in n if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")


def pal_key(p, idx):
    """Mesma lógica de palKey() no index.html."""
    n = p["nome"].lower()

    def tem(*subs):
        return any(s in n for s in subs)

    if tem("delina"):
        return "rosa"
    if tem("light blue"):
        return "azulceu"
    if tem("baccarat", "rouge"):
        return "vermelho"
    if tem("rosé", "rose", "poppy"):
        return "rosa"
    if tem("black", "noir"):
        return "preto"
    if tem("bleu", "blue"):
        return "azul"
    if tem("angel"):
        return "azulceu"
    if tem("million"):
        return "dourado"
    if tem("fahrenheit", "flame", "spicebomb"):
        return "vermelho"
    if tem("tobacco"):
        return "marrom"
    if tem("vanille", "bourbon", "altha"):
        return "ambar"
    if tem("neroli", "erba", "terre"):
        return "verde"
    if tem("scandal"):
        return "vinho" if p["cat"] == "fem" else "preto"
    if tem("yara"):
        return "rosa"
    if tem("euphoria", "hypnôse", "nuit"):
        return "lavanda"
    lista = PADRAO[p["cat"]]
    return lista[idx % len(lista)]


def foto(p, idx):
    """Mesma foto que o catálogo usa (frasco() no index.html)."""
    k = pal_key(p, idx)
    fotos = {
        "vinho": ("assets/bottle-wine.jpg", "40% 50%"),
        "rosa": ("assets/bottle-wine.jpg", "40% 50%"),
        "vermelho": ("assets/bottle-wine.jpg", "40% 50%"),
        "verde": ("assets/bottle-green.jpg", "40% 50%"),
        "preto": ("assets/bottle-blue.jpg", "40% 50%"),
        "azul": ("assets/bottle-blue.jpg", "40% 50%"),
        "azulceu": ("assets/bottle-cream.jpg", "40% 50%"),
        "lavanda": ("assets/bottle-cream.jpg", "40% 50%"),
        "dourado": ("assets/bottle-cream.jpg", "40% 50%"),
        "ambar": ("assets/bottle-white-box.jpg", "60% 50%"),
        "marrom": ("assets/bottle-white-box.jpg", "60% 50%"),
    }
    src, pos = fotos.get(k, ("assets/bottle-cream.jpg", "40% 50%"))
    if k in ("dourado", "ambar", "marrom", "lavanda", "azulceu") and idx % 2 == 1:
        src = "assets/bottle-white-box.jpg" if src == "assets/bottle-cream.jpg" else "assets/bottle-cream.jpg"
        pos = "40% 50%" if src == "assets/bottle-cream.jpg" else "60% 50%"
    etiquetas = {
        "vinho": "vinho", "rosa": "vinho", "vermelho": "vinho", "verde": "verde",
        "preto": "azul escura", "azul": "azul", "azulceu": "creme",
        "lavanda": "creme", "dourado": "creme", "ambar": "clara", "marrom": "clara",
    }
    return src, pos, etiquetas.get(k, "clara"), PAL[k][2]


def wa_link(p):
    valor = "R$ 150" if p["premium"] else "R$ 120"
    msg = f"Olá! Quero pedir o Inspired {p['codigo']} (inspirado em {p['nome']}), 50ml, {valor}."
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(msg)


def wa_link_duo(p):
    valor = "R$ 225" if p["premium"] else "R$ 199"
    msg = (
        f"Olá! Quero pedir 2 frascos do Inspired {p['codigo']} "
        f"(inspirado em {p['nome']}), 50ml cada, por {valor}."
    )
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(msg)


WA_SVG = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="#fff" aria-hidden="true">'
    '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5.1-1.3A10 10 0 1 0 12 2zm5.2 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.9-1.2-4.7-4.1-4.9-4.3-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.4 1.8 2.2 1.2 1.1 2.3 1.5 2.6 1.6.3.1.5.1.7-.1l1-1.2c.2-.3.4-.2.7-.1l2.1 1c.3.2.5.3.6.4 0 .1 0 .7-.2 1.2z"/></svg>'
)

CSS = """
  :root{
    --bg:#ffffff; --bg-soft:#f7f5f0; --ink:#14161c; --muted:#5d6169; --line:#e6e1d3;
    --gold:#a8842c; --gold-2:#c9a24b; --card:#ffffff; --card-line:#e6e1d3;
    --wa:#1faa55; --wa-dark:#128c4a; --shadow:0 10px 30px rgba(20,22,28,.08);
  }
  @media (prefers-color-scheme: dark){
    :root{ --bg:#0a0f1a; --bg-soft:#0d1421; --ink:#f2ead8; --muted:#a9b0bd; --line:#263046;
      --gold:#d9b45c; --card:#101827; --card-line:#263046; --shadow:0 10px 30px rgba(0,0,0,.35); }
  }
  *{box-sizing:border-box}
  body{margin:0;font-family:"Manrope",system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.55}
  img{max-width:100%;display:block}
  a{color:inherit}
  .wrap{max-width:1240px;margin:0 auto;padding:0 20px}
  h1,.serif{font-family:"Playfair Display",Georgia,serif}
  header.site{position:sticky;top:0;z-index:50;background:var(--bg);border-bottom:1px solid var(--line)}
  .header-in{display:flex;align-items:center;gap:16px;padding:12px 0}
  .logo{text-decoration:none;display:flex;align-items:center;gap:12px;line-height:1.05}
  .logo-img{width:118px;height:54px;object-fit:cover;object-position:center 42%;border-radius:8px;border:1px solid #c9a24b}
  .logo .l1{font-family:"Playfair Display",serif;font-weight:700;font-size:1.15rem;letter-spacing:.22em}
  .logo .l1 span{color:var(--gold)}
  .logo .l2{font-size:.55rem;letter-spacing:.32em;color:var(--gold);font-weight:700}
  @media(max-width:560px){.logo-img{width:92px;height:46px}.logo-txt{display:none}}
  .voltar{margin-left:auto;font-size:.85rem;font-weight:700;text-decoration:none;color:var(--gold);white-space:nowrap}
  main{padding:26px 0 56px}
  .produto{display:grid;grid-template-columns:1fr 1fr;gap:34px;align-items:start;max-width:1020px;margin:0 auto}
  @media(max-width:820px){.produto{grid-template-columns:1fr;gap:20px}}
  .foto{position:relative;border-radius:18px;overflow:hidden;background:#0a0f1a;box-shadow:var(--shadow);aspect-ratio:1170/1015}
  .foto img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
  .foto .shade{position:absolute;inset:0;pointer-events:none}
  .badge-code{position:absolute;top:14px;left:14px;border:1.5px solid var(--gold-2);color:#ecd28a;background:rgba(10,15,26,.7);font-weight:800;font-size:.8rem;border-radius:8px;padding:5px 10px;z-index:2}
  .badge-premium{position:absolute;bottom:14px;left:14px;background:#171106;color:#ecd28a;font-weight:800;font-size:.72rem;letter-spacing:.08em;border-radius:8px;padding:6px 10px;z-index:2}
  .badge-off{position:absolute;top:14px;right:14px;background:#efe3c2;color:#6d5410;font-weight:800;font-size:.78rem;border-radius:8px;padding:6px 10px;z-index:2}
  .cat{font-size:.72rem;font-weight:800;letter-spacing:.16em;color:var(--gold);text-transform:uppercase}
  h1{font-size:clamp(1.9rem,4.5vw,2.7rem);line-height:1.12;margin:8px 0 6px;font-weight:600}
  h1 .insp{display:block;font-size:.52em;color:var(--gold);font-style:italic;margin-top:4px}
  .codigo{color:var(--muted);font-size:.95rem;margin:0 0 18px}
  .preco{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
  .preco .now{font-size:2.2rem;font-weight:800}
  .preco .unit{color:var(--muted);font-weight:700}
  .preco-det{color:var(--muted);font-size:.92rem;margin:6px 0 0}
  .preco-det b{color:var(--ink)}
  .argumento{color:var(--gold);font-weight:800;font-size:1.02rem;margin:10px 0 0}
  .duo{display:flex;align-items:center;justify-content:center;gap:10px;margin:16px 0 0;
    border:1.5px solid var(--gold-2);color:var(--gold);background:var(--bg-soft);
    text-decoration:none;border-radius:12px;padding:14px 20px;font-weight:800;font-size:1.02rem;text-align:center}
  .duo:hover{border-color:var(--gold)}
  .duo svg{flex:none}
  .texto{margin:20px 0 24px;font-size:1.02rem;max-width:52ch}
  .btn-wa{display:inline-flex;align-items:center;justify-content:center;gap:10px;background:var(--wa);color:#fff;text-decoration:none;border-radius:12px;padding:17px 28px;font-weight:800;font-size:1.05rem;width:100%}
  .btn-wa:hover{background:var(--wa-dark)}
  .condicoes{margin-top:28px;border:1px solid var(--card-line);border-radius:14px;background:var(--card);padding:20px 22px;box-shadow:var(--shadow)}
  .condicoes h2{font-family:"Playfair Display",serif;font-size:1.25rem;margin:0 0 12px;font-weight:600}
  .condicoes ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px;font-size:.94rem}
  .condicoes li::before{content:"✓ ";color:var(--gold);font-weight:800}
  .condicoes span{color:var(--muted)}
  .nota{font-size:.82rem;color:var(--muted);margin-top:18px}
  footer{background:#05080f;color:#cfc9b8;padding:34px 0 28px;font-size:.88rem}
  footer a{text-decoration:none}
  footer a:hover{color:#ecd28a}
  .wa-fixo{display:none}
  @media(max-width:760px){
    body{padding-bottom:calc(76px + env(safe-area-inset-bottom,0px))}
    .wa-fixo{display:flex;align-items:center;gap:12px;position:fixed;left:0;right:0;bottom:0;z-index:80;
      background:var(--card);border-top:1px solid var(--line);padding:10px 14px calc(10px + env(safe-area-inset-bottom,0px));
      box-shadow:0 -8px 24px rgba(0,0,0,.14)}
    .wa-fixo .pf{line-height:1.15}
    .wa-fixo .pf b{font-size:1.15rem}
    .wa-fixo .pf span{display:block;font-size:.72rem;color:var(--muted);font-weight:700}
    .wa-fixo a{flex:1;display:inline-flex;align-items:center;justify-content:center;gap:8px;background:var(--wa);color:#fff;
      text-decoration:none;border-radius:11px;padding:14px 10px;font-weight:800;font-size:.98rem}
  }
"""


def pagina(p, idx):
    nome = html.escape(p["nome"])
    src, pos, etiqueta, halo = foto(p, idx)
    preco = p["preco"]
    por_ml = "R$ 3,00" if p["premium"] else "R$ 2,40"
    parcela = "4x de R$ 37,50" if p["premium"] else "4x de R$ 30,00"
    if p["premium"]:
        duo = "Leve 2 por R$ 225 · economize R$ 75"
    else:
        duo = "Leve 2 por R$ 199 · economize R$ 41"
    titulo = f"{p['nome']} — Inspirado no importado | Inspired {p['codigo']}"
    desc = (
        f"Inspired {p['codigo']}, inspirado em {p['nome']}: Eau de Parfum 50ml por {preco}, "
        f"20% de essência, feito um por um no studio desde 2022. Peça pelo WhatsApp."
    )
    url = f"{SITE}/{p['slug']}/"
    wa = wa_link(p)
    wa_duo = wa_link_duo(p)
    wa_svg_verde = WA_SVG.replace('fill="#fff"', 'fill="#1faa55"')
    badges = f'<span class="badge-code">{p["codigo"]}</span>'
    if p["premium"]:
        badges += '<span class="badge-off">LEVE 2: 25% OFF</span><span class="badge-premium">LINHA PREMIUM</span>'
    return f"""<!doctype html>
{MARKER}
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<meta name="color-scheme" content="light dark" />
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png" />
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />
<meta name="theme-color" content="#000000" />
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(desc)}" />
<link rel="canonical" href="{url}" />
<meta property="og:type" content="product" />
<meta property="og:title" content="{html.escape(titulo)}" />
<meta property="og:description" content="{html.escape(desc)}" />
<meta property="og:url" content="{url}" />
<meta property="og:image" content="{SITE}/{src}" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500;1,600&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>{CSS}</style>
</head>
<body>
<header class="site">
  <div class="wrap header-in">
    <a class="logo" href="/" aria-label="Inspired Brasil Fragrâncias — início">
      <img class="logo-img" src="/assets/logo-inspired.jpg" alt="Logomarca Inspired — I dourado com louros sobre fundo preto" />
      <span class="logo-txt"><span class="l1">INSPIRED<span>.</span></span><br />
      <span class="l2">BRASIL FRAGRÂNCIAS</span></span>
    </a>
    <a class="voltar" href="/#catalogo">‹ Voltar ao catálogo</a>
  </div>
</header>
<main>
  <div class="wrap">
    <div class="produto">
      <div class="foto">
        {badges}
        <img src="/{src}" alt="Frasco Inspired de etiqueta {etiqueta} com tampa dourada e logomarca Inspired — perfume inspirado em {nome}" style="object-position:{pos}" />
        <div class="shade" style="background:linear-gradient(165deg,{halo},transparent 55%)"></div>
      </div>
      <div>
        <span class="cat">{CATNOME[p['cat']]} · Eau de Parfum{' · Linha Premium' if p['premium'] else ''}</span>
        <h1>{nome}<span class="insp">Inspirado no importado</span></h1>
        <p class="codigo">Inspired {p['codigo']} · inspirado em {nome}</p>
        <div class="preco"><span class="now">{preco}</span><span class="unit">frasco de 50ml</span></div>
        <p class="argumento">Eau de Parfum · 20% de essência · O importado custa de 4 a 5x mais</p>
        <p class="preco-det"><b>{por_ml}</b> por ml · ou <b>{parcela} sem juros</b></p>
        <a class="duo" href="{wa_duo}" target="_blank" rel="noopener">{wa_svg_verde} {duo}</a>
        <p class="texto">Eau de Parfum com <b>20% de essência</b>, feito um por um no nosso studio desde 2022 — no frasco Inspired de 50ml, com a etiqueta na cor da fragrância e a caixa preta e dourada da marca, pronta para presentear.</p>
        <a class="btn-wa" href="{wa}" target="_blank" rel="noopener">{WA_SVG} Pedir este no WhatsApp</a>
        <div class="condicoes">
          <h2>Pagamento e entrega</h2>
          <ul>
            <li><b>Até 4x sem juros</b> <span>— parcele seu pedido; confirme o valor de cada parcela no WhatsApp, antes de fechar.</span></li>
            <li><b>Frete grátis acima de R$ 299</b> <span>— pedidos de R$ 299 ou mais não pagam frete; abaixo disso, o frete é calculado para o seu endereço no atendimento.</span></li>
            <li><b>Troca em até 7 dias úteis</b> <span>— após o recebimento, combine os detalhes no WhatsApp.</span></li>
            <li><b>Pedido pelo WhatsApp</b> <span>— direto com a Inspired, no (11) 97732-8070; na conversa você acerta pagamento, frete e prazo de entrega.</span></li>
          </ul>
        </div>
        <p class="nota">Imagem meramente ilustrativa — a tampa e o frasco podem variar conforme o estoque da loja; a fragrância, o volume de 50ml e a apresentação na caixa preta e dourada Inspired são mantidos. O nome do perfume original é citado apenas como referência descritiva (“inspirado em…”), sem vínculo com a marca original.</p>
      </div>
    </div>
  </div>
</main>
<footer>
  <div class="wrap">
    <p style="margin:0 0 8px"><a href="/">Inspired Brasil Fragrâncias</a> — perfumes inspirados em versão Eau de Parfum, feitos um por um no nosso studio desde 2022.</p>
    <p style="margin:0"><a href="/#catalogo">Catálogo completo</a> · <a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp (11) 97732-8070</a></p>
  </div>
</footer>
<div class="wa-fixo">
  <div class="pf"><b>{preco}</b><span>frasco 50ml</span></div>
  <a href="{wa}" target="_blank" rel="noopener">{WA_SVG} Pedir no WhatsApp</a>
</div>
</body>
</html>
"""


def main():
    index = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    premium = set(re.findall(r'"(N\d+)":true', re.search(r"var PREMIUM = \{([^}]*)\}", index).group(1)))
    perfumes = []
    for var, cat in (("FEM", "fem"), ("MASC", "masc"), ("UNI", "uni")):
        block = re.search(r"var " + var + r" = \[(.*?)\n\];", index, re.S).group(1)
        for codigo, nome in re.findall(r'\["(N\d+)","([^"]+)"\]', block):
            perfumes.append({"codigo": codigo, "nome": nome, "cat": cat})

    usados = {}
    colisoes = []
    for p in perfumes:
        p["premium"] = p["codigo"] in premium
        p["preco"] = "R$ 150,00" if p["premium"] else "R$ 120,00"
        slug = slugify(p["nome"])
        if slug in usados:
            colisoes.append((slug, usados[slug], p["codigo"]))
            slug = f"{slug}-{p['codigo'].lower()}"
        usados[slug] = p["codigo"]
        p["slug"] = slug

    # apaga páginas geradas de perfumes que saíram/renomearam
    for nome_dir in os.listdir(ROOT):
        caminho = os.path.join(ROOT, nome_dir)
        pagina_antiga = os.path.join(caminho, "index.html")
        if (
            os.path.isdir(caminho)
            and nome_dir not in usados
            and os.path.isfile(pagina_antiga)
            and MARKER in open(pagina_antiga, encoding="utf-8", errors="ignore").read()
        ):
            shutil.rmtree(caminho)
            print(f"removida página antiga: /{nome_dir}/")

    for idx, p in enumerate(perfumes):
        pasta = os.path.join(ROOT, p["slug"])
        os.makedirs(pasta, exist_ok=True)
        with open(os.path.join(pasta, "index.html"), "w", encoding="utf-8") as f:
            f.write(pagina(p, idx))

    urls = [f"{SITE}/"] + [f"{SITE}/{p['slug']}/" for p in perfumes]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
        + "</urlset>\n"
    )
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap)

    robots = os.path.join(ROOT, "robots.txt")
    if not os.path.exists(robots):
        with open(robots, "w", encoding="utf-8") as f:
            f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

    print(f"{len(perfumes)} páginas geradas + sitemap com {len(urls)} URLs")
    if colisoes:
        print("colisões de slug resolvidas com sufixo do código:", colisoes)
    else:
        print("sem colisões de slug")


if __name__ == "__main__":
    main()
