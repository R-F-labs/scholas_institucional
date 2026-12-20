"""Testa o pacote de publicação sem servidor e sem conexões externas."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent
SIZES = [
    (320, 640), (360, 800), (390, 844), (430, 932), (667, 375),
    (740, 900), (741, 900), (768, 1024), (844, 390), (960, 800),
    (961, 800), (1024, 768), (1280, 720), (1440, 900), (1920, 1080),
]


def check_layout(page, width, height):
    page.set_viewport_size({"width": width, "height": height})
    assert page.evaluate("document.body.scrollWidth <= innerWidth"), width
    assert page.locator(".product:visible").count() == 8
    assert page.locator(".gallery__tile").count() == 24
    assert page.locator(".nav__toggle").is_visible() == (width <= 740)
    assert page.evaluate("""() => [...document.querySelectorAll(
      '.product, .gallery, .hero, .base, .nav, .portfolio__index, .faq, .contact'
    )].every(el => el.scrollWidth <= el.clientWidth + 1)"""), width
    print(f"{width} x {height} OK")


def check_controls(page):
    if page.locator(".nav__toggle").is_visible():
        page.locator(".nav__toggle").click()
        expect(page.locator(".nav__links")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator(".nav__toggle")).to_be_focused()
        page.locator(".nav__toggle").click()
        page.locator('.nav__links [href="#produtos"]').click()
        expect(page.locator(".nav__links")).to_be_hidden()
    for name, count in [("Gestão", 4), ("Comunicação", 1), ("Mercado pet", 1),
                        ("Educação", 2), ("Todos", 8)]:
        page.get_by_role("button", name=name, exact=True).click()
        expect(page.locator(".product:visible")).to_have_count(count)
        expect(page.locator(".portfolio__link:visible")).to_have_count(count)
    page.locator('.portfolio__link[href="#talos"]').click()
    page.get_by_role("button", name="Educação").click()
    page.evaluate("location.hash = 'produtos'")
    page.evaluate("location.hash = 'talos'")
    expect(page.locator("#talos")).to_be_in_viewport()
    items = page.locator(".faq__item")
    expect(items).to_have_count(6)
    for item in items.all():
        item.locator("summary").click()
        expect(item.locator("p")).to_be_visible()
        item.locator("summary").click()
        expect(item.locator("p")).to_be_hidden()


def check_viewer(page):
    link = page.locator(".gallery__tile").first
    link.click()
    dialog = page.locator(".viewer")
    expect(dialog).to_be_visible()
    assert dialog.evaluate("""dialog => [...dialog.querySelectorAll('button')].every(button => {
      const rect = button.getBoundingClientRect();
      const icon = button.querySelector('svg').getBoundingClientRect();
      return Math.abs(rect.left + rect.right - icon.left - icon.right) < 1 &&
        Math.abs(rect.top + rect.bottom - icon.top - icon.bottom) < 1;
    })""")
    assert dialog.evaluate("e => getComputedStyle(e).transitionDuration === '0s'")
    expect(dialog.locator("img")).to_have_attribute("alt", link.locator("img").get_attribute("alt"))
    page.keyboard.press("ArrowLeft")
    expect(dialog.locator(".viewer__image--outgoing")).to_have_count(0)
    expect(dialog.locator("img")).to_have_attribute("src", page.locator(".gallery__tile").nth(2).evaluate("a=>a.href"))
    dialog.locator('[data-action="next"]').click()
    expect(dialog.locator(".viewer__caption")).to_contain_text("1 / 3")
    dialog.locator('[data-action="zoom"]').click()
    assert dialog.locator(".viewer__frame").evaluate("e=>e.scrollWidth > e.clientWidth")
    assert dialog.evaluate("e=>e.scrollWidth <= e.clientWidth")
    dialog.locator('[data-action="zoom"]').click()
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    expect(link).to_be_focused()


def main():
    with TemporaryDirectory() as directory, ZipFile(ROOT / "scholas-web.zip") as bundle:
        assert not bundle.testzip()
        html = bundle.read("index.html").decode("utf8").lower()
        for term in ("scholas-al", "scholasai al", "privado", "atlas", "chão de fábrica"):
            assert term not in html
        assert html.count('id="scholasai"') == 1
        assert html.count("mailto:contato@scholas-ai.com.br?subject=") == 9
        assert html.count('class="stack__tile"') == 13
        assert "scholas 2027. todos os direitos reservados." in html
        for file in bundle.namelist():
            assert bundle.read(file) == (ROOT / file).read_bytes()
        bundle.extractall(directory)
        url = (Path(directory) / "index.html").as_uri()
        with sync_playwright() as engine:
            browser = engine.chromium.launch(channel=os.getenv("BROWSER_CHANNEL"))
            page = browser.new_page(reduced_motion="reduce")
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("requestfailed", lambda request: errors.append(request.url))
            page.route("http**", lambda route: route.abort())
            page.goto(url)
            page.set_default_timeout(4000)
            assert page.evaluate("getComputedStyle(document.documentElement).scrollBehavior") == "auto"
            page.evaluate("""async () => Promise.all(Array.from(document.querySelectorAll("img[src]"), img => {
              img.loading = 'eager';
              return img.decode();
            }))""")
            assert page.evaluate("""() => [...document.querySelectorAll('a[href^="#"]')]
                .every(a => !a.hash || document.getElementById(a.hash.slice(1)))""")
            for width, height in SIZES:
                check_layout(page, width, height)
                if width in (320, 390, 667, 768, 1024, 1440):
                    check_controls(page)
                    check_viewer(page)
            page.emulate_media(reduced_motion="no-preference")
            assert page.evaluate("getComputedStyle(document.documentElement).scrollBehavior") == "smooth"
            assert not errors, errors
            touch = browser.new_page(
                is_mobile=True, has_touch=True, viewport={"width": 390, "height": 844}
            )
            touch.route("http**", lambda route: route.abort())
            touch.on("pageerror", lambda error: errors.append(str(error)))
            touch.goto(url)
            touch.locator(".nav__toggle").tap()
            expect(touch.locator(".nav__links")).to_be_visible()
            touch.locator(".nav__toggle").tap()
            expect(touch.locator(".nav__links")).to_be_hidden()
            touch.locator(".hero__actions .cta").tap()
            expect(touch.locator(".portfolio__bar")).to_be_in_viewport()
            touch.wait_for_function("Math.abs(document.querySelector('#produtos').getBoundingClientRect().top - 16) < 2", timeout=4000)
            touch.evaluate("""() => {
              window.fades = [];
              document.querySelector('.viewer').addEventListener('transitionrun', event => {
                if (event.target.matches('.viewer') && !event.pseudoElement && event.propertyName === 'opacity')
                  window.fades.push(event.target.classList.contains('viewer--closing') ? 'out' : 'in');
              });
            }""")
            touch.locator(".gallery__tile").first.tap()
            touch.wait_for_function("window.fades[0] === 'in' && getComputedStyle(document.querySelector('.viewer')).opacity === '1'", timeout=3000)
            touch.locator('[data-action="next"]').tap()
            touch.wait_for_function("""() => {
              const old = document.querySelector('.viewer__image--outgoing');
              if (!old) return false;
              const opacity = Number(getComputedStyle(old).opacity);
              const next = document.querySelector('.viewer__image:not(.viewer__image--outgoing)');
              return opacity > 0 && opacity < 1 && next.naturalWidth > 0 &&
                old.getBoundingClientRect().top === next.getBoundingClientRect().top;
            }""", timeout=3000)
            touch.keyboard.press("ArrowRight")
            touch.keyboard.press("ArrowLeft")
            expect(touch.locator(".viewer__frame img")).to_have_count(1)
            expect(touch.locator(".viewer__caption")).to_contain_text("2 / 3")
            touch.locator('[data-action="close"]').tap()
            expect(touch.locator(".viewer")).to_be_hidden()
            assert touch.evaluate("window.fades") == ["in", "out"]
            faq = touch.locator(".faq__item").first
            faq.locator("summary").tap()
            expect(faq.locator("p")).to_be_in_viewport()
            faq.locator("summary").tap()
            expect(faq.locator("p")).to_be_hidden()
            assert not errors, errors
            browser.close()
        print("Navegação, filtros, imagens, zoom, teclado e movimento reduzido OK")


if __name__ == "__main__":
    main()
