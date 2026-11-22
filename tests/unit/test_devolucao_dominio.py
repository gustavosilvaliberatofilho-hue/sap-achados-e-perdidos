import pytest

from src.domain.autenticacao import PermissaoNegada, exigir_perfil_admin
from src.domain.devolucao import (
    MENSAGEM_AVISO_CONFERENCIA,
    MENSAGEM_ITEM_JA_RETIRADO,
    MENSAGEM_ITEM_PENDENTE,
    MENSAGEM_MATRICULA_NAO_ENCONTRADA,
    MENSAGEM_MATRICULA_OBRIGATORIA,
    MENSAGEM_SUCESSO,
    SITUACAO_DISPONIVEL,
    SITUACAO_PENDENTE_CONFIRMACAO,
    SITUACAO_RETIRADO,
    SITUACAO_SOLICITADO,
    ItemJaRetirado,
    ItemPendenteConfirmacao,
    MatriculaNaoEncontrada,
    MatriculaObrigatoria,
    alteracoes_da_devolucao,
    pode_registrar_devolucao,
    validar_matricula_cadastrada,
    validar_matricula_obrigatoria,
    validar_situacao_para_devolucao,
)


@pytest.mark.parametrize("matricula", ["", "   ", None])
def test_matricula_e_obrigatoria(matricula):
    # RN11 - ver docs/01-escopo-e-regras.md
    with pytest.raises(MatriculaObrigatoria) as erro:
        validar_matricula_obrigatoria(matricula)
    assert erro.value.mensagem == MENSAGEM_MATRICULA_OBRIGATORIA


def test_matricula_deve_ser_de_usuario_cadastrado():
    # RN11 - ver docs/01-escopo-e-regras.md
    validar_matricula_cadastrada("2025101001", ["2025101001", "1987654"])
    with pytest.raises(MatriculaNaoEncontrada) as erro:
        validar_matricula_cadastrada("0000000", ["2025101001", "1987654"])
    assert erro.value.mensagem == MENSAGEM_MATRICULA_NAO_ENCONTRADA


@pytest.mark.parametrize(
    "situacao, erro_esperado, mensagem_esperada",
    [
        (SITUACAO_RETIRADO, ItemJaRetirado, MENSAGEM_ITEM_JA_RETIRADO),
        (
            SITUACAO_PENDENTE_CONFIRMACAO,
            ItemPendenteConfirmacao,
            MENSAGEM_ITEM_PENDENTE,
        ),
    ],
)
def test_situacoes_bloqueadas(objeto_devolucao, situacao, erro_esperado, mensagem_esperada):
    # RN05, RN09, RN11 - ver docs/01-escopo-e-regras.md
    with pytest.raises(erro_esperado) as erro:
        validar_situacao_para_devolucao(situacao)
    assert erro.value.mensagem == mensagem_esperada
    assert objeto_devolucao.descricao == "Garrafa térmica azul"


@pytest.mark.parametrize("situacao", [SITUACAO_DISPONIVEL, SITUACAO_SOLICITADO])
def test_situacoes_permitidas(objeto_devolucao, situacao):
    # RN09, RN11 - ver docs/01-escopo-e-regras.md
    validar_situacao_para_devolucao(situacao)
    assert objeto_devolucao.status_atual == SITUACAO_DISPONIVEL


def test_apenas_admin_pode_registrar_devolucao(objeto_devolucao, usuario_admin, usuario_comunidade):
    # RN03, RN11 - ver docs/01-escopo-e-regras.md
    assert (
        pode_registrar_devolucao(usuario_admin.perfil.nome, objeto_devolucao.status_atual) is True
    )
    assert (
        pode_registrar_devolucao(
            usuario_comunidade.perfil.nome, objeto_devolucao.status_atual
        )
        is False
    )
    assert pode_registrar_devolucao(usuario_admin.perfil.nome, SITUACAO_RETIRADO) is False
    assert (
        pode_registrar_devolucao(usuario_admin.perfil.nome, SITUACAO_PENDENTE_CONFIRMACAO)
        is False
    )


def test_comunidade_nao_registra_devolucao(usuario_comunidade):
    # RN03, RN12 - a decisão é exclusiva do servidor do SADI
    with pytest.raises(PermissaoNegada) as erro:
        exigir_perfil_admin(usuario_comunidade.perfil.nome)
    assert erro.value.mensagem == "Você não tem permissão para acessar esta tela."


def test_auditoria_registra_quem_quando_e_o_que_mudou(usuario_admin, objeto_devolucao):
    # RN16 - ver docs/01-escopo-e-regras.md
    alteracoes = alteracoes_da_devolucao(
        id_objeto=objeto_devolucao.id_objeto,
        id_retirada=42,
        matricula="2025101001",
        situacao_anterior=SITUACAO_DISPONIVEL,
        id_usuario=usuario_admin.id_usuario,
        data_hora="2026-10-11T12:30:00+00:00",
    )

    assert [alteracao.campo_alterado for alteracao in alteracoes] == [
        "status_atual",
        "matricula_retirante",
        "id_usuario_sadi",
    ]
    assert alteracoes[0].valor_anterior == SITUACAO_DISPONIVEL
    assert alteracoes[0].valor_novo == SITUACAO_RETIRADO
    assert alteracoes[1].valor_novo == "2025101001"
    assert all(alteracao.id_objeto == objeto_devolucao.id_objeto for alteracao in alteracoes)
    assert all(alteracao.id_retirada == 42 for alteracao in alteracoes)
    assert all(alteracao.id_usuario == usuario_admin.id_usuario for alteracao in alteracoes)
    assert all(alteracao.data_hora == "2026-10-11T12:30:00+00:00" for alteracao in alteracoes)


def test_mensagens_da_interface():
    # RN12 - aviso de conferência e confirmação conforme docs/03-interface.md
    assert MENSAGEM_AVISO_CONFERENCIA == (
        "A conferência do dono do objeto é feita por você. O sistema não confirma sozinho."
    )
    assert MENSAGEM_SUCESSO == "Devolução registrada com sucesso."
