from PIL import Image

from src.infrastructure.armazenamento import converter_para_data_uri


def foto_data_uri(cor="green"):
    # RN04 - os objetos de teste usam a mesma foto embutida do cadastro
    return converter_para_data_uri(Image.new("RGB", (12, 12), cor))


def ir_para_inicio(context):
    # RN03, RN05 - navegação normal pelos botões/links das telas
    if context.page.url.rstrip("/") == f"{context.base_url}/inicio":
        return
    if context.page.get_by_role("link", name="Início").count():
        context.page.get_by_role("link", name="Início").click()
        return
    context.page.get_by_role("link", name="Voltar").click()
    ir_para_inicio(context)


def abrir_consulta(context):
    # RN03, RN06 - a consulta é aberta pelo botão da tela Início ou por "Voltar"
    if context.page.url.rstrip("/").startswith(f"{context.base_url}/consulta"):
        return
    if context.page.url.rstrip("/").startswith(f"{context.base_url}/itens/"):
        if context.page.locator(".sap-crumbs", has_text="Registros pendentes").count():
            ir_para_inicio(context)
        else:
            context.page.get_by_role("link", name="Voltar").click()
            return
    ir_para_inicio(context)
    context.page.get_by_role("link", name="Consultar itens").click()


def abrir_detalhe_pela_lista(context, descricao):
    # RN08 - o detalhe é aberto clicando no item da lista
    abrir_consulta(context)
    context.page.locator("a.list-group-item", has_text=descricao).first.click()


def abrir_pendentes(context):
    # RN03, RN05 - "Registros pendentes" fica na tela Início para o ADMIN_SADI
    ir_para_inicio(context)
    context.page.get_by_role("button", name="Registros pendentes").click()


def abrir_detalhe_pendente(context, objeto):
    # RN05, RN09 - o detalhe do item pendente é aberto pelo link da lista
    abrir_pendentes(context)
    context.page.locator("article.card", has_text=objeto.descricao).get_by_role(
        "link", name="Ver detalhe"
    ).click()


def abrir_registro_objeto(context):
    # RN04 - o formulário de registro fica na tela Início
    ir_para_inicio(context)
    context.page.get_by_role("button", name="Registrar objeto").click()
