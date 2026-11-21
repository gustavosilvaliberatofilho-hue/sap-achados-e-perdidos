from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class Perfil(models.Model):
    # RN02 - ver docs/01-escopo-e-regras.md
    id_perfil = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=20, unique=True)

    class Meta:
        db_table = "perfil"

    def __str__(self) -> str:
        return self.nome


class UsuarioManager(BaseUserManager):
    def create_user(self, matricula, email, nome, senha=None, id_perfil=None, perfil=None, ativo=True, **extra_fields):
        if not matricula:
            raise ValueError("Matrícula obrigatória")
        email = self.normalize_email(email)
        if perfil is not None:
            extra_fields["perfil"] = perfil
        elif id_perfil is not None:
            extra_fields["id_perfil"] = id_perfil
        usuario = self.model(
            matricula=matricula,
            email=email,
            nome=nome,
            ativo=ativo,
            **extra_fields,
        )
        if senha:
            usuario.set_password(senha)
        else:
            usuario.set_unusable_password()
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, matricula, email, nome, senha=None, id_perfil=None, perfil=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(matricula, email, nome, senha=senha, id_perfil=id_perfil, perfil=perfil, **extra_fields)


class Usuario(AbstractBaseUser, PermissionsMixin):
    # RN01, RN02 - ver docs/01-escopo-e-regras.md
    id_usuario = models.AutoField(primary_key=True)
    nome = models.TextField()
    matricula = models.TextField(unique=True)
    email = models.TextField(unique=True)
    password = models.TextField(db_column="senha_hash")
    ativo = models.BooleanField(default=True)
    id_perfil = models.IntegerField(db_column="id_perfil")
    perfil = models.ForeignObject(
        Perfil,
        on_delete=models.PROTECT,
        from_fields=["id_perfil"],
        to_fields=["id_perfil"],
    )

    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = "matricula"
    REQUIRED_FIELDS = ["email", "nome"]

    class Meta:
        db_table = "usuario"

    @property
    def is_active(self) -> bool:
        return bool(self.ativo)

    @is_active.setter
    def is_active(self, value: bool) -> None:
        self.ativo = bool(value)
