"""Aceitação da mídia original, com Chromium e Playwright Python."""
import argparse
from contextlib import ExitStack
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
import re
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from task003 import StaticFiles


VIDEO = "/videos/a3/a3-01-abertura.mp4"
FALA = "Já precisou atender alguém que estava muito irritado e, para complicar, tinha toda a razão?"


def area(page):
    return page.locator('section[aria-labelledby="t-apresentacao"] .foto-larga')


def layout(page):
    return page.evaluate("""() => ({
        altura: document.documentElement.scrollHeight,
        largura: document.documentElement.scrollWidth,
        midia: document.querySelector('[aria-labelledby=t-apresentacao] .foto-larga').getBoundingClientRect().toJSON(),
        avancar: [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Avançar')
            .getBoundingClientRect().toJSON()
    })""")


def capture(page, folder, name):
    if folder:
        folder.mkdir(parents=True, exist_ok=True)
        page.evaluate("""async () => {
            const imagens = [...document.querySelectorAll('main img')];
            await Promise.all(imagens.map(img => img.decode()));
            await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        }""")
        page.screenshot(path=folder / f"{name}.png", animations="disabled")


def button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def next_stage(page):
    button(page, "Avançar").click()


def open_baseline(browser, base, size, evidence):
    context = browser.new_context(viewport=size)
    page = context.new_page()
    page.goto(base)
    page.evaluate("location.hash = '/episodio/a3'")
    img = area(page).locator("img")
    expect(img).to_be_visible()
    img.evaluate("(img) => img.decode()")
    geometry = layout(page)
    capture(page, evidence, "00-antes")
    context.close()
    return geometry


def play_test(browser, base, size, evidence, baseline):
    context = browser.new_context(viewport=size)
    page = context.new_page()
    requests, errors = [], []
    page.on("request", lambda request: requests.append(request.url))
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(base)
    page.get_by_role("link", name="Conhecer tema", exact=True).click()
    expect(page.get_by_role("heading", name="Clientes insatisfeitos")).to_be_visible()
    assert not any("/videos/" in url for url in requests)
    print("T01 PASS: nenhuma requisição de vídeo no catálogo e no tema")
    page.locator('.hero a[href="#/episodio/a3"]').click()
    video = page.locator("video")
    expect(video).to_be_visible()
    expect(video).to_have_attribute("src", re.compile(re.escape(VIDEO) + "$"))
    expect(video).to_have_attribute("poster", re.compile(r"/fotos/mentora\.png$"))
    expect(video.locator("track")).to_have_attribute("srclang", "pt-BR")
    expect(page.locator(".painel-marfim")).to_have_count(0)
    expect(button(page, "Pausar vídeo")).to_be_visible()
    page.wait_for_function("document.querySelector('video').currentTime > 1.7")
    info = video.evaluate("""v => ({
        width:v.videoWidth, height:v.videoHeight, inline:v.playsInline,
        mute:v.muted, volume:v.volume, bytes:v.webkitAudioDecodedByteCount, loop:v.loop,
        cues:v.textTracks[0].cues?.length, active:v.textTracks[0].activeCues?.[0]?.text
    })""")
    assert (info["width"], info["height"]) == (1280, 720), info
    assert info["inline"] and not info["mute"] and not info["loop"] and info["volume"] > 0, info
    assert info["bytes"] > 0 and info["cues"] == 2 and "irritado" in info["active"], info
    capture(page, evidence, "01-reproduzindo")
    print("T02/T03 PASS: autoplay após clique, vídeo 1280×720, volume ativo e bytes de áudio decodificados", info["bytes"])
    initial = layout(page)
    if baseline:
        assert initial == baseline, (initial, baseline)
    assert initial["largura"] == size["width"]
    for step in page.locator("nav.etapas button").all():
        expect(step).to_be_in_viewport(ratio=1)
    button(page, "Pausar vídeo").focus()
    page.keyboard.press("Space")
    expect(button(page, "Reproduzir vídeo")).to_be_focused()
    assert video.evaluate("v => v.paused")
    expect(button(page, "Desativar áudio")).to_be_visible()
    button(page, "Desativar áudio").click()
    assert video.evaluate("v => v.muted")
    button(page, "Ativar áudio").click()
    assert not video.evaluate("v => v.muted")
    capture(page, evidence, "02-controles-pausado")
    button(page, "Reproduzir vídeo").click()
    expect(button(page, "Pausar vídeo")).to_be_visible()
    print("T05 PASS: pausa pelo teclado e retomada")
    page.wait_for_function("""document.querySelector('video').textTracks[0]
        .activeCues?.[0]?.text.includes('tinha toda a razão')""")
    expect(button(page, "Repetir vídeo")).to_be_visible(timeout=12000)
    ended = video.evaluate("""v => {
        const canvas = document.createElement('canvas');
        canvas.width = 16; canvas.height = 9;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(v, 0, 0, 16, 9);
        return {ended:v.ended, time:v.currentTime, duration:v.duration,
            colored:[...ctx.getImageData(0,0,16,9).data].some((n,i) => i%4!==3 && n>80)};
    }""")
    assert ended["ended"] and ended["colored"] and ended["time"] >= ended["duration"] - .05, ended
    expect(page.locator('nav.etapas [aria-current="step"]')).to_contain_text("Apresentação")
    assert layout(page) == initial
    capture(page, evidence, "03-ultimo-quadro")
    print("T07 PASS: quadro final desenhável e etapa preservada no fim natural")
    button(page, "Repetir vídeo").click()
    expect(button(page, "Pausar vídeo")).to_be_visible()
    assert video.evaluate("v => v.currentTime < 2 && !v.ended")
    print("T06 PASS: repetição a partir do começo")
    old = video.element_handle()
    next_stage(page)
    expect(page.locator('nav.etapas [aria-current="step"]')).to_contain_text("Cena")
    expect(video).to_have_count(0)
    assert old.evaluate("v => v.paused && !v.isConnected && !v.hasAttribute('src')")
    capture(page, evidence, "04-cena")
    print("T08 PASS: avanço manual para Cena e desmontagem do vídeo")
    button(page, "1. Apresentação").click()
    expect(button(page, "Pausar vídeo")).to_be_visible()
    second_video = video.element_handle()
    page.get_by_role("link", name="Início", exact=True).click()
    expect(video).to_have_count(0)
    assert second_video.evaluate("v => v.paused && !v.isConnected && !v.hasAttribute('src')")
    print("T09 PASS: áudio interrompido ao sair")
    page.get_by_role("link", name="Iniciar prática", exact=True).click()
    expect(button(page, "Pausar vídeo")).to_be_visible()
    expect(video).to_have_count(1)
    assert old.evaluate("v => v.paused") and second_video.evaluate("v => v.paused")
    print("T10 PASS: uma única instância ao retornar")
    next_stage(page)
    next_stage(page)
    page.locator("textarea").fill("Vou verificar.")
    button(page, "Enviar resposta").click()
    button(page, "Salvar e sair").click()
    expect(page.get_by_role("heading", name="Clientes insatisfeitos")).to_be_visible()
    page.reload()
    expect(page.get_by_role("heading", name="Clientes insatisfeitos")).to_be_visible()
    expect(page.locator(".hero a[href='#/episodio/a3']")).to_contain_text("Continuar prática")
    before_requests = sum(VIDEO in url for url in requests)
    page.locator(".hero a[href='#/episodio/a3']").click()
    expect(page.locator("blockquote")).to_contain_text("Vou verificar")
    expect(video).to_have_count(0)
    assert sum(VIDEO in url for url in requests) == before_requests
    page.get_by_role("link", name="Minha jornada").click()
    expect(page.locator("article").filter(has_text="Quando o cliente tem razão")).to_contain_text("Vou verificar.")
    progress = page.evaluate("""JSON.parse(localStorage.getItem('entrevozes:p0:progresso:Marina'))""")
    assert len(progress["tentativas"]["a3"]) == 1 and "a3" not in progress["serieConcluidos"]["a"]
    print("T13 PASS: devolutiva retomada sem vídeo e tentativa persistida uma vez")
    page.locator(".menu-bota").click()
    page.get_by_role("menuitemradio", name="Rafael · Liderança").click()
    page.get_by_role("link", name="Iniciar prática", exact=True).click()
    expect(page.locator(".foto-larga img")).to_have_attribute("alt", "Fotografia da mentora")
    expect(video).to_have_count(0)
    assert not errors, errors
    print("T12 PASS: l2 continua usando foto")
    print("T15/T16 PASS: legenda ativa, teclado e layout estável", size)
    context.close()


def blocked_and_fallback(browser, base, size, evidence):
    with browser.new_context(viewport=size) as context:
        page = context.new_page()
        page.goto(base + "#/episodio/a3")
        start = button(page, "Reproduzir vídeo")
        expect(start).to_be_visible()
        expect(page.locator("video")).to_have_js_property("paused", True)
        page.wait_for_function("""(() => {
            const v = document.querySelector('video');
            return v.readyState >= 2 && v.paused && !v.currentTime && !v.muted;
        })()""")
        capture(page, evidence, "05-autoplay-bloqueado")
        start.focus()
        page.keyboard.press("Enter")
        expect(button(page, "Pausar vídeo")).to_be_visible()
        print("T04 PASS: acesso direto bloqueado, início com áudio por um Enter")

    with browser.new_context(viewport=size) as context:
        page = context.new_page()
        page.route("**/a3-01-abertura.mp4", lambda route: route.fulfill(status=404))
        warnings = []
        page.on("console", lambda msg: warnings.append(msg.text) if msg.type == "warning" else None)
        page.goto(base + "#/episodio/a3")
        expect(area(page).locator("img")).to_be_visible()
        expect(area(page)).to_contain_text(FALA)
        expect(page.locator("video")).to_have_count(0)
        assert any("vídeo indisponível" in msg for msg in warnings)
        capture(page, evidence, "06-fallback")
        next_stage(page)
        expect(page.locator('nav.etapas [aria-current="step"]')).to_contain_text("Cena")
        print("T11 PASS: HTTP 404, foto e transcrição, diagnóstico e avanço")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("web_root", type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--base", default="/")
    parser.add_argument("--resolution", default="1366x768")
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    width, height = map(int, args.resolution.split("x"))
    size = {"width": width, "height": height}
    with ExitStack() as stack:
        server = stack.enter_context(ThreadingHTTPServer(("127.0.0.1", 0), partial(StaticFiles, directory=args.web_root)))
        original = None
        if args.baseline:
            original = stack.enter_context(ThreadingHTTPServer(("127.0.0.1", 0), partial(StaticFiles, directory=args.baseline)))
            Thread(target=original.serve_forever, daemon=True).start()
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            root = f"http://127.0.0.1:{server.server_port}"
            with sync_playwright() as p:
                browser = p.chromium.launch(args=["--autoplay-policy=document-user-activation-required"])
                baseline = open_baseline(browser, f"http://127.0.0.1:{original.server_port}/", size, args.evidence) if original else None
                play_test(browser, root + args.base, size, args.evidence, baseline)
                blocked_and_fallback(browser, root + args.base, size, args.evidence)
                browser.close()
            print(f"T14 PASS: arquivos e rotas sob {args.base}")
        finally:
            server.shutdown()
            if original:
                original.shutdown()


if __name__ == "__main__":
    main()
