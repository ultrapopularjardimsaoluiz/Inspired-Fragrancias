# Inspired Fragrâncias — site

Site estático no GitHub Pages, domínio https://inspiredfragrancias.com.br
(o arquivo `CNAME` guarda o domínio — não apagar).

- `index.html` — página única com o catálogo. Os perfumes ficam nos arrays
  `FEM`, `MASC` e `UNI` dentro do `<script>`; a linha premium fica no objeto
  `PREMIUM` (R$ 150, demais R$ 120, frasco 50ml).
- `<slug>/index.html` — página individual de cada perfume, com link limpo
  pelo nome (ex.: `/le-male/`, `/one-million/`, `/delina/`). No catálogo,
  clicar na foto ou no nome do perfume abre a página dele.
- `sitemap.xml` / `robots.txt` — home + todas as páginas de perfume.

## Perfume novo ou preço novo

1. Edite os arrays `FEM`/`MASC`/`UNI` (e `PREMIUM`, se for premium) no
   `index.html`.
2. Rode `python3 gerar-paginas.py` — ele regenera as páginas individuais e
   o sitemap a partir do `index.html`, e apaga a página de perfume que saiu
   ou foi renomeado.
3. Commit e push para `main`; o GitHub Pages publica sozinho em ~1 minuto.

O slug é o nome em minúsculas, sem acento, com hífen no lugar de espaços e
símbolos. Se dois nomes gerarem o mesmo slug, o segundo ganha o sufixo do
código (ex.: `scandal-n21`) — o mesmo algoritmo roda no JS do catálogo,
então os links sempre batem com as pastas geradas.
