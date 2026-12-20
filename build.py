"""Monta o HTML estático. Não requer bibliotecas externas nem servidor de aplicação."""

import json
import os
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
products = json.loads((ROOT / "products.json").read_text(encoding="utf8"))
template = (ROOT / "page.tpl").read_text(encoding="utf8")
for part in (ROOT / "sections").glob("*.html"):
    template = template.replace("@" + part.stem, part.read_text(encoding="utf8"))

details = json.loads((ROOT / "details.json").read_text(encoding="utf8"))
images = []
shortcuts = []
cards = []
items = []
for i, product in enumerate(products, 1):
    name, sector, description, category, slug = product
    url = "https://scholas-ai.com.br/#" + slug
    items.append({"@type": "ListItem", "position": i, "name": name, "url": url})
    info = details[slug]
    features = "".join(f"<li>{escape(text)}</li>" for text in info["features"])
    shortcuts.append(f'<a class="portfolio__link" href="#{slug}"><span>{escape(sector)}</span>{escape(name)}</a>')
    tiles = []
    for number, caption in enumerate(info["screens"], 1):
        path = f"assets/products/{slug}/{number}.webp"
        images.append(path)
        tiles.append(f"""    <a class="gallery__tile" href="{path}" aria-label="Ampliar {escape(name)} · {escape(caption)}">
      <img class="gallery__image" src="{path}" loading="lazy" decoding="async" alt="{escape(caption)}">
      <span class="gallery__expand" aria-hidden="true">＋</span>
    </a>""")
    mosaic = "\n".join(tiles)
    cards.append(f"""<article class="product" id="{slug}" data-category="{escape(category)}">
  <div class="product__copy">
    <small class="product__sector">{i:02} / {escape(sector)}</small>
    <h3 class="product__name">{escape(name)}</h3>
    <p class="product__audience">{escape(info["audience"])}</p>
    <p class="product__summary">{escape(description)}</p>
    <ul class="product__features">{features}</ul>
    <a class="product__contact" href="mailto:contato@scholas-ai.com.br?subject={quote(name)}" aria-label="Fale conosco sobre {escape(name)}">Fale conosco ↗</a>
    <a class="product__back" href="#produtos">Catálogo ↑</a>
  </div>
  <figure class="gallery" data-name="{escape(name)}">
{mosaic}
    <figcaption class="gallery__caption">Telas de demonstração · Selecione uma imagem para ampliar</figcaption>
  </figure>
</article>""")
schema = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    "name": "Produtos Scholas",
    "itemListElement": items,
}
page = template.replace("@count", str(len(products))).replace("@shortcuts", "\n".join(shortcuts)).replace("@cards", "\n".join(cards))
page = page.replace(
    "</head>",
    '<script type="application/ld+json">'
    + json.dumps(schema, ensure_ascii=False)
    + "</script>\n</head>",
)
(ROOT / "index.html").write_text(page, encoding="utf8")

# Pacote de publicação com uma lista explícita de arquivos públicos.
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

public = [
    "index.html",
    "robots.txt",
    "sitemap.xml",
    "assets/base.css",
    "assets/sections.css",
    "assets/outsourcing.css",
    *sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "assets/tech").glob("*.svg")),
    "assets/catalog.css",
    "assets/brand.svg",
    "assets/brand-inverse.svg",
    "assets/mark.svg",
    "assets/apple-touch-icon.png",
    "favicon.ico",
    "assets/scholas.png",
    "assets/menu.js",
    "assets/motion.css",
    "assets/gallery.css",
    "assets/gallery.js",
    *images,
    "assets/catalog.js",
]
# Apenas o pacote do Pages usa o endereço da implantação, incluindo o subdiretório.
base_url = os.environ.get("PAGES_BASE_URL", "https://scholas-ai.com.br").rstrip("/") + "/"
with ZipFile(ROOT / "scholas-web.zip", "w", compression=ZIP_DEFLATED) as bundle:
    for path in public:
        content = (ROOT / path).read_bytes()
        if path in ("index.html", "robots.txt", "sitemap.xml"):
            content = content.replace(b"https://scholas-ai.com.br/", base_url.encode("utf8"))
        bundle.writestr(ZipInfo(path), content, compress_type=ZIP_DEFLATED)
