from django.db import migrations

SQL_CRIAR_GATILHOS = (
    "CREATE TRIGGER IF NOT EXISTS trg_historico_sem_update "
    "BEFORE UPDATE ON historico_alteracao "
    "BEGIN SELECT RAISE(ABORT, 'historico_alteracao é imutável (RN12, RN16)'); END;",
    "CREATE TRIGGER IF NOT EXISTS trg_historico_sem_delete "
    "BEFORE DELETE ON historico_alteracao "
    "BEGIN SELECT RAISE(ABORT, 'historico_alteracao é imutável (RN12, RN16)'); END;",
)

SQL_REMOVER_GATILHOS = (
    "DROP TRIGGER IF EXISTS trg_historico_sem_update;",
    "DROP TRIGGER IF EXISTS trg_historico_sem_delete;",
)


def criar_gatilhos(cursor):
    # RN12, RN16 - UPDATE e DELETE em historico_alteracao são abortados pelo banco
    for sql in SQL_CRIAR_GATILHOS:
        cursor.execute(sql)


def remover_gatilhos(cursor):
    # RN16 - apenas a manutenção controlada do banco remove os gatilhos
    for sql in SQL_REMOVER_GATILHOS:
        cursor.execute(sql)


def aplicar_gatilhos(apps, schema_editor):
    # RN16 - ver docs/database-schema.sql, sem alterar o contrato
    with schema_editor.connection.cursor() as cursor:
        criar_gatilhos(cursor)


def desfazer_gatilhos(apps, schema_editor):
    # RN16 - reversão da migração remove somente os gatilhos
    with schema_editor.connection.cursor() as cursor:
        remover_gatilhos(cursor)


class Migration(migrations.Migration):

    dependencies = [
        ("infrastructure", "0005_status_recusado"),
    ]

    operations = [
        migrations.RunPython(aplicar_gatilhos, desfazer_gatilhos),
    ]
