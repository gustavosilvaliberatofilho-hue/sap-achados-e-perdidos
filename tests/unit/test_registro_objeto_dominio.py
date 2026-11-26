import pytest

from src.domain.registro_objeto import (
    LIMITE_NOME_OBJETO,
    MENSAGEM_CAMPOS_OBRIGATORIOS,
    MENSAGEM_FOTO_OBRIGATORIA,
    MENSAGEM_NOME_OBJETO_LIMITE,
    SITUACAO_DISPONIVEL,
    SITUACAO_PENDENTE,
    DadosRegistroInvalidos,
    FotoObrigatoria,
    NomeObjetoMuitoLongo,
    alteracoes_da_confirmacao,
    id_validador_inicial,
    pode_confirmar_registro,
    pode_preencher_observacoes,
    situacao_inicial,
    validar_campos_obrigatorios,
    validar_foto,
    validar_tamanho_nome_objeto,
)


LOCAIS_CADASTRADOS = [1, 2, 3]


@pytest.mark.parametrize(
    "descricao, data_encontrado, id_local",
    [
        ("", "2026-10-08", 1),
        ("Estojo preto", "", 1),
        ("Estojo preto", "2026-10-08", None),
    ],
)
def test_campos_obrigatorios(descricao, data_encontrado, id_local):
    # RN04 - ver docs/01-escopo-e-regras.md
    with pytest.raises(DadosRegistroInvalidos) as erro:
        validar_campos_obrigatorios(descricao, data_encontrado, id_local, LOCAIS_CADASTRADOS)
    assert erro.value.mensagem == MENSAGEM_CAMPOS_OBRIGATORIOS


def test_local_deve_ser_um_dos_locais_cadastrados():
    # RN04 - ver docs/01-escopo-e-regras.md
    with pytest.raises(DadosRegistroInvalidos):
        validar_campos_obrigatorios("Estojo preto", "2026-10-08", 99, LOCAIS_CADASTRADOS)


def test_campos_validos():
    # RN04, RN10 - ver docs/01-escopo-e-regras.md
    validar_campos_obrigatorios("Estojo preto", "2026-10-08", 2, LOCAIS_CADASTRADOS)


def test_nome_objeto_aceita_limite_de_caracteres():
    # RN04 - ver docs/01-escopo-e-regras.md
    validar_tamanho_nome_objeto("N" * LIMITE_NOME_OBJETO)


def test_nome_objeto_acima_do_limite_e_bloqueado():
    # RN04 - ver docs/01-escopo-e-regras.md
    with pytest.raises(NomeObjetoMuitoLongo) as erro:
        validar_tamanho_nome_objeto("N" * (LIMITE_NOME_OBJETO + 1))
    assert erro.value.mensagem == MENSAGEM_NOME_OBJETO_LIMITE


@pytest.mark.parametrize("caminho_foto", ["", None, "   "])
def test_foto_obrigatoria(caminho_foto):
    # RN04 - ver docs/01-escopo-e-regras.md
    with pytest.raises(FotoObrigatoria) as erro:
        validar_foto(caminho_foto)
    assert erro.value.mensagem == MENSAGEM_FOTO_OBRIGATORIA


def test_situacao_inicial_por_perfil():
    # RN03, RN05, RN10 - ver docs/01-escopo-e-regras.md
    assert situacao_inicial("COMUNIDADE") == SITUACAO_PENDENTE
    assert situacao_inicial("ADMIN_SADI") == SITUACAO_DISPONIVEL


def test_validador_inicial_por_perfil():
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    assert id_validador_inicial("COMUNIDADE", 7) is None
    assert id_validador_inicial("ADMIN_SADI", 7) == 7


def test_apenas_admin_confirma_registro_pendente():
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    assert pode_confirmar_registro("ADMIN_SADI", SITUACAO_PENDENTE) is True
    assert pode_confirmar_registro("COMUNIDADE", SITUACAO_PENDENTE) is False
    assert pode_confirmar_registro("ADMIN_SADI", SITUACAO_DISPONIVEL) is False


def test_admin_e_comunidade_preenchem_observacoes_no_cadastro():
    # RN04, RN17 - ambos os perfis preenchem; a leitura permanece restrita ao SADI
    assert pode_preencher_observacoes("ADMIN_SADI") is True
    assert pode_preencher_observacoes("COMUNIDADE") is True


def test_confirmacao_gera_registro_de_auditoria():
    # RN16 - ver docs/01-escopo-e-regras.md
    alteracoes = alteracoes_da_confirmacao(
        id_objeto=5,
        id_usuario=8,
        situacao_anterior=SITUACAO_PENDENTE,
        data_hora="2026-10-08T12:30:00+00:00",
    )
    assert [alteracao.campo_alterado for alteracao in alteracoes] == [
        "status_atual",
        "id_usuario_validador",
    ]
    assert all(alteracao.id_objeto == 5 for alteracao in alteracoes)
    assert all(alteracao.id_usuario == 8 for alteracao in alteracoes)
    assert all(alteracao.data_hora == "2026-10-08T12:30:00+00:00" for alteracao in alteracoes)
    assert alteracoes[0].valor_anterior == SITUACAO_PENDENTE
    assert alteracoes[0].valor_novo == SITUACAO_DISPONIVEL
    assert alteracoes[1].valor_anterior is None
    assert alteracoes[1].valor_novo == "8"
