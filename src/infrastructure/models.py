from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.db.models import Q


class Perfil(models.Model):
    # RN02 - ver docs/01-escopo-e-regras.md
    id_perfil = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=20, unique=True)

    class Meta:
        db_table = "perfil"
        constraints = [
            models.CheckConstraint(
                condition=Q(nome__in=["COMUNIDADE", "ADMIN_SADI"]),
                name="perfil_nome_valido",
            ),
        ]

    def __str__(self) -> str:
        return self.nome


class UsuarioManager(BaseUserManager):
    def create_user(self, matricula, email, nome, senha=None, perfil=None, ativo=True, **extra_fields):
        if not matricula:
            raise ValueError("Matrícula obrigatória")
        email = self.normalize_email(email)
        usuario = self.model(
            matricula=matricula,
            email=email,
            nome=nome,
            ativo=ativo,
            perfil=perfil,
            **extra_fields,
        )
        if senha:
            usuario.set_password(senha)
        else:
            usuario.set_unusable_password()
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, matricula, email, nome, senha=None, perfil=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(matricula, email, nome, senha=senha, perfil=perfil, **extra_fields)


class Usuario(AbstractBaseUser, PermissionsMixin):
    # RN01, RN02 - ver docs/01-escopo-e-regras.md
    id_usuario = models.AutoField(primary_key=True)
    nome = models.TextField()
    matricula = models.TextField(unique=True)
    email = models.TextField(unique=True)
    password = models.TextField(db_column="senha_hash")
    ativo = models.BooleanField(default=True)
    perfil = models.ForeignKey(
        Perfil,
        db_column="id_perfil",
        on_delete=models.PROTECT,
    )

    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = "matricula"
    REQUIRED_FIELDS = ["email", "nome"]

    class Meta:
        db_table = "usuario"
        constraints = [
            models.CheckConstraint(
                condition=Q(ativo__in=[True, False]),
                name="usuario_ativo_valido",
            ),
        ]

    @property
    def is_active(self) -> bool:
        return bool(self.ativo)

    @is_active.setter
    def is_active(self, value: bool) -> None:
        self.ativo = bool(value)


class Local(models.Model):
    id_local = models.AutoField(primary_key=True)
    nome = models.TextField(unique=True)
    descricao = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "local"

    def __str__(self) -> str:
        return self.nome


class Objeto(models.Model):
    # RN04, RN05, RN10 - ver docs/01-escopo-e-regras.md
    STATUS_CHOICES = [
        ("PENDENTE_CONFIRMACAO", "PENDENTE_CONFIRMACAO"),
        ("DISPONIVEL", "DISPONIVEL"),
        ("SOLICITADO", "SOLICITADO"),
        ("RETIRADO", "RETIRADO"),
        ("RECUSADO", "RECUSADO"),
    ]

    id_objeto = models.AutoField(primary_key=True)
    descricao = models.TextField()
    data_encontrado = models.TextField()
    observacoes = models.TextField(null=True, blank=True)
    status_atual = models.TextField(default="PENDENTE_CONFIRMACAO")
    usuario_cadastro = models.ForeignKey(
        Usuario,
        db_column="id_usuario_cadastro",
        on_delete=models.PROTECT,
        related_name="objetos_cadastrados",
    )
    usuario_validador = models.ForeignKey(
        Usuario,
        db_column="id_usuario_validador",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="objetos_validados",
    )
    local = models.ForeignKey(Local, db_column="id_local", on_delete=models.PROTECT)
    criado_em = models.TextField()

    class Meta:
        db_table = "objeto"
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    status_atual__in=[
                        "PENDENTE_CONFIRMACAO",
                        "DISPONIVEL",
                        "SOLICITADO",
                        "RETIRADO",
                        "RECUSADO",
                    ]
                ),
                name="objeto_status_valido",
            ),
        ]


class Midia(models.Model):
    # RN04 - ver docs/01-escopo-e-regras.md
    id_midia = models.AutoField(primary_key=True)
    tipo_midia = models.TextField()
    caminho_arquivo = models.TextField()
    data_envio = models.TextField()
    objeto = models.ForeignKey(Objeto, db_column="id_objeto", on_delete=models.CASCADE, related_name="midias")

    class Meta:
        db_table = "midia"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_midia__in=["FOTO", "VIDEO"]),
                name="midia_tipo_valido",
            ),
        ]


class SolicitacaoRetirada(models.Model):
    # RN11 - ver docs/01-escopo-e-regras.md
    STATUS_CHOICES = [
        ("PENDENTE", "PENDENTE"),
        ("APROVADA", "APROVADA"),
        ("RECUSADA", "RECUSADA"),
        ("CONCLUIDA", "CONCLUIDA"),
    ]

    id_solicitacao = models.AutoField(primary_key=True)
    data_solicitacao = models.TextField()
    status_solicitacao = models.TextField(default="PENDENTE")
    observacoes = models.TextField(null=True, blank=True)
    objeto = models.ForeignKey(
        Objeto,
        db_column="id_objeto",
        on_delete=models.PROTECT,
        related_name="solicitacoes_retirada",
    )
    usuario_solicitando = models.ForeignKey(
        Usuario,
        db_column="id_usuario_solicitando",
        on_delete=models.PROTECT,
        related_name="solicitacoes_solicitadas",
    )
    usuario_analista = models.ForeignKey(
        Usuario,
        db_column="id_usuario_analista",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="solicitacoes_analisadas",
    )

    class Meta:
        db_table = "solicitacao_retirada"
        constraints = [
            models.CheckConstraint(
                condition=Q(status_solicitacao__in=["PENDENTE", "APROVADA", "RECUSADA", "CONCLUIDA"]),
                name="solicitacao_status_valido",
            ),
        ]


class Retirada(models.Model):
    # RN11, RN12 - ver docs/01-escopo-e-regras.md
    id_retirada = models.AutoField(primary_key=True)
    data_hora_retirada = models.TextField()
    observacao = models.TextField(null=True, blank=True)
    solicitacao = models.OneToOneField(
        SolicitacaoRetirada,
        db_column="id_solicitacao",
        on_delete=models.PROTECT,
        related_name="retirada",
    )
    objeto = models.ForeignKey(
        Objeto,
        db_column="id_objeto",
        on_delete=models.PROTECT,
        related_name="retiradas",
    )
    matricula_retirante = models.TextField()
    usuario_sadi = models.ForeignKey(
        Usuario,
        db_column="id_usuario_sadi",
        on_delete=models.PROTECT,
        related_name="retiradas_registradas",
    )

    class Meta:
        db_table = "retirada"


class HistoricoAlteracao(models.Model):
    # RN16 - ver docs/01-escopo-e-regras.md
    id_historico = models.AutoField(primary_key=True)
    data_hora = models.TextField()
    campo_alterado = models.TextField()
    valor_anterior = models.TextField(null=True, blank=True)
    valor_novo = models.TextField(null=True, blank=True)
    usuario = models.ForeignKey(
        Usuario,
        db_column="id_usuario",
        on_delete=models.PROTECT,
        related_name="alteracoes",
    )
    objeto = models.ForeignKey(
        Objeto,
        db_column="id_objeto",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="historico_alteracoes",
    )
    id_retirada = models.IntegerField(db_column="id_retirada", null=True, blank=True)

    class Meta:
        db_table = "historico_alteracao"
        constraints = [
            models.CheckConstraint(
                condition=Q(objeto__isnull=False) | Q(id_retirada__isnull=False),
                name="historico_alvo_valido",
            ),
        ]
