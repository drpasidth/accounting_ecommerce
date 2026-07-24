import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0008_userprofile'),
    ]

    operations = [
        # Step 1: Drop old FK from JournalLine so we can change Account PK
        migrations.RunSQL(
            sql="""
                ALTER TABLE accounting_journalline
                    DROP CONSTRAINT IF EXISTS accounting_journalli_account_code_30cd0e5d_fk_accountin;
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
        # Step 2: Add id sequence and column to Account (not yet PK)
        migrations.RunSQL(
            sql="""
                CREATE SEQUENCE IF NOT EXISTS accounting_account_id_seq;
                ALTER TABLE accounting_account
                    ADD COLUMN IF NOT EXISTS id bigint DEFAULT nextval('accounting_account_id_seq');
                UPDATE accounting_account SET id = nextval('accounting_account_id_seq') WHERE id IS NULL;
                ALTER TABLE accounting_account ALTER COLUMN id SET NOT NULL;
            """,
            reverse_sql="ALTER TABLE accounting_account DROP COLUMN IF EXISTS id;",
        ),
        # Step 3: Drop old PK from code (CASCADE drops dependent indexes), make id the new PK
        migrations.RunSQL(
            sql="""
                ALTER TABLE accounting_account DROP CONSTRAINT accounting_account_pkey CASCADE;
                ALTER TABLE accounting_account ADD PRIMARY KEY (id);
                ALTER SEQUENCE accounting_account_id_seq OWNED BY accounting_account.id;
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
        # Step 4: Add account_id to JournalLine, populate from account_code lookup, drop old column
        migrations.RunSQL(
            sql="""
                ALTER TABLE accounting_journalline
                    ADD COLUMN IF NOT EXISTS account_id bigint;
                UPDATE accounting_journalline jl
                    SET account_id = a.id
                    FROM accounting_account a
                    WHERE a.code = jl.account_code;
                ALTER TABLE accounting_journalline
                    ALTER COLUMN account_id SET NOT NULL;
                ALTER TABLE accounting_journalline
                    ADD CONSTRAINT accounting_journalline_account_id_fk
                    FOREIGN KEY (account_id) REFERENCES accounting_account(id)
                    DEFERRABLE INITIALLY DEFERRED;
                ALTER TABLE accounting_journalline DROP COLUMN IF EXISTS account_code;
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
        # Step 5: Update Django's state only (no SQL - already done above)
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.AddField(
                    model_name='account',
                    name='id',
                    field=models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID'),
                ),
                migrations.AlterField(
                    model_name='account',
                    name='code',
                    field=models.CharField(max_length=20),
                ),
                migrations.AlterField(
                    model_name='journalline',
                    name='account',
                    field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='accounting.account'),
                ),
            ],
        ),
    ]
