from pathlib import Path
from tempfile import mkdtemp
from uuid import uuid4

from behave import then, when
from django.conf import settings
from django.contrib.auth import get_user_model
from PIL import Image

from src.infrastructure.models import HistoricoAlteracao, Local, Midia, Objeto, Perfil

from auxiliares import abrir_pendentes, abrir_registro_objeto

Usuario = get_user_model()


def criar_foto(context, nome):
    # RN04 - ver docs/01-escopo-e-regras.md
    if not hasattr(context, "diretorio_fotos"):
        context.diretorio_fotos = mkdtemp(prefix="sap-f03-")
    caminho = Path(context.diretorio_fotos) / nome
    Image.new("RGB", (12, 12), "blue").save(caminho, format="JPEG")
    return caminho


def criar_foto_no_media(context, nome):
    diretorio = Path(settings.MEDIA_ROOT) / "objetos"
    diretorio.mkdir(parents=True, exist_ok=True)
    arquivo = diretorio / f"{uuid4().hex}-{nome}"
    Image.new("RGB", (12, 12), "green").save(arquivo, format="JPEG")
    if not hasattr(context, "arquivos_media"):
        context.arquivos_media = []
    context.arquivos_media.append(arquivo)
    return f"/media/objetos/{arquivo.name}"


def converter_data(data):
    dia, mes, ano = data.split("/")
    return f"{ano}-{mes}-{dia}"


def abrir_formulario(context):
    # RN04 - navegação normal a partir da tela Início
    abrir_registro_objeto(context)


@when('ele registra um objeto encontrado com descrição "{descricao}", local cadastrado "{local}", data "{data}" e foto "{nome_foto}"')
def step_registra_objeto_com_foto(context, descricao, local, data, nome_foto):
    # RN04, RN05, RN10 - ver docs/01-escopo-e-regras.md
    Local.objects.get_or_create(nome=local)
    context.descricao_registro = descricao
    abrir_formulario(context)
    context.page.fill("#descricao", descricao)
    context.page.select_option("#id_local", label=local)
    context.page.fill("#data_encontrado", converter_data(data))
    context.page.set_input_files("#foto", str(criar_foto(context, nome_foto)))
    context.page.click("button[type='submit']")
    context.page.wait_for_url(f"{context.base_url}/inicio/")


@when("ele abre o formulário de registro de objeto")
def step_abre_formulario_registro(context):
    # RN04 - ver docs/01-escopo-e-regras.md
    abrir_formulario(context)


@then('o campo "Nome do Objeto" permite no máximo 150 caracteres')
def step_campo_nome_objeto_limite(context):
    # RN04 - ver docs/01-escopo-e-regras.md
    campo = context.page.get_by_label("Nome do Objeto", exact=True)
    assert campo.is_visible()
    assert campo.get_attribute("maxlength") == "150"


@then('a ajuda "Até 150 caracteres." fica visível')
def step_ajuda_nome_objeto_visivel(context):
    # RN04, RN18 - ver docs/01-escopo-e-regras.md
    assert context.page.get_by_text("Até 150 caracteres.", exact=True).is_visible()


@then('o campo "Descrição" fica visível no formulário de registro')
def step_campo_descricao_visivel_no_registro(context):
    # RN04, RN17 - ambos os perfis preenchem; a leitura posterior é restrita ao SADI
    campo = context.page.get_by_label("Descrição", exact=True)
    assert campo.is_visible()
    assert context.page.get_by_text(
        "Detalhes opcionais visíveis apenas para o SADI.", exact=True
    ).is_visible()


@when("ele tenta registrar um objeto com nome de 151 caracteres")
def step_registra_nome_objeto_longo(context):
    # RN04 - ver docs/01-escopo-e-regras.md
    Local.objects.get_or_create(nome="Sala 12")
    abrir_formulario(context)
    context.page.eval_on_selector(
        "#descricao", "(element) => { element.value = 'N'.repeat(151); }"
    )
    context.page.select_option("#id_local", label="Sala 12")
    context.page.fill("#data_encontrado", "2026-10-08")
    context.page.set_input_files("#foto", str(criar_foto(context, "nome-longo.jpg")))
    context.page.click("button[type='submit']")


@when("ele tenta registrar um objeto encontrado sem informar a descrição ou o local")
def step_registra_sem_campos_obrigatorios(context):
    # RN04 - ver docs/01-escopo-e-regras.md
    abrir_formulario(context)
    context.page.fill("#data_encontrado", "2026-10-08")
    context.page.set_input_files("#foto", str(criar_foto(context, "sem-campos.jpg")))
    context.page.click("button[type='submit']")


@when("ele tenta registrar um objeto encontrado sem foto")
def step_registra_sem_foto(context):
    # RN04 - ver docs/01-escopo-e-regras.md
    Local.objects.get_or_create(nome="Sala 12")
    abrir_formulario(context)
    context.page.fill("#descricao", "Objeto sem foto")
    context.page.select_option("#id_local", label="Sala 12")
    context.page.fill("#data_encontrado", "2026-10-08")
    context.page.click("button[type='submit']")


@then("o objeto fica salvo no sistema")
def step_objeto_salvo(context):
    # RN04 - ver docs/01-escopo-e-regras.md
    context.objeto_registro = Objeto.objects.get(descricao=context.descricao_registro)
    assert Midia.objects.filter(objeto=context.objeto_registro, tipo_midia="FOTO").exists()


@then('sua situação inicial fica marcada como "{situacao}" para validação do SADI')
def step_situacao_pendente(context, situacao):
    # RN05, RN10 - ver docs/01-escopo-e-regras.md
    assert context.objeto_registro.status_atual == situacao
    assert context.objeto_registro.usuario_validador_id is None


@then('sua situação inicial fica marcada como "{situacao}"')
def step_situacao_inicial(context, situacao):
    # RN05, RN10 - ver docs/01-escopo-e-regras.md
    assert context.objeto_registro.status_atual == situacao


@then("o id_usuario_validador fica preenchido com o servidor do SADI")
def step_validador_preenchido(context):
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    objeto = getattr(context, "objeto_registro", None) or context.objeto_pendente
    objeto.refresh_from_db()
    assert objeto.usuario_validador is not None
    assert objeto.usuario_validador.perfil.nome == "ADMIN_SADI"


@then("o sistema não permite salvar o registro")
def step_nao_salva(context):
    # RN04 - ver docs/01-escopo-e-regras.md
    assert not Objeto.objects.exists()
    assert not Midia.objects.exists()


def criar_registro_pendente(context):
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    perfil, _ = Perfil.objects.get_or_create(nome="COMUNIDADE")
    cadastrante, _ = Usuario.objects.get_or_create(
        matricula="2025101098",
        defaults={
            "email": "cadastrante@ifma.edu.br",
            "nome": "Usuário Comunidade",
            "ativo": True,
            "perfil": perfil,
        },
    )
    local, _ = Local.objects.get_or_create(nome="Biblioteca")
    context.objeto_pendente = Objeto.objects.create(
        descricao="Mochila aguardando confirmação",
        data_encontrado="2026-10-08",
        status_atual="PENDENTE_CONFIRMACAO",
        local=local,
        usuario_cadastro=cadastrante,
        criado_em="2026-10-08T00:00:00Z",
    )
    Midia.objects.create(
        objeto=context.objeto_pendente,
        tipo_midia="FOTO",
        caminho_arquivo=criar_foto_no_media(context, "pendente.jpg"),
        data_envio="2026-10-08T00:00:00Z",
    )


@when('ele abre a tela "Registros pendentes"')
def step_abre_pendentes(context):
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    criar_registro_pendente(context)
    # RN03, RN05 - uso normal: abrir a tela pelo botão da tela Início
    abrir_pendentes(context)
    assert "Registros pendentes" in context.page.content()
    assert "Mochila aguardando confirmação" in context.page.content()


@when('ele confirma o registro pendente com o botão "Confirmar registro"')
def step_confirma_registro(context):
    # RN03, RN05, RN16 - ver docs/01-escopo-e-regras.md
    context.page.get_by_role("button", name="Confirmar registro").click()
    context.page.wait_for_load_state("networkidle")


@then('o objeto passa a ficar marcado como "{situacao}"')
def step_objeto_disponivel(context, situacao):
    # RN05, RN10 - ver docs/01-escopo-e-regras.md
    context.objeto_pendente.refresh_from_db()
    assert context.objeto_pendente.status_atual == situacao


@then("a mudança fica registrada em historico_alteracao")
def step_historico_registrado(context):
    # RN16 - ver docs/01-escopo-e-regras.md
    context.objeto_pendente.refresh_from_db()
    alteracoes = HistoricoAlteracao.objects.filter(objeto=context.objeto_pendente)
    if context.objeto_pendente.status_atual == "RECUSADO":
        assert alteracoes.filter(
            campo_alterado="status_atual",
            valor_anterior="PENDENTE_CONFIRMACAO",
            valor_novo="RECUSADO",
        ).exists()
    else:
        assert alteracoes.filter(campo_alterado="status_atual", valor_novo="DISPONIVEL").exists()
        assert alteracoes.filter(campo_alterado="id_usuario_validador").exists()


@when('ele tenta abrir a tela "Registros pendentes"')
def step_tenta_abrir_pendentes(context):
    # RN03 - ver docs/01-escopo-e-regras.md
    context.page.goto(f"{context.base_url}/registros-pendentes/")


@then("nenhum registro é confirmado")
def step_nenhum_confirmado(context):
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    assert not Objeto.objects.filter(status_atual="DISPONIVEL").exists()
    assert not HistoricoAlteracao.objects.exists()
