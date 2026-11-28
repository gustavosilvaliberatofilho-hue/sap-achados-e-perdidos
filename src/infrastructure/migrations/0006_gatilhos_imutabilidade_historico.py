from django.db import migrations

SQL_CRIAR_GATILHOS_SQLITE = (
    "CREATE TRIGGER IF NOT EXISTS trg_historico_sem_update "
    "BEFORE UPDATE ON historico_alteracao "
    "BEGIN SELECT RAISE(ABORT, 'historico_alteracao é imutável (RN12, RN16)'); END;",
    "CREATE TRIGGER IF NOT EXISTS trg_historico_sem_delete "
    "BEFORE DELETE ON historico_alteracao "
    "BEGIN SELECT RAISE(ABORT, 'historico_alteracao é imutável (RN12, RN16)'); END;",
)

SQL_REMOVER_GATILHOS_SQLITE = (
    "DROP TRIGGER IF EXISTS trg_historico_sem_update;",
    "DROP TRIGGER IF EXISTS trg_historico_sem_delete;",
)

SQL_CRIAR_FUNCAO_POSTGRES = """
CREATE OR REPLACE FUNCTION bloquear_mutacao_historico()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION 'historico_alteracao é imutável (RN12, RN16)';
END;
$$;
"""

SQL_CRIAR_GATILHOS_POSTGRES = (
    "DROP TRIGGER IF EXISTS trg_historico_sem_update ON historico_alteracao;",
    """
    CREATE TRIGGER trg_historico_sem_update
    BEFORE UPDATE ON historico_alteracao
    FOR EACH ROW
    EXECUTE FUNCTION bloquear_mutacao_historico();
    """,
    "DROP TRIGGER IF EXISTS trg_historico_sem_delete ON historico_alteracao;",
    """
    CREATE TRIGGER trg_historico_sem_delete
    BEFORE DELETE ON historico_alteracao
    FOR EACH ROW
    EXECUTE FUNCTION bloquear_mutacao_historico();
    """,
)

SQL_REMOVER_GATILHOS_POSTGRES = (
    "DROP TRIGGER IF EXISTS trg_historico_sem_update ON historico_alteracao;",
    "DROP TRIGGER IF EXISTS trg_historico_sem_delete ON historico_alteracao;",
    "DROP FUNCTION IF EXISTS bloquear_mutacao_historico();",
)


def criar_gatilhos(cursor, vendor):
    if vendor == "postgresql":
        cursor.execute(SQL_CRIAR_FUNCAO_POSTGRES)
        for sql in SQL_CRIAR_GATILHOS_POSTGRES:
            cursor.execute(sql)
    else:
        for sql in SQL_CRIAR_GATILHOS_SQLITE:
            cursor.execute(sql)


def remover_gatilhos(cursor, vendor):
    if vendor == "postgresql":
        for sql in SQL_REMOVER_GATILHOS_POSTGRES:
            cursor.execute(sql)
    else:
        for sql in SQL_REMOVER_GATILHOS_SQLITE:
            cursor.execute(sql)


def aplicar_gatilhos(apps, schema_editor):
    vendor = schema_editor.connection.vendor
    with schema_editor.connection.cursor() as cursor:
        criar_gatilhos(cursor, vendor)


def desfazer_gatilhos(apps, schema_editor):
    vendor = schema_editor.connection.vendor
    with schema_editor.connection.cursor() as cursor:
        remover_gatilhos(cursor, vendor)


class Migration(migrations.Migration):

    dependencies = [
        ("infrastructure", "0005_status_recusado"),
    ]

    operations = [
        migrations.RunPython(aplicar_gatilhos, desfazer_gatilhos),
    ]
