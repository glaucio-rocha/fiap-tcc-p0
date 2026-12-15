"""Aceitação desktop do build estático com Python e Playwright."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from threading import Thread

from playwright.sync_api import expect, sync_playwright


class StaticFiles(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class Acceptance:
    def __init__(self, browser, base, width, height, alternate, evidence):
        self.context = browser.new_context(viewport={"width": width, "height": height})
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.base = base
        self.evidence = evidence / f"{width}x{height}" if evidence else None
        self.tema, self.pratica = ("módulo", "exercício") if alternate else ("tema", "prática")
        self.concluida = "concluído" if alternate else "concluída"
        self.obsoletos = r"\b(?:séries?|episódios?" + (r"|temas?|práticas?" if alternate else "") + r")\b"
        self.page.goto(base)

    def role(self, role, name):
        return self.page.get_by_role(role, name=name, exact=True)

    def button(self, name):
        self.role("button", name).click()

    def tab(self, name):
        self.role("tab", name).click()

    def heading(self, name):
        expect(self.role("heading", name)).to_be_visible()

    def contains(self, text):
        expect(self.page.locator("main")).to_contain_text(text)

    def go(self, path):
        expect(self.page.locator(".menu-bota")).to_be_visible()
        if path == "/inicio":
            self.role("link", "Início").click()
        else:
            self.page.evaluate("(path) => location.hash = path", path)
        expect(self.page).to_have_url(re.compile(re.escape("/#" + path) + "$"))

    def menu(self):
        self.page.locator(".menu-bota").click()

    def profile(self, name, group):
        self.menu()
        self.role("menuitemradio", f"{name} · {group}").click()
        expect(self.page.locator(".menu-bota")).to_contain_text(name)
        self.page.wait_for_url("**/#/administracao" if name == "Patrícia" else "**/#/inicio")

    def reset(self):
        self.menu()
        self.role("menuitem", "Restaurar demonstração").click()
        self.role("menuitem", "Confirmar restauração").click()
        self.page.wait_for_url("**/#/inicio")

    def audit_words(self):
        content = self.page.locator("body").aria_snapshot()
        assert not re.search(self.obsoletos, content, re.I), content

    def capture(self, name):
        self.audit_words()
        if self.evidence:
            self.evidence.mkdir(parents=True, exist_ok=True)
            self.page.evaluate("window.scrollTo(0, 0)")
            self.page.evaluate("""async () => {
                const visible = [...document.querySelectorAll('main img')].filter(img => {
                    const rect = img.getBoundingClientRect();
                    return rect.top < innerHeight && rect.bottom > 0;
                });
                await Promise.all(visible.map(img => img.decode()));
                await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            }""")
            self.page.screenshot(path=self.evidence / f"{name}.png", animations="disabled")

    def state(self, profile):
        return self.page.evaluate(
            "(name) => JSON.parse(localStorage.getItem('entrevozes:p0:progresso:' + name))",
            profile,
        )

    def cta(self, verb, episode):
        link = self.role("link", f"{verb} {self.pratica}" if verb != "Praticar novamente" else verb)
        expect(link).to_have_attribute("href", f"#/episodio/{episode}")
        return link

    def stage(self, index, photo, panel, alt, video=False):
        stages = self.role("navigation", f"Etapas {'do' if self.pratica == 'exercício' else 'da'} {self.pratica}")
        expect(stages.get_by_role("button")).to_have_count(5)
        for button in stages.get_by_role("button").all():
            expect(button).to_be_in_viewport(ratio=1)
        assert stages.locator("[aria-current=step]").inner_text().startswith(f"{index}.")
        expect(self.page.locator(".painel-marfim")).to_have_count(int(panel))
        if video:
            player = self.page.locator(".foto-larga video")
            expect(player).to_have_attribute("aria-label", "Vídeo da mentora")
            expect(player).to_have_attribute("poster", re.compile(r"/fotos/" + photo + r"$"))
            return
        img = self.page.locator(".foto-larga img")
        expect(img).to_have_attribute("alt", alt)
        expect(img).to_have_attribute("src", re.compile(r"/fotos/" + photo + r"$"))
        self.page.wait_for_function("document.querySelector('.foto-larga img')?.naturalWidth > 0")

    def send(self, text):
        self.page.locator("textarea").fill(text)
        self.button("Enviar resposta")
        expect(self.page.locator("blockquote")).to_contain_text(text.split(".")[0])

    def practice(self, name, episode, interlocutor, photo, first, second):
        title = "Quando o cliente tem razão" if name == "Marina" else "Quando a entrega fica abaixo do esperado"
        prefix = "marina" if name == "Marina" else "rafael"
        self.heading(title)
        self.capture(f"{prefix}-inicio")
        self.cta("Iniciar", episode).click()
        self.stage(1, "mentora.png", False, "Fotografia da mentora", video=episode == "a3")
        self.capture(f"{prefix}-01-apresentacao")
        self.button("Avançar")
        self.stage(2, photo, False, interlocutor)
        self.capture(f"{prefix}-02-cena")
        self.button("Avançar")
        self.stage(3, "mentora.png", True, "Fotografia da mentora")
        self.capture(f"{prefix}-03-resposta")
        expect(self.role("button", "Enviar resposta")).to_be_disabled()
        expect(self.role("button", "5. Fechamento")).to_be_disabled()
        self.page.locator("textarea").fill(first)
        self.button("Voltar")
        self.button("Avançar")
        expect(self.page.locator("textarea")).to_have_value(first)
        self.button("Salvar e sair")
        self.page.wait_for_url("**/#/serie/*")
        self.go("/inicio")
        self.cta("Continuar", episode).click()
        expect(self.page.locator("textarea")).to_have_value(first)
        assert episode not in self.state(name)["tentativas"]
        self.send(first)
        self.stage(4, "mentora.png", True, "Fotografia da mentora")
        assert [t["texto"] for t in self.state(name)["tentativas"][episode]] == [first]
        self.button("Salvar e sair")
        self.page.wait_for_url("**/#/serie/*")
        self.page.reload()
        self.go("/inicio")
        self.cta("Continuar", episode).click()
        expect(self.page.locator("blockquote")).to_contain_text(first)
        assert len(self.state(name)["tentativas"][episode]) == 1
        expect(self.page.get_by_role("status")).to_contain_text("Você parou na etapa Devolutiva")
        self.button("Reformular resposta")
        expect(self.page.get_by_role("status")).to_have_count(0)
        if name == "Marina":
            self.button("Falar (simulação)")
            self.button("Simular transcrição")
            expect(self.page.locator("textarea")).to_have_value(second)
        self.send(second)
        assert [t["texto"] for t in self.state(name)["tentativas"][episode]] == [first, second]
        expected_orientation = "Você retomou o histórico" if name == "Marina" else "Você convidou a pessoa"
        self.contains(expected_orientation)
        self.capture(f"{prefix}-04-devolutiva")
        self.button("Seguir para o fechamento")
        self.stage(5, "mentora.png", False, "Fotografia da mentora")
        self.capture(f"{prefix}-05-fechamento")
        self.button("Salvar e sair")
        self.page.wait_for_url("**/#/serie/*")
        self.go(f"/episodio/{episode}")
        self.stage(5, "mentora.png", False, "Fotografia da mentora")
        self.button(f"Concluir {self.pratica}")
        self.heading(f"{self.pratica.capitalize()} {self.concluida}")
        self.go("/jornada")
        self.heading(title)
        article = self.page.locator("article").filter(has=self.role("heading", title))
        article.get_by_role("button", name="Ver histórico").click()
        expect(article.locator("h3 ~ p")).to_have_count(2)
        self.capture(f"{prefix}-desenvolvimento")
        self.page.reload()
        self.heading(title)
        expect(article).to_contain_text(first)
        expect(article).to_contain_text(second)
        self.tab("Minha atividade")
        expected = ["4", "8", "41"] if name == "Marina" else ["4", "9", "47"]
        expect(self.page.locator(".metrica .numero")).to_have_text(expected)
        expect(self.page.locator("main")).not_to_contain_text(first)
        self.capture(f"{prefix}-atividade")
        self.go("/inicio")
        self.cta("Praticar novamente", episode).click()
        for _ in range(2):
            self.button("Avançar")
        self.send(first)
        self.button("Seguir para o fechamento")
        self.button(f"Concluir {self.pratica}")
        progress = self.state(name)
        assert len(progress["tentativas"][episode]) == 3
        assert sum(episodes.count(episode) for episodes in progress["serieConcluidos"].values()) == 1
        print(f"PASS {prefix}: F1/F2/F3, continuidade, repetição e recarga")

    def permission(self, title, group, enabled):
        self.tab("Catálogo")
        row = self.page.locator(".lista-linha").filter(has=self.page.get_by_text(title, exact=True))
        row.get_by_role("checkbox", name=group).set_checked(enabled)

    def run(self):
        self.practice("Marina", "a3", "Fotografia da cliente", "cliente.png",
                      "Vou verificar", "Reconheço que você já nos procurou duas vezes.")
        self.go("/serie/a")
        self.heading("Clientes insatisfeitos")
        self.contains(f"3 de 5 {self.pratica}s {self.concluida}s")
        self.capture("tema-clientes")
        self.go("/episodio/a5")
        self.contains("Prévia do P0")
        expect(self.role("button", f"Concluir {self.pratica}")).to_have_count(0)
        self.go("/episodio/p2")
        self.contains("ordem sequencial")
        self.profile("Rafael", "Liderança")
        self.practice("Rafael", "l2", "Fotografia da colaboradora", "colaboradora.png",
                      "Precisamos conversar", "Faltaram as fontes. O que aconteceu?")
        self.profile("Patrícia", "Administração")
        expect(self.page.locator(".metrica .numero")).to_have_text(["84", "216", "47"])
        self.page.locator("select").select_option("Liderança")
        expect(self.page.locator(".metrica .numero")).to_have_text(["32", "96", "18"])
        self.tab("Grupos")
        self.contains(f"5 {self.tema}s disponíveis")
        self.permission("Clientes insatisfeitos", "Atendimento", False)
        self.permission("Primeira liderança", "Liderança", False)
        self.capture("administracao-catalogo")
        expect(self.page.locator("main")).not_to_contain_text("Faltaram as fontes.")
        self.go("/jornada")
        self.heading("Administração")
        self.profile("Marina", "Atendimento")
        self.heading("Conversas difíceis")
        expect(self.role("link", f"Iniciar {self.pratica}")).to_have_count(0)
        expect(self.role("link", f"Conhecer {self.tema}")).to_have_attribute("href", "#/serie/c")
        expect(self.page.locator('[aria-labelledby="t-jornada"] .capa')).to_have_count(3)
        self.capture("inicio-apenas-previas")
        self.go("/episodio/a3")
        self.contains("indisponível para o seu grupo")
        self.go("/serie/a")
        self.contains("indisponível para o seu grupo")
        self.go("/explorar")
        self.heading(f"Explorar {self.tema}s")
        expect(self.role("button", "Liderança")).to_have_count(0)
        expect(self.page.locator('a[href="#/serie/a"]')).to_have_count(0)
        search = self.role("searchbox", f"Buscar {self.tema} ou categoria")
        search.fill("busca sem resultados")
        self.heading(f"Nenhum {self.tema} corresponde")
        self.button("Atendimento")
        expect(search).to_have_value("")
        expect(self.page.locator('a[href="#/serie/p"]')).to_be_visible()
        self.button("Comunicação")
        expect(self.page.locator('a[href="#/serie/c"]')).to_be_visible()
        expect(self.page.locator('a[href="#/serie/p"]')).to_have_count(0)
        self.button("Limpar filtros e pesquisa")
        expect(self.page.locator('a[href="#/serie/p"]')).to_be_visible()
        self.audit_words()
        self.profile("Rafael", "Liderança")
        expect(self.role("link", f"Iniciar {self.pratica}")).to_have_count(0)
        self.go("/episodio/l2")
        self.contains("indisponível para o seu grupo")
        self.profile("Patrícia", "Administração")
        self.tab("Catálogo")
        checks = self.page.get_by_role("checkbox", name="Atendimento", exact=True)
        for check in checks.all():
            check.set_checked(False)
        self.profile("Marina", "Atendimento")
        self.heading(f"Nenhum {self.tema} disponível no momento")
        expect(self.role("heading", "Continue praticando")).to_have_count(0)
        self.capture("inicio-sem-conteudo")
        self.profile("Patrícia", "Administração")
        self.permission("Atendimento na nossa empresa", "Atendimento", True)
        self.profile("Marina", "Atendimento")
        self.heading("Atendimento na nossa empresa")
        expect(self.role("heading", "Continue praticando")).to_have_count(0)
        self.role("link", f"Conhecer {self.tema}").click()
        expect(self.role("link", "Ver ficha")).to_have_count(1)
        self.role("link", "Ver ficha").click()
        self.contains("Prévia do P0")
        self.profile("Patrícia", "Administração")
        self.permission("Clientes insatisfeitos", "Atendimento", True)
        self.permission("Primeira liderança", "Liderança", True)
        self.profile("Rafael", "Liderança")
        self.cta("Praticar novamente", "l2")
        assert len(self.state("Rafael")["tentativas"]["l2"]) == 3
        self.profile("Marina", "Atendimento")
        self.cta("Praticar novamente", "a3")
        assert len(self.state("Marina")["tentativas"]["a3"]) == 3
        self.reset()
        self.cta("Iniciar", "a3")
        assert set(self.state("Marina")["tentativas"]) == {"a2"}
        # Formato legado do P0, com lista vazia e rascunho que já estava em devolutiva.
        self.page.evaluate("""() => {
            const key = 'entrevozes:p0:progresso:Marina';
            const progress = JSON.parse(localStorage.getItem(key));
            progress.tentativas.a3 = [];
            progress.rascunho.a3 = { etapa: 'Devolutiva', texto: 'Vou consultar.' };
            delete progress.iniciadas;
            localStorage.setItem(key, JSON.stringify(progress));
        }""")
        self.page.reload()
        self.go("/inicio")
        self.cta("Continuar", "a3").click()
        expect(self.page.locator("blockquote")).to_contain_text("Vou consultar.")
        assert self.state("Marina")["tentativas"]["a3"] == []
        self.button("Reformular resposta")
        self.send("Vou conferir.")
        assert [t["texto"] for t in self.state("Marina")["tentativas"]["a3"]] == ["Vou conferir."]
        assert not self.errors, self.errors
        self.context.close()
        print(f"PASS {self.tema}/{self.pratica}: catálogo, permissões, filtros, bloqueio e restauração")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("web_root", type=Path)
    parser.add_argument("--base", default="/")
    parser.add_argument("--resolution", default="1440x900")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--alternate", action="store_true")
    args = parser.parse_args()
    handler = partial(StaticFiles, directory=str(args.web_root.resolve()))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                width, height = map(int, args.resolution.split("x"))
                base = f"http://127.0.0.1:{server.server_port}{args.base}"
                print(f"Chromium {browser.version}, {args.base}, {args.resolution}")
                Acceptance(browser, base, width, height, args.alternate, args.evidence).run()
                browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
