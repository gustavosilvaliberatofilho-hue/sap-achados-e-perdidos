from behave import given, then, when


@given('que a janela do navegador tem largura "{largura:d}" e altura "{altura:d}"')
def step_definir_janela(context, largura, altura):
    # RN18 - ver docs/01-escopo-e-regras.md
    context.page.set_viewport_size({"width": largura, "height": altura})


@when('a janela passa a ter largura "{largura:d}" e altura "{altura:d}"')
def step_mudar_janela(context, largura, altura):
    # RN18 - ver docs/01-escopo-e-regras.md
    step_definir_janela(context, largura, altura)


@when("alguém abre a tela de entrada")
def step_abrir_tela_entrada(context):
    # RN01, RN18 - ver docs/01-escopo-e-regras.md
    context.page.goto(f"{context.base_url}/")


@then("a folha de estilos responsiva é aplicada")
def step_folha_estilos_aplicada(context):
    # RN18 - ver docs/01-escopo-e-regras.md
    assert context.page.locator('link[href*="estilos.css"]').count() == 1
    cor = context.page.evaluate(
        "getComputedStyle(document.documentElement).getPropertyValue('--verde-primario').trim()"
    )
    assert cor.startswith("#")


@then("o fundo, os cartões, os campos e os botões têm contornos visíveis")
def step_contornos_visiveis(context):
    context.page.locator(".form-control").first.focus()
    context.page.wait_for_timeout(250)
    resultado = context.page.evaluate(
        """() => {
            const raiz = getComputedStyle(document.documentElement);
            const temCor = valor => valor
                && valor !== "rgba(0, 0, 0, 0)"
                && valor !== "transparent"
                && valor !== "rgb(255, 255, 255)";
            const temContorno = seletor => {
                const elemento = document.querySelector(seletor);
                if (!elemento) return false;
                const estilo = getComputedStyle(elemento);
                return parseFloat(estilo.borderTopWidth) >= 1
                    && temCor(estilo.borderTopColor);
            };
            const campo = document.querySelector(".form-control");
            return {
                fundo: getComputedStyle(document.body).backgroundColor,
                cartao: temContorno(".card"),
                campo: temContorno(".form-control"),
                botao: temContorno(".btn-outline-secondary"),
                foco: getComputedStyle(campo).boxShadow,
                azul: raiz.getPropertyValue("--azul-primario").trim(),
                vermelho: raiz.getPropertyValue("--vermelho-primario").trim()
            };
        }"""
    )
    assert resultado["fundo"] != "rgb(255, 255, 255)", resultado
    assert resultado["cartao"], resultado
    assert resultado["campo"], resultado
    assert resultado["botao"], resultado
    assert "11, 92, 168" in resultado["foco"], resultado
    assert resultado["azul"].startswith("#"), resultado
    assert resultado["vermelho"].startswith("#"), resultado


@then("o conteúdo da tela não tem rolagem horizontal")
def step_sem_rolagem_horizontal(context):
    # RN18 - ver docs/01-escopo-e-regras.md
    largura_pagina = context.page.evaluate("document.documentElement.scrollWidth")
    largura_janela = context.page.evaluate("window.innerWidth")
    assert largura_pagina <= largura_janela + 1


@then('os campos "{campo1}" e "{campo2}" e o botão "{botao}" estão visíveis')
def step_campos_e_botao_visiveis(context, campo1, campo2, botao):
    # RN01, RN18 - ver docs/01-escopo-e-regras.md
    for campo in (campo1, campo2):
        assert context.page.get_by_label(campo, exact=True).is_visible()
    assert context.page.get_by_role("button", name=botao, exact=True).is_visible()


@then("os campos de acesso usam teclado de texto no celular")
def step_campos_acesso_teclado_texto(context):
    # RN01, RN18 - ver docs/01-escopo-e-regras.md
    assert context.page.locator("#matricula").get_attribute("type") == "text"
    assert context.page.locator("#senha").get_attribute("type") == "password"
    assert context.page.locator("#matricula").get_attribute("inputmode") == "text"
    assert context.page.locator("#senha").get_attribute("inputmode") == "text"


@then("a barra de navegação superior mostra o nome do sistema e o perfil ativo")
def step_barra_navegacao(context):
    # RN02, RN18 - ver docs/01-escopo-e-regras.md
    barra = context.page.locator(".barra-sistema")
    assert barra.count() == 1
    assert "Achados e Perdidos" in barra.inner_text()
    perfil = barra.locator(".barra-sistema__perfil").inner_text().strip()
    assert perfil in ("COMUNIDADE", "ADMIN_SADI")


@then("a busca e a lista de itens estão visíveis sem rolagem horizontal")
def step_busca_lista_visiveis(context):
    # RN02, RN18 - ver docs/01-escopo-e-regras.md
    assert context.page.locator("#q").is_visible()
    assert context.page.locator("a.list-group-item").first.is_visible()
    largura_pagina = context.page.evaluate("document.documentElement.scrollWidth")
    largura_janela = context.page.evaluate("window.innerWidth")
    assert largura_pagina <= largura_janela + 1


def _quantidade_colunas_lista(context):
    posicoes = context.page.locator("a.list-group-item").evaluate_all(
        """elements => elements.map(element => {
            const caixa = element.getBoundingClientRect();
            return { x: Math.round(caixa.left), y: Math.round(caixa.top) };
        })"""
    )
    return sum(posicao["y"] == posicoes[0]["y"] for posicao in posicoes) if posicoes else 0


@then("a lista de itens usa uma coluna no celular")
def step_lista_uma_coluna(context):
    # RN18 - ver docs/01-escopo-e-regras.md
    assert not context.page.evaluate("window.matchMedia('(min-width: 769px)').matches")
    assert _quantidade_colunas_lista(context) == 1


@then("a lista de itens usa duas colunas no computador")
def step_lista_duas_colunas(context):
    # RN18 - ver docs/01-escopo-e-regras.md
    assert context.page.evaluate("window.matchMedia('(min-width: 769px)').matches")
    assert _quantidade_colunas_lista(context) == 2


@then("o cartão de detalhe usa layout de computador")
def step_cartao_layout_computador(context):
    # RN18 - ver docs/01-escopo-e-regras.md
    assert context.page.evaluate("window.matchMedia('(min-width: 769px)').matches")
    caixa = context.page.locator("main.container .cartao-pagina").first.bounding_box()
    assert caixa is not None
    assert caixa["width"] >= 600


@then('o botão "{botao1}" e o botão "{botao2}" estão visíveis')
def step_botoes_visiveis(context, botao1, botao2):
    # RN03, RN18 - ver docs/01-escopo-e-regras.md
    for nome in (botao1, botao2):
        assert context.page.get_by_role("link", name=nome, exact=True).is_visible()


@then("os blocos de ações do detalhe ficam visíveis e separados")
def step_blocos_acoes_detalhe(context):
    blocos = context.page.locator(".bloco-acoes")
    assert blocos.count() == 3
    posicoes = []
    for bloco in blocos.all():
        assert bloco.is_visible()
        posicoes.append(bloco.bounding_box()["y"])
    assert posicoes == sorted(posicoes)


@then("os botões das ações do detalhe mantêm largura moderada")
def step_botoes_acoes_detalhe_largura(context):
    for botao in context.page.locator(".bloco-acoes .btn").all():
        caixa = botao.bounding_box()
        assert caixa is not None
        assert 120 <= caixa["width"] <= 320


@then("a busca do histórico e a tabela ficam visíveis")
def step_historico_visivel(context):
    # RN14, RN16, RN18 - ver docs/01-escopo-e-regras.md
    assert context.page.locator("#campo-pesquisa-historico").is_visible()
    assert context.page.locator("#lista-historico-geral table").is_visible()
    largura_pagina = context.page.evaluate("document.documentElement.scrollWidth")
    largura_janela = context.page.evaluate("window.innerWidth")
    assert largura_pagina <= largura_janela + 1


@then('os botões "{botao1}" e "{botao2}" ficam alinhados no cartão')
def step_botoes_alinhados(context, botao1, botao2):
    # RN03, RN18 - ver docs/01-escopo-e-regras.md
    cartao = context.page.locator("article.cartao-pendente").first
    primeiro = cartao.get_by_role("button", name=botao1, exact=True).bounding_box()
    segundo = cartao.get_by_role("button", name=botao2, exact=True).bounding_box()
    assert primeiro is not None and segundo is not None
    assert abs(primeiro["y"] - segundo["y"]) <= 4, (primeiro, segundo)
