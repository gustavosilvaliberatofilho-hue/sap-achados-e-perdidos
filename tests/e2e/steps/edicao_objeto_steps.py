from datetime import datetime
from pathlib import Path

from behave import given, then, when
from django.conf import settings
from django.contrib.auth import get_user_model
from django.urls import reverse

from src.infrastructure.models import HistoricoAlteracao, Midia, Objeto

from registrar_objeto_steps import criar_foto
from registrar_objeto_steps import converter_data

Usuario = get_user_model()


def _foto_atual(objeto):
    midia = objeto.midias.filter(tipo_midia="FOTO").order_by("id_midia").first()
    return midia.caminho_arquivo if midia else ""


def _lembrar_objeto(context, objeto):
    context.objeto_edicao_id = objeto.id_objeto
    context.descricao_anterior = objeto.descricao
    context.local_anterior_id = objeto.local_id
    context.data_anterior = objeto.data_encontrado
    context.observacoes_anterior = objeto.observacoes or ""
    context.situacao_anterior_edicao = objeto.status_atual
    context.caminho_anterior = _foto_atual(objeto)
    context.historico_anterior = set(
        HistoricoAlteracao.objects.filter(objeto=objeto).values_list("id_historico", flat=True)
    )


def _objeto_atual(context):
    objeto = getattr(context, "objeto_atual", None)
    if objeto is None:
        objeto = Objeto.objects.get(descricao=context.item_atual)
    if not hasattr(context, "objeto_edicao_id"):
        _lembrar_objeto(context, objeto)
    return objeto


def _objeto_em_edicao(context):
    return Objeto.objects.get(id_objeto=context.objeto_edicao_id)


def _registro_de(context, campo, anterior=None, novo=None):
    objeto = _objeto_em_edicao(context)
    servidor = Usuario.objects.get(matricula="1987654")
    candidatos = HistoricoAlteracao.objects.filter(objeto=objeto, campo_alterado=campo)
    for registro in candidatos:
        if anterior is not None and registro.valor_anterior != anterior:
            continue
        if novo is not None and registro.valor_novo != novo:
            continue
        assert registro.usuario_id == servidor.id_usuario
        assert registro.usuario.perfil.nome == "ADMIN_SADI"
        assert registro.objeto_id == objeto.id_objeto
        assert datetime.fromisoformat(registro.data_hora)
        return registro
    raise AssertionError(
        f"historico_alteracao não registrou {campo}: anterior={anterior!r}, novo={novo!r}"
    )


@when('ele usa o botão "Editar objeto" no detalhe')
def step_usa_botao_editar(context):
    # RN03, RN15 - o caminho normal parte do detalhe do item
    objeto = _objeto_atual(context)
    _lembrar_objeto(context, objeto)
    context.page.locator("#botao-editar-objeto").click()
    context.page.wait_for_load_state("networkidle")
    assert "Editar objeto" in context.page.content()


@then(
    'o formulário mostra o nome do objeto "{descricao}", o local "{local}", a data "{data}" e a foto atual'
)
def step_formulario_mostra_dados(context, descricao, local, data):
    # RN04, RN15, RN18 - os dados atuais aparecem preenchidos; o local é somente leitura
    assert "Nome do Objeto" in context.page.content()
    assert "Descrição" in context.page.content()
    assert context.page.locator("#descricao").input_value() == descricao
    assert local in context.page.locator("#local-atual").inner_text()
    assert context.page.locator("#id_local").count() == 0
    assert context.page.locator('[name="id_local"]').count() == 0
    assert context.page.locator("#data_encontrado").input_value() == converter_data(data)
    assert f"Data encontrada: {data}" in context.page.locator("#data-formatada").inner_text()
    foto = context.page.locator("#foto-atual")
    assert foto.count() == 1
    assert context.caminho_anterior in (foto.get_attribute("src") or "")


@given('que o item "{descricao}" tem observações "{observacoes}"')
def step_item_tem_observacoes(context, descricao, observacoes):
    # RN08, RN17 - prepara o detalhe para verificar a visibilidade das observações
    objeto = Objeto.objects.get(descricao=descricao)
    objeto.observacoes = observacoes
    objeto.save(update_fields=["observacoes"])


@then('o detalhe mostra "Nome do Objeto" com "{descricao}"')
def step_detalhe_mostra_nome_objeto(context, descricao):
    # RN08, RN18 - descrição curta é rotulada como nome do objeto
    conteudo = context.page.content()
    assert "Nome do Objeto" in conteudo
    assert descricao in conteudo


@then('o detalhe mostra "Descrição" com "{observacoes}"')
def step_detalhe_mostra_descricao(context, observacoes):
    # RN08, RN17 - o ADMIN_SADI vê as observações detalhadas
    conteudo = context.page.content()
    assert "Descrição" in conteudo
    assert observacoes in conteudo


@then('o detalhe não mostra a descrição detalhada "{observacoes}"')
def step_detalhe_oculta_descricao(context, observacoes):
    # RN17, RN18 - a comunidade não recebe as observações detalhadas
    conteudo = context.page.content()
    assert observacoes not in conteudo
    assert "Descrição" not in conteudo


@when('ele altera o nome do objeto para "{descricao}"')
def step_altera_descricao(context, descricao):
    # RN15 - o nome do objeto é um dos campos que o servidor pode corrigir
    context.page.fill("#descricao", descricao)


@when("ele salva as alterações")
def step_salva_alteracoes(context):
    # RN15, RN16 - o envio passa pela rota protegida da edição
    context.page.locator("#botao-salvar-alteracoes").click()
    context.page.wait_for_load_state("networkidle")


@then('os dados do objeto "{descricao}" mostram local "{local}"')
def step_objeto_mostra_local(context, descricao, local):
    # RN15 - os novos dados passam a aparecer no detalhe do item
    objeto = Objeto.objects.get(descricao=descricao)
    assert objeto.local.nome == local
    assert descricao in context.page.content()
    assert local in context.page.content()


@then(
    'historico_alteracao registra "descricao" com valor anterior "{anterior}" e valor novo '
    '"{novo}", o servidor, a data, a hora e o id do objeto'
)
def step_historico_descricao(context, anterior, novo):
    # RN16 - quem mudou, quando, o que mudou e em qual objeto
    assert _registro_de(context, "descricao", anterior, novo) is not None


@then('historico_alteracao registra apenas o campo "descricao" para o item "{descricao}"')
def step_apenas_descricao_alterada(context, descricao):
    # RN16 - nenhuma linha para campos que não mudaram
    objeto = Objeto.objects.get(descricao=descricao)
    campos = list(
        HistoricoAlteracao.objects.filter(objeto=objeto).values_list("campo_alterado", flat=True)
    )
    assert campos == ["descricao"], campos


@then("o local, a data e as observações do objeto continuam com os valores anteriores")
def step_outros_campos_preservados(context):
    # RN15, RN16 - somente a descrição foi alterada neste cenário
    objeto = _objeto_em_edicao(context)
    objeto.refresh_from_db()
    assert objeto.local_id == context.local_anterior_id
    assert objeto.data_encontrado == context.data_anterior
    assert (objeto.observacoes or "") == context.observacoes_anterior


@then('nenhuma linha nova aparece em historico_alteracao para o item "{descricao}"')
def step_sem_historico_novo(context, descricao):
    # RN16 - salvar sem mudanças ou sofrer bloqueio não cria histórico
    objeto = Objeto.objects.get(descricao=descricao)
    atuais = set(
        HistoricoAlteracao.objects.filter(objeto=objeto).values_list("id_historico", flat=True)
    )
    assert atuais == context.historico_anterior


@when("ele apaga o nome do objeto e a data")
def step_apaga_obrigatorios(context):
    # RN04, RN15, RN18 - tentativa de envio sem nome do objeto e sem data
    context.page.fill("#descricao", "")
    context.page.fill("#data_encontrado", "")


@then('o nome do objeto e a data do item "{descricao}" continuam com os valores anteriores')
def step_descricao_e_data_preservadas(context, descricao):
    # RN04, RN15 - a validação impede qualquer alteração
    objeto = Objeto.objects.get(descricao=descricao)
    assert objeto.descricao == context.descricao_anterior
    assert objeto.data_encontrado == context.data_anterior


@when('ele preenche a descrição com "{observacoes}"')
def step_preenche_observacoes(context, observacoes):
    # RN15 - as observações aparecem como "Descrição" e são opcionais
    context.page.fill("#observacoes", observacoes)


@then(
    'historico_alteracao registra "observacoes" com valor anterior vazio e valor novo '
    '"{novo}", o servidor, a data, a hora e o id do objeto'
)
def step_historico_observacoes(context, novo):
    # RN16 - valores anteriores vazios também aparecem na auditoria
    assert _registro_de(context, "observacoes", "", novo) is not None


@then('a foto do item "{descricao}" continua sendo a mesma')
def step_foto_mantida(context, descricao):
    # RN04, RN16 - sem nova imagem, o caminho atual permanece no objeto
    objeto = Objeto.objects.get(descricao=descricao)
    caminho = _foto_atual(objeto)
    assert caminho == context.caminho_anterior
    assert caminho in context.page.content()


@then('nenhuma linha de "{campo}" aparece em historico_alteracao para o item "{descricao}"')
def step_sem_historico_do_campo(context, campo, descricao):
    # RN16 - campos mantidos não geram linha de auditoria
    objeto = Objeto.objects.get(descricao=descricao)
    assert not HistoricoAlteracao.objects.filter(objeto=objeto, campo_alterado=campo).exists()


@when('ele envia a nova foto "{nome_foto}"')
def step_envia_nova_foto(context, nome_foto):
    # RN04, RN15 - a nova imagem passa pelo mesmo tratamento da F03
    context.page.set_input_files("#foto", str(criar_foto(context, nome_foto)))


@then('a foto do item "{descricao}" passa a ser a nova imagem')
def step_foto_substituida(context, descricao):
    # RN04, RN15 - a mídia do objeto passa a exibir a nova imagem
    objeto = Objeto.objects.get(descricao=descricao)
    caminho = _foto_atual(objeto)
    assert caminho != context.caminho_anterior
    assert caminho.startswith("/media/objetos/")
    assert (Path(settings.MEDIA_ROOT) / caminho.removeprefix("/media/")).is_file()
    assert context.page.locator(f'img[src="{caminho}"]').count() >= 1


@then(
    'historico_alteracao registra "caminho_arquivo" com o caminho anterior e o novo, '
    "o servidor, a data, a hora e o id do objeto"
)
def step_historico_foto(context):
    # RN16 - a substituição da foto fica registrada com o caminho antigo e o novo
    objeto = _objeto_em_edicao(context)
    assert _registro_de(
        context, "caminho_arquivo", context.caminho_anterior, _foto_atual(objeto)
    ) is not None


@then("o formulário não oferece campo para alterar a situação do item")
def step_sem_campo_situacao(context):
    # RN09, RN15 - transições continuam apenas na F05
    assert context.page.locator('select[name="situacao"]').count() == 0
    assert context.page.locator("#situacao-nova").count() == 0
    assert context.page.locator('[name="status_atual"]').count() == 0
    assert "Situação" not in context.page.content()


@then('a retirada registrada continua ligada ao item "{descricao}"')
def step_retirada_preservada(context, descricao):
    # RN11, RN15 - corrigir a descrição não apaga a retirada
    objeto = Objeto.objects.get(descricao=descricao)
    retirada = context.retirada_item
    retirada.refresh_from_db()
    assert retirada.objeto_id == objeto.id_objeto
    assert retirada.matricula_retirante == "2025101001"
    assert retirada.solicitacao.status_solicitacao == "CONCLUIDA"


@then('historico_alteracao mantém o valor anterior "{anterior}" para o campo "{campo}"')
def step_historico_mantem_valor(context, anterior, campo):
    # RN16 - o valor original continua registrado após a correção
    objeto = _objeto_em_edicao(context)
    assert HistoricoAlteracao.objects.filter(
        objeto=objeto, campo_alterado=campo, valor_anterior=anterior
    ).exists()


@then('o botão "Editar objeto" não aparece no detalhe')
def step_botao_editar_ausente(context):
    # RN03, RN15 - a comunidade não vê ação de edição
    assert context.page.locator("#botao-editar-objeto").count() == 0
    assert "Editar objeto" not in context.page.content()


@when('ele força o endereço da tela "Editar objeto" para o item "{descricao}"')
def step_forca_endereco_edicao(context, descricao):
    # RN03, RN17 - acesso direto ao endereço, sem passar pelo botão
    objeto = Objeto.objects.get(descricao=descricao)
    _lembrar_objeto(context, objeto)
    url = reverse("editar_objeto", args=[objeto.id_objeto])
    context.page.goto(f"{context.base_url}{url}")


@when(
    'alguém tenta abrir a tela "Editar objeto" do item "{descricao}" sem ter entrado no sistema'
)
def step_sem_login_abre_edicao(context, descricao):
    # RN01 - tela protegida exige autenticação válida
    objeto = Objeto.objects.get(descricao=descricao)
    url = reverse("editar_objeto", args=[objeto.id_objeto])
    context.page.goto(f"{context.base_url}{url}")


@then('o nome do objeto do item continua "{descricao}"')
def step_descricao_continua(context, descricao):
    # RN03, RN17 - a tentativa da comunidade não altera o objeto
    objeto = Objeto.objects.get(descricao=descricao)
    assert objeto.descricao == context.descricao_anterior


@then("o registro original permanece com os valores anteriores")
def step_registro_original_valores(context):
    # RN16 - UPDATE e DELETE foram rejeitados; o registro segue intacto
    registro = context.registro_historico
    registro.refresh_from_db()
    assert registro.campo_alterado == "descricao"
    assert registro.valor_anterior == "Garrafa"
    assert registro.valor_novo == "Garrafa azul"
    assert HistoricoAlteracao.objects.filter(id_historico=registro.id_historico).exists()
