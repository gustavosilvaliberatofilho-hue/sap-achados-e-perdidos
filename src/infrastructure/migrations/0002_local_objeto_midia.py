from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("infrastructure", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Local",
            fields=[
                ("id_local", models.AutoField(primary_key=True, serialize=False)),
                ("nome", models.TextField(unique=True)),
                ("descricao", models.TextField(blank=True, null=True)),
            ],
            options={"db_table": "local"},
        ),
        migrations.CreateModel(
            name="Objeto",
            fields=[
                ("id_objeto", models.AutoField(primary_key=True, serialize=False)),
                ("descricao", models.TextField()),
                ("data_encontrado", models.TextField()),
                ("observacoes", models.TextField(blank=True, null=True)),
                ("status_atual", models.TextField(default="PENDENTE_CONFIRMACAO")),
                ("criado_em", models.TextField()),
                ("local", models.ForeignKey(db_column="id_local", on_delete=django.db.models.deletion.PROTECT, to="infrastructure.local")),
                ("usuario_cadastro", models.ForeignKey(db_column="id_usuario_cadastro", on_delete=django.db.models.deletion.PROTECT, related_name="objetos_cadastrados", to="infrastructure.usuario")),
                ("usuario_validador", models.ForeignKey(blank=True, db_column="id_usuario_validador", null=True, on_delete=django.db.models.deletion.PROTECT, related_name="objetos_validados", to="infrastructure.usuario")),
            ],
            options={
                "db_table": "objeto",
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(("status_atual__in", ["PENDENTE_CONFIRMACAO", "DISPONIVEL", "SOLICITADO", "RETIRADO"])),
                        name="objeto_status_valido",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="Midia",
            fields=[
                ("id_midia", models.AutoField(primary_key=True, serialize=False)),
                ("tipo_midia", models.TextField()),
                ("caminho_arquivo", models.TextField()),
                ("data_envio", models.TextField()),
                ("objeto", models.ForeignKey(db_column="id_objeto", on_delete=django.db.models.deletion.CASCADE, related_name="midias", to="infrastructure.objeto")),
            ],
            options={
                "db_table": "midia",
                "constraints": [
                    models.CheckConstraint(condition=models.Q(("tipo_midia__in", ["FOTO", "VIDEO"])), name="midia_tipo_valido")
                ],
            },
        ),
    ]
