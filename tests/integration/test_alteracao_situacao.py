from datetime import datetime, timedelta, timezone as datetime_timezone

import pytest
from django.contrib.messages import get_messages
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from src.application import consulta_itens as servico_consulta
from src.infrastructure.armazenamento import PREFIXO_DATA_URI, converter_para_data_uri
from src.infrastructure.models import HistoricoAlteracao, Local, Midia, Objeto, Usuario

DATA_FIXA = datetime(2026, 11, 23, 12, 0, tzinfo=datetime_timezone.utc)

OBJETOS_STATUS = [
    ("Garrafa térmica azul", "DISPONIVEL"),
    ("Carregador USB-C", "RETIRADO"),
    ("Chave com chaveiro verde", "SOLICITADO"),
    ("Mochila azul", "SOLICITADO"),
    ("Mochila pendente", "PENDENTE_CONFIRMACAO"),
    ("Objeto recusado", "RECUSADO"),
]

DIAS_SOLICITADO = {
    "Chave com chaveiro verde": 20,
    "Mochila azul": 2,
}


@pytest.fixture
def local_status(db):
    return Local.objects.create(nome="Portaria")


@pytest.fixture
def objetos_status(db, usuario_comunidade, usuario_admin, local_status):
    objetos = {}
    for descricao, situacao in OBJETOS_STATUS:
        objeto = Objeto.objects.create(
            descricao=descricao,
            data_encontrado="2026-10-07",
            status_atual=situacao,
            local=local_status,
            usuario_cadastro=usuario_comunidade,
            criado_em="2026-10-07T00:00:00Z",
        )
        Midia.objects.create(
            objeto=objeto,
            tipo_midia="FOTO",
            caminho_arquivo=converter_para_data_uri(Image.new("RGB", (12, 12), "green")),
            data_envio="2026-10-07T00:00:00Z",
        )
        objetos[descricao] = objeto

    for descricao, dias in DIAS_SOLICITADO.items():
        HistoricoAlteracao.objects.create(
            data_hora=(DATA_FIXA - timedelta(days=dias)).isoformat(),
            campo_alterado="status_atual",
            valor_anterior="DISPONIVEL",
            valor_novo="SOLICITADO",
            usuario=usuario_admin,
            objeto=objetos[descricao],
        )
    return objetos


def mensagens(resposta):
    return [mensagem.message for mensagem in get_messages(resposta.wsgi_request)]


def historicos(objeto):
    return list(HistoricoAlteracao.objects.filter(objeto=objeto).order_by("id_historico"))


@pytest.mark.django_db
def test_rota_de_status_exige_login_e_admin(client, usuario_comunidade, objetos_status):
    # RN01, RN03 - a proteção está no servidor, não só no botão da tela
    objeto = objetos_status["Garrafa térmica azul"]
    url = reverse("alterar_situacao", args=[objeto.id_objeto])

    anonimo = client.post(url, {"situacao": "SOLICITADO"}, follow=True)
    assert anonimo.redirect_chain[0][0] == reverse("login")

    client.force_login(usuario_comunidade)
    resposta = client.post(url, {"situacao": "SOLICITADO"}, follow=True)
    assert resposta.redirect_chain[0][0] == reverse("inicio")
    assert "Você não tem permissão para acessar esta tela." in resposta.content.decode()
    objeto.refresh_from_db()
    assert objeto.status_atual == "DISPONIVEL"
    assert not historicos(objeto)


@pytest.mark.django_db
def test_admin_confirma_pendente_pela_status_reaproveitando_f03(
    client, usuario_admin, objetos_status
):
    # RN05, RN09, RN16 - mesma transação de validador, situação e histórico
    objeto = objetos_status["Mochila pendente"]
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("alterar_situacao", args=[objeto.id_objeto]), {"situacao": "DISPONIVEL"}
    )

    assert resposta.status_code == 302
    assert resposta.url == reverse("detalhe_item", args=[objeto.id_objeto])
    assert "Registro confirmado. O item está disponível." in mensagens(resposta)
    objeto.refresh_from_db()
    assert objeto.status_atual == "DISPONIVEL"
    assert objeto.usuario_validador_id == usuario_admin.id_usuario
    registros = historicos(objeto)
    assert [registro.campo_alterado for registro in registros] == [
        "status_atual",
        "id_usuario_validador",
    ]
    assert registros[0].valor_anterior == "PENDENTE_CONFIRMACAO"
    assert registros[0].valor_novo == "DISPONIVEL"
    assert all(registro.usuario_id == usuario_admin.id_usuario for registro in registros)


@pytest.mark.django_db
def test_admin_recusa_pendente_com_historico_e_sai_da_consulta(
    client, usuario_admin, objetos_status
):
    # RN09, RN10, RN16 - recusa auditada e item fora da consulta pública
    objeto = objetos_status["Mochila pendente"]
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("alterar_situacao", args=[objeto.id_objeto]), {"situacao": "RECUSADO"}
    )

    assert "Registro recusado." in mensagens(resposta)
    objeto.refresh_from_db()
    assert objeto.status_atual == "RECUSADO"
    registro = historicos(objeto)[0]
    assert registro.campo_alterado == "status_atual"
    assert registro.valor_anterior == "PENDENTE_CONFIRMACAO"
    assert registro.valor_novo == "RECUSADO"
    assert registro.usuario_id == usuario_admin.id_usuario
    assert registro.objeto_id == objeto.id_objeto
    assert objeto.descricao not in [
        item["descricao"] for item in servico_consulta.listar_itens("COMUNIDADE")
    ]
    visiveis = [item["descricao"] for item in servico_consulta.listar_itens("ADMIN_SADI")]
    assert objeto.descricao not in visiveis
    conteudo = client.get(reverse("registros_pendentes")).content.decode()
    assert objeto.descricao not in conteudo
    publicados = servico_consulta.buscar_itens(termo=objeto.descricao, perfil="COMUNIDADE")
    assert objeto.descricao not in [item["descricao"] for item in publicados]


@pytest.mark.django_db
def test_admin_recusa_pela_tela_de_registros_pendentes(client, usuario_admin, objetos_status):
    # RN03, RN05, RN09, RN16 - mesma transação e histórico do serviço da F05
    objeto = objetos_status["Mochila pendente"]
    client.force_login(usuario_admin)

    conteudo = client.get(reverse("registros_pendentes")).content.decode()
    assert "Confirmar registro" in conteudo
    assert "Recusar registro" in conteudo

    resposta = client.post(reverse("recusar_registro", args=[objeto.id_objeto]))

    assert resposta.status_code == 302
    assert resposta.url == reverse("registros_pendentes")
    assert "Registro recusado." in mensagens(resposta)
    objeto.refresh_from_db()
    assert objeto.status_atual == "RECUSADO"
    registro = historicos(objeto)[0]
    assert registro.campo_alterado == "status_atual"
    assert registro.valor_anterior == "PENDENTE_CONFIRMACAO"
    assert registro.valor_novo == "RECUSADO"
    assert registro.usuario_id == usuario_admin.id_usuario
    assert registro.objeto_id == objeto.id_objeto
    conteudo = client.get(reverse("registros_pendentes")).content.decode()
    assert objeto.descricao not in conteudo


@pytest.mark.django_db
def test_comunidade_nao_recusa_registro_pendente(client, usuario_comunidade, objetos_status):
    # RN03, RN09 - botão oculto e rota protegida no servidor
    objeto = objetos_status["Mochila pendente"]
    client.force_login(usuario_comunidade)

    resposta = client.post(reverse("recusar_registro", args=[objeto.id_objeto]), follow=True)

    assert resposta.redirect_chain[0][0] == reverse("inicio")
    assert "Você não tem permissão para acessar esta tela." in resposta.content.decode()
    objeto.refresh_from_db()
    assert objeto.status_atual == "PENDENTE_CONFIRMACAO"
    assert not historicos(objeto)


@pytest.mark.django_db
def test_disponivel_para_solicitado_e_volta(client, usuario_admin, objetos_status):
    # RN09, RN16 - cada mudança gera seu registro de auditoria
    objeto = objetos_status["Garrafa térmica azul"]
    client.force_login(usuario_admin)

    ida = client.post(
        reverse("alterar_situacao", args=[objeto.id_objeto]), {"situacao": "SOLICITADO"}
    )
    assert "Situação atualizada com sucesso." in mensagens(ida)
    objeto.refresh_from_db()
    assert objeto.status_atual == "SOLICITADO"
    assert [registro.valor_novo for registro in historicos(objeto)] == ["SOLICITADO"]

    volta = client.post(
        reverse("alterar_situacao", args=[objeto.id_objeto]), {"situacao": "DISPONIVEL"}
    )
    assert "Situação atualizada com sucesso." in mensagens(volta)
    objeto.refresh_from_db()
    assert objeto.status_atual == "DISPONIVEL"
    assert [registro.valor_novo for registro in historicos(objeto)] == [
        "SOLICITADO",
        "DISPONIVEL",
    ]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "descricao, destino",
    [
        ("Mochila pendente", "SOLICITADO"),
        ("Mochila pendente", "RETIRADO"),
        ("Carregador USB-C", "DISPONIVEL"),
        ("Objeto recusado", "DISPONIVEL"),
        ("Garrafa térmica azul", "RETIRADO"),
    ],
)
def test_transicao_forcada_pelo_endereco_e_recusada(
    client, usuario_admin, objetos_status, descricao, destino
):
    # RN09, RN10 - servidor recusa a transição mesmo sem passar pela tela
    objeto = objetos_status[descricao]
    situacao_anterior = objeto.status_atual
    quantidade = len(historicos(objeto))
    client.force_login(usuario_admin)

    resposta = client.get(
        reverse("alterar_situacao_forcada", args=[objeto.id_objeto, destino]), follow=True
    )

    assert "Esta situação não pode ser alterada por esta tela." in mensagens(resposta)
    objeto.refresh_from_db()
    assert objeto.status_atual == situacao_anterior
    assert len(historicos(objeto)) == quantidade


@pytest.mark.django_db
@pytest.mark.parametrize(
    "descricao, destino, situacao_esperada",
    [
        ("Mochila pendente", "RECUSADO", "PENDENTE_CONFIRMACAO"),
        ("Mochila pendente", "DISPONIVEL", "PENDENTE_CONFIRMACAO"),
        ("Garrafa térmica azul", "SOLICITADO", "DISPONIVEL"),
    ],
)
def test_falha_na_auditoria_desfaz_situacao_e_validador(
    client, usuario_admin, objetos_status, monkeypatch, descricao, destino, situacao_esperada
):
    # RN16 - se qualquer gravação falhar, nada é salvo
    objeto = objetos_status[descricao]
    client.force_login(usuario_admin)

    def falha_na_auditoria(**kwargs):
        raise RuntimeError("falha ao gravar histórico")

    monkeypatch.setattr(HistoricoAlteracao.objects, "create", falha_na_auditoria)
    with pytest.raises(RuntimeError):
        client.post(reverse("alterar_situacao", args=[objeto.id_objeto]), {"situacao": destino})

    objeto.refresh_from_db()
    assert objeto.status_atual == situacao_esperada
    assert not historicos(objeto)
    if destino == "DISPONIVEL":
        assert objeto.usuario_validador_id is None


@pytest.mark.django_db
def test_detalhe_oferece_apenas_opcoes_validas(client, usuario_admin, objetos_status):
    # RN09 - botão e opções variam conforme a situação atual
    client.force_login(usuario_admin)
    esperado = {
        "Mochila pendente": ["Disponível", "Recusado"],
        "Garrafa térmica azul": ["Solicitado"],
        "Chave com chaveiro verde": ["Disponível"],
        "Carregador USB-C": [],
        "Objeto recusado": [],
    }
    for descricao, rotulos in esperado.items():
        objeto = objetos_status[descricao]
        conteudo = client.get(reverse("detalhe_item", args=[objeto.id_objeto])).content.decode()
        assert ('id="botao-alterar-situacao"' in conteudo) is bool(rotulos)
        for rotulo in rotulos:
            assert f">{rotulo}</option>" in conteudo
        assert 'value="RETIRADO"' not in conteudo
        assert 'value="PENDENTE_CONFIRMACAO"' not in conteudo


@pytest.mark.django_db
def test_alerta_de_solicitado_no_detalhe_e_na_lista(client, usuario_admin, objetos_status, monkeypatch):
    # RN10 - "Solicitado há X dias" e o prazo vencido em texto, sem mudar a situação
    monkeypatch.setattr(servico_consulta, "_agora", lambda: DATA_FIXA)
    client.force_login(usuario_admin)
    antigo = objetos_status["Chave com chaveiro verde"]
    recente = objetos_status["Mochila azul"]

    detalhe_antigo = client.get(reverse("detalhe_item", args=[antigo.id_objeto])).content.decode()
    assert "Solicitado há 20 dias" in detalhe_antigo
    assert "Prazo de 14 dias vencido" in detalhe_antigo
    assert 'id="alerta-solicitado"' in detalhe_antigo

    detalhe_recente = client.get(reverse("detalhe_item", args=[recente.id_objeto])).content.decode()
    assert "Solicitado há 2 dias" in detalhe_recente
    assert "Prazo de 14 dias vencido" not in detalhe_recente

    lista = client.get(reverse("consulta_itens")).content.decode()
    assert "Solicitado há 20 dias - Prazo de 14 dias vencido" in lista
    assert "Solicitado há 2 dias" in lista

    antigo.refresh_from_db()
    recente.refresh_from_db()
    assert antigo.status_atual == "SOLICITADO"
    assert recente.status_atual == "SOLICITADO"


@pytest.mark.django_db
def test_seed_mantem_itens_solicitados_e_historico_sem_duplicar():
    # RN10, RN16 - seed idempotente com histórico calculado a partir de hoje
    call_command("seed", verbosity=0)
    call_command("seed", verbosity=0)

    for descricao, dias in DIAS_SOLICITADO.items():
        objeto = Objeto.objects.get(descricao=descricao)
        assert objeto.status_atual == "SOLICITADO"
        registros = HistoricoAlteracao.objects.filter(
            objeto=objeto, campo_alterado="status_atual", valor_novo="SOLICITADO"
        )
        assert registros.count() == 1
        data = datetime.fromisoformat(registros.get().data_hora)
        assert (timezone.now() - data).days == dias

    assert Objeto.objects.filter(status_atual="PENDENTE_CONFIRMACAO").count() == 3


@pytest.mark.django_db
def test_seed_usa_fotos_em_data_uri_e_registra_troca_da_foto_antiga():
    # RN04, RN16, RN19 - fotos do seed não dependem de arquivo local
    call_command("seed", verbosity=0)
    objeto = Objeto.objects.get(descricao="Garrafa térmica azul")
    midia = Midia.objects.get(objeto=objeto, tipo_midia="FOTO")
    assert midia.caminho_arquivo.startswith(PREFIXO_DATA_URI)
    assert all(
        foto.caminho_arquivo.startswith(PREFIXO_DATA_URI)
        for foto in Midia.objects.filter(tipo_midia="FOTO")
    )

    caminho_antigo = "/media/garrafa.jpg"
    Midia.objects.filter(pk=midia.pk).update(caminho_arquivo=caminho_antigo)
    quantidade_antes = HistoricoAlteracao.objects.filter(
        objeto=objeto, campo_alterado="caminho_arquivo"
    ).count()

    call_command("seed", verbosity=0)

    midia.refresh_from_db()
    assert midia.caminho_arquivo.startswith(PREFIXO_DATA_URI)
    registro = HistoricoAlteracao.objects.get(
        objeto=objeto, campo_alterado="caminho_arquivo", valor_anterior=caminho_antigo
    )
    assert registro.valor_novo == midia.caminho_arquivo
    assert registro.usuario.perfil.nome == "ADMIN_SADI"
    assert datetime.fromisoformat(registro.data_hora)

    call_command("seed", verbosity=0)
    assert (
        HistoricoAlteracao.objects.filter(objeto=objeto, campo_alterado="caminho_arquivo").count()
        == quantidade_antes + 1
    )


@pytest.mark.django_db
def test_seed_usa_senhas_hasheadas_e_perfis_validos():
    # RN01, RN02 - exemplos seguros hasheados e perfis ativos conforme as regras
    call_command("seed", verbosity=0)

    comunidade = Usuario.objects.get(matricula="2025101001")
    admin = Usuario.objects.get(matricula="1987654")

    assert comunidade.check_password("Senha@123")
    assert admin.check_password("Senha@123")
    assert comunidade.password != "Senha@123"
    assert admin.password != "Senha@123"
    assert comunidade.perfil.nome == "COMUNIDADE"
    assert admin.perfil.nome == "ADMIN_SADI"
    assert comunidade.ativo and admin.ativo


@pytest.mark.django_db
def test_seed_cria_contas_alunos_de_demonstracao_sem_duplicar():
    # RN01, RN02, RN17 - contas de exemplo ativas, com senha hasheada e perfil da comunidade
    call_command("seed", verbosity=0)

    matriculas = ("Aluno23", "Aluno3", "Aluno4")
    usuarios = {usuario.matricula: usuario for usuario in Usuario.objects.filter(matricula__in=matriculas)}
    assert set(usuarios) == set(matriculas)
    for matricula in matriculas:
        usuario = usuarios[matricula]
        assert usuario.check_password("1234")
        assert usuario.password != "1234"
        assert usuario.email == f"{matricula.lower()}@ifma.edu.br"
        assert usuario.nome == matricula
        assert usuario.perfil.nome == "COMUNIDADE"
        assert usuario.ativo

    hashes = {matricula: usuarios[matricula].password for matricula in matriculas}
    call_command("seed", verbosity=0)

    assert Usuario.objects.filter(matricula__in=matriculas).count() == len(matriculas)
    for matricula in matriculas:
        usuario = Usuario.objects.get(matricula=matricula)
        assert usuario.password == hashes[matricula]


@pytest.mark.django_db
def test_seed_aceita_credenciais_por_variaveis_de_ambiente_sem_rehash(monkeypatch):
    # RN01 - variáveis de ambiente substituem os exemplos sem rehash a cada execução
    monkeypatch.setenv("SEED_SENHA_COMUNIDADE", "SenhaConfigurada@456")
    monkeypatch.setenv("SEED_SENHA_ADMIN_SADI", "SenhaAdmin@789")

    call_command("seed", verbosity=0)
    comunidade = Usuario.objects.get(matricula="2025101001")
    admin = Usuario.objects.get(matricula="1987654")
    assert comunidade.check_password("SenhaConfigurada@456")
    assert admin.check_password("SenhaAdmin@789")

    hash_comunidade = comunidade.password
    hash_admin = admin.password
    call_command("seed", verbosity=0)

    comunidade.refresh_from_db()
    admin.refresh_from_db()
    assert comunidade.password == hash_comunidade
    assert admin.password == hash_admin


@pytest.mark.django_db
def test_seed_nao_sobrescreve_senha_existente_sem_configuracao(monkeypatch):
    # RN01, RN17 - uma senha definida fora do seed não volta ao exemplo seguro
    monkeypatch.delenv("SEED_SENHA_ADMIN_SADI", raising=False)
    monkeypatch.delenv("SEED_SENHA_ADM", raising=False)
    call_command("seed", verbosity=0)

    admin = Usuario.objects.get(matricula="1987654")
    admin.set_password("SenhaOperador@321")
    admin.save()
    call_command("seed", verbosity=0)

    admin.refresh_from_db()
    assert admin.check_password("SenhaOperador@321")
