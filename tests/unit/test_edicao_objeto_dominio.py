from contextlib import nullcontext
from datetime import datetime, timezone as datetime_timezone
from types import SimpleNamespace

import pytest

from src.application import editar_objeto as servico
from src.domain.autenticacao import PermissaoNegada
from src.domain.edicao_objeto import (
    CAMPOS_EDITAVEIS,
    CAMPOS_PRESERVADOS,
    MENSAGEM_CAMPOS_OBRIGATORIOS,
    MENSAGEM_SUCESSO,
    DadosEdicaoInvalidos,
    comparar_campos,
    formatar_data,
    pode_editar_objeto,
    validar_dados_edicao,
)
from src.domain.registro_objeto import (
    LIMITE_NOME_OBJETO,
    MENSAGEM_NOME_OBJETO_LIMITE,
    NomeObjetoMuitoLongo,
)

DATA_FIXA = datetime(2026, 11, 25, 10, 30, tzinfo=datetime_timezone.utc)
CAMINHO_ANTERIOR = "/media/objetos/antigo.jpg"
CAMINHO_NOVO = "/media/objetos/novo.jpg"


def objeto_falso(situacao="DISPONIVEL", observacoes=None):
    saves_objeto = []
    saves_midia = []
    midia = SimpleNamespace(
        caminho_arquivo=CAMINHO_ANTERIOR,
        data_envio="2026-10-05T00:00:00Z",
        save=lambda **kwargs: saves_midia.append(kwargs),
    )
    objeto = SimpleNamespace(
        id_objeto=7,
        descricao="Garrafa azul",
        local_id=1,
        data_encontrado="2026-10-05",
        observacoes=observacoes,
        status_atual=situacao,
        usuario_validador_id=42,
        usuario_cadastro_id=11,
        criado_em="2026-10-05T00:00:00Z",
        midias=SimpleNamespace(
            filter=lambda **kwargs: SimpleNamespace(
                order_by=lambda *args: SimpleNamespace(first=lambda: midia)
            )
        ),
        save=lambda **kwargs: saves_objeto.append(kwargs),
    )
    return objeto, midia, saves_objeto, saves_midia


def preparar_servico(monkeypatch, objeto, historicos):
    monkeypatch.setattr(servico.transaction, "atomic", nullcontext)
    monkeypatch.setattr(
        servico.Objeto.objects,
        "select_for_update",
        lambda: SimpleNamespace(
            select_related=lambda *args: SimpleNamespace(get=lambda **kwargs: objeto)
        ),
    )
    monkeypatch.setattr(servico.timezone, "now", lambda: DATA_FIXA)
    monkeypatch.setattr(servico.HistoricoAlteracao.objects, "create", lambda **kwargs: historicos.append(kwargs))


def dados_edicao(**alteracoes):
    dados = {
        "descricao": "Garrafa azul",
        "data_encontrado": "2026-10-05",
        "observacoes": "",
        "arquivo_foto": None,
    }
    dados.update(alteracoes)
    return dados


@pytest.mark.parametrize("perfil, esperado", [("ADMIN_SADI", True), ("COMUNIDADE", False)])
def test_perfil_pode_editar_objeto(perfil, esperado):
    # RN03, RN15 - a edição é exclusiva do ADMIN_SADI
    assert pode_editar_objeto(perfil) is esperado


def test_comunidade_e_bloqueada_antes_de_ler_ou_gravar(monkeypatch):
    # RN03, RN17 - bloqueio no caso de uso, não apenas no botão da tela
    def nao_deve_consultar(*args, **kwargs):
        raise AssertionError("a comunidade não pode consultar nem alterar o objeto")

    monkeypatch.setattr(servico.Objeto.objects, "select_for_update", nao_deve_consultar)
    with pytest.raises(PermissaoNegada) as erro:
        servico.editar_objeto(
            id_objeto=7, perfil="COMUNIDADE", id_usuario=1, **dados_edicao()
        )
    assert erro.value.mensagem == "Você não tem permissão para acessar esta tela."


@pytest.mark.parametrize(
    "descricao, data_encontrado",
    [("", "2026-10-05"), ("Garrafa", ""), ("  ", "2026-10-05")],
)
def test_campos_obrigatorios_da_edicao(descricao, data_encontrado):
    # RN04, RN15, RN18 - nome do objeto e data são obrigatórios; o local é preservado
    with pytest.raises(DadosEdicaoInvalidos) as erro:
        validar_dados_edicao(descricao, data_encontrado)
    assert erro.value.mensagem == MENSAGEM_CAMPOS_OBRIGATORIOS
    assert erro.value.mensagem == "Preencha o nome do objeto e a data."


def test_nome_objeto_acima_do_limite_e_bloqueado_na_edicao():
    # RN04 - o limite do cadastro também vale para a edição
    with pytest.raises(NomeObjetoMuitoLongo) as erro:
        validar_dados_edicao("N" * (LIMITE_NOME_OBJETO + 1), "2026-10-05")
    assert erro.value.mensagem == MENSAGEM_NOME_OBJETO_LIMITE


def test_comparacao_campo_a_campo_com_todos_os_campos_do_contrato():
    # RN04, RN15, RN16 - apenas descricao, data_encontrado, observacoes e caminho_arquivo
    anterior = {
        "descricao": "Garrafa azul",
        "id_local": 1,
        "data_encontrado": "2026-10-05",
        "observacoes": None,
        "caminho_arquivo": CAMINHO_ANTERIOR,
    }
    novo = {
        "descricao": "Garrafa térmica",
        "id_local": 2,
        "data_encontrado": "2026-10-06",
        "observacoes": "Ao lado da biblioteca",
        "caminho_arquivo": CAMINHO_NOVO,
    }
    alteracoes = comparar_campos(
        desatualizado=anterior,
        novo=novo,
        id_usuario=42,
        id_objeto=7,
        data_hora=DATA_FIXA.isoformat(),
    )

    assert [alteracao.campo_alterado for alteracao in alteracoes] == list(CAMPOS_EDITAVEIS)
    assert "id_local" not in CAMPOS_EDITAVEIS
    assert alteracoes[0].valor_anterior == "Garrafa azul"
    assert alteracoes[1].valor_anterior == "2026-10-05"
    assert alteracoes[2].valor_anterior == ""
    assert alteracoes[3].valor_novo == CAMINHO_NOVO
    assert all(alteracao.id_usuario == 42 for alteracao in alteracoes)
    assert all(alteracao.id_objeto == 7 for alteracao in alteracoes)
    assert all(alteracao.data_hora == DATA_FIXA.isoformat() for alteracao in alteracoes)
    assert not any(
        alteracao.campo_alterado in CAMPOS_PRESERVADOS for alteracao in alteracoes
    )


def test_comparacao_igual_ou_observacao_vazia_nao_gera_auditoria():
    # RN16 - salvar sem mudanças não cria linha nova de histórico
    atual = {
        "descricao": "Garrafa azul",
        "id_local": 1,
        "data_encontrado": "2026-10-05",
        "observacoes": None,
        "caminho_arquivo": CAMINHO_ANTERIOR,
    }
    assert not comparar_campos(
        desatualizado=atual,
        novo={**atual, "observacoes": ""},
        id_usuario=42,
        id_objeto=7,
        data_hora=DATA_FIXA.isoformat(),
    )


@pytest.mark.parametrize(
    "valor, esperado",
    [("2026-10-05", "05/10/2026"), ("", ""), ("05/10/2026", "05/10/2026")],
)
def test_data_aparece_em_formato_legivel(valor, esperado):
    # RN18 - informações claras no formulário
    assert formatar_data(valor) == esperado


def test_edicao_grava_apenas_campos_modificados_e_sua_auditoria(monkeypatch):
    # RN15, RN16 - objeto e histórico alterados somente nos campos enviados
    objeto, midia, saves_objeto, saves_midia = objeto_falso()
    historicos = []
    monkeypatch.setattr(servico, "salvar_foto", lambda arquivo: pytest.fail("sem nova foto"))
    preparar_servico(monkeypatch, objeto, historicos)
    servico.editar_objeto(
        id_objeto=7,
        perfil="ADMIN_SADI",
        id_usuario=42,
        **dados_edicao(descricao="Garrafa com tampa", observacoes="Com tampa"),
    )

    assert objeto.descricao == "Garrafa com tampa"
    assert objeto.local_id == 1
    assert objeto.observacoes == "Com tampa"
    assert saves_objeto == [{"update_fields": ["descricao", "observacoes"]}]
    assert not saves_midia
    assert [(h["campo_alterado"], h["valor_anterior"], h["valor_novo"]) for h in historicos] == [
        ("descricao", "Garrafa azul", "Garrafa com tampa"),
        ("observacoes", "", "Com tampa"),
    ]
    assert all(
        h["usuario_id"] == 42
        and h["objeto_id"] == 7
        and h["data_hora"] == DATA_FIXA.isoformat()
        for h in historicos
    )
    assert objeto.status_atual == "DISPONIVEL"
    assert objeto.usuario_validador_id == 42
    assert objeto.criado_em == "2026-10-05T00:00:00Z"


def test_edicao_sem_alteracao_nao_grava_objeto_nem_historico(monkeypatch):
    # RN16 - nenhuma linha nova quando o servidor salva os valores atuais
    objeto, _, saves_objeto, saves_midia = objeto_falso()
    historicos = []
    monkeypatch.setattr(servico, "salvar_foto", lambda arquivo: pytest.fail("sem nova foto"))
    preparar_servico(monkeypatch, objeto, historicos)

    servico.editar_objeto(
        id_objeto=7, perfil="ADMIN_SADI", id_usuario=42, **dados_edicao()
    )

    assert not saves_objeto
    assert not saves_midia
    assert not historicos
    assert MENSAGEM_SUCESSO == "Objeto atualizado com sucesso."


def test_nova_foto_atualiza_midia_e_audita_caminho(monkeypatch):
    # RN04, RN15, RN16 - nova imagem válida substitui a atual e fica registrada
    objeto, midia, saves_objeto, saves_midia = objeto_falso()
    historicos = []
    arquivo = SimpleNamespace(name="garrafa-nova.jpg")
    monkeypatch.setattr(servico, "salvar_foto", lambda recebido: CAMINHO_NOVO if recebido is arquivo else pytest.fail("arquivo errado"))
    preparar_servico(monkeypatch, objeto, historicos)

    servico.editar_objeto(
        id_objeto=7,
        perfil="ADMIN_SADI",
        id_usuario=42,
        **dados_edicao(arquivo_foto=arquivo),
    )

    assert midia.caminho_arquivo == CAMINHO_NOVO
    assert saves_midia == [{"update_fields": ["caminho_arquivo", "data_envio"]}]
    assert not saves_objeto
    assert [(h["campo_alterado"], h["valor_anterior"], h["valor_novo"]) for h in historicos] == [
        ("caminho_arquivo", CAMINHO_ANTERIOR, CAMINHO_NOVO)
    ]


def test_edicao_de_item_retirado_preserva_situacao_validador_e_retirada(monkeypatch):
    # RN09, RN11, RN15 - corrigir dados não apaga a retirada nem muda a situação
    objeto, _, saves_objeto, _ = objeto_falso(situacao="RETIRADO")
    retiradas = SimpleNamespace(count=lambda: 1)
    objeto.retiradas = retiradas
    historicos = []
    monkeypatch.setattr(servico, "salvar_foto", lambda arquivo: pytest.fail("sem nova foto"))
    preparar_servico(monkeypatch, objeto, historicos)

    servico.editar_objeto(
        id_objeto=7,
        perfil="ADMIN_SADI",
        id_usuario=42,
        **dados_edicao(descricao="Carregador USB-C com cabo"),
    )

    assert objeto.status_atual == "RETIRADO"
    assert objeto.usuario_validador_id == 42
    assert objeto.retiradas is retiradas
    assert retiradas.count() == 1
    assert saves_objeto == [{"update_fields": ["descricao"]}]
    assert [h["campo_alterado"] for h in historicos] == ["descricao"]


def test_obter_formulario_bloqueia_comunidade_antes_da_leitura(monkeypatch):
    # RN03, RN17 - o endereço forçado não abre o formulário para a comunidade
    def nao_deve_ler(*args, **kwargs):
        raise AssertionError("a comunidade não pode ler os dados para edição")

    monkeypatch.setattr(servico.Objeto.objects, "select_related", nao_deve_ler)
    with pytest.raises(PermissaoNegada):
        servico.obter_objeto_para_edicao(7, "COMUNIDADE")
