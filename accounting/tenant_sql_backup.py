"""
Per-tenant SQL backup / restore for shared-database multi-tenancy.

Export produces a PostgreSQL-compatible .sql file with DELETE + INSERT statements
for every row belonging to one tenant (including child tables without a tenant FK).
Filename convention: ``{tenant_name}{ddmmyyyy}.sql``.
"""
from __future__ import annotations

import re
from datetime import date, datetime, time
from decimal import Decimal
from typing import Any, List, Optional, Sequence, Tuple

from django.apps import apps
from django.db import connection, transaction
from django.db.models import Model, QuerySet
from django.utils import timezone
from django.utils.text import get_valid_filename


BACKUP_FORMAT = 'ACCOUNTING2_TENANT_SQL_BACKUP'
BACKUP_VERSION = 1

# Insert order: parents before children (FK-safe).
# filter_path: ORM lookup from model → tenant, e.g. 'tenant' or 'journal__tenant'
EXPORT_TABLES: Sequence[Tuple[str, str]] = (
    ('accounting.FiscalYear', 'tenant'),
    ('accounting.CompanySetting', 'tenant'),
    ('accounting.Account', 'tenant'),
    ('accounting.FinancialStatementMapping', 'tenant'),
    ('accounting.ProductUnit', 'tenant'),
    ('accounting.Warehouse', 'tenant'),
    ('accounting.Customer', 'tenant'),
    ('accounting.Supplier', 'tenant'),
    ('accounting.Product', 'tenant'),
    ('accounting.StockBalance', 'tenant'),
    ('accounting.Employee', 'tenant'),
    ('accounting.OverheadPool', 'tenant'),
    ('accounting.OverheadPoolAccount', 'pool__tenant'),
    ('accounting.Journal', 'tenant'),
    ('accounting.JournalLine', 'journal__tenant'),
    ('accounting.JournalAttachment', 'journal__tenant'),
    ('accounting.Quotation', 'tenant'),
    ('accounting.QuotationItem', 'quotation__tenant'),
    ('accounting.Invoice', 'tenant'),
    ('accounting.InvoiceItem', 'invoice__tenant'),
    ('accounting.Purchase', 'tenant'),
    ('accounting.PurchaseItem', 'purchase__tenant'),
    ('accounting.CreditDebitNote', 'tenant'),
    ('accounting.CreditDebitNoteItem', 'note__tenant'),
    ('accounting.Receipt', 'tenant'),
    ('accounting.Payment', 'tenant'),
    ('accounting.CustomerDeposit', 'tenant'),
    ('accounting.CustomerDepositApplication', 'deposit__tenant'),
    ('accounting.VendorDeposit', 'tenant'),
    ('accounting.VendorDepositApplication', 'deposit__tenant'),
    ('accounting.WithholdingTaxCertificate', 'tenant'),
    ('accounting.StockMove', 'tenant'),
    ('accounting.ElectricityBill', 'tenant'),
    ('accounting.FixedAsset', 'tenant'),
    ('accounting.Budget', 'tenant'),
    ('accounting.PayrollPeriod', 'tenant'),
    ('accounting.PayrollRecord', 'tenant'),
    ('accounting.PayrollPayment', 'tenant'),
    ('accounting.JobOrder', 'tenant'),
    ('accounting.JobOrderEmployee', 'tenant'),
    ('accounting.JobCost', 'tenant'),
    ('accounting.OverheadAllocationRun', 'tenant'),
    ('accounting.OverheadAllocationLine', 'run__tenant'),
    ('accounting.TaxMonthClose', 'tenant'),
    ('accounting.TaxAuditTrail', 'tenant'),
    ('accounting.TenantActivityLog', 'tenant'),
    ('accounting.PackagePayment', 'tenant'),
    ('accounting.UserProfile', 'tenant'),
    ('accounting.UserFeaturePermission', 'tenant'),
)


class TenantBackupError(Exception):
    """Raised when export/import cannot proceed safely."""


def _resolve_model(label: str) -> type[Model]:
    return apps.get_model(label)


def backup_filename(tenant, when: Optional[date] = None) -> str:
    """Return ``{tenant_name}{ddmmyyyy}.sql`` (filesystem-safe)."""
    when = when or timezone.localdate()
    raw_name = (tenant.name or tenant.slug or 'tenant').strip()
    safe = get_valid_filename(raw_name).replace(' ', '_')
    safe = safe.strip('._-')
    if not safe:
        safe = get_valid_filename(tenant.slug) or 'tenant'
        safe = safe.strip('._-') or 'tenant'
    return f'{safe}{when.strftime("%d%m%Y")}.sql'


def _concrete_columns(model: type[Model]) -> List[str]:
    cols = []
    for field in model._meta.local_fields:
        if field.many_to_many:
            continue
        cols.append(field.column)
    return cols


def _db_columns_for_table(table: str) -> set[str]:
    with connection.cursor() as cursor:
        description = connection.introspection.get_table_description(cursor, table)
    return {col.name for col in description}


def _sql_literal(value: Any) -> str:
    if value is None:
        return 'NULL'
    if isinstance(value, bool):
        return 'TRUE' if value else 'FALSE'
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        if value != value or value in (float('inf'), float('-inf')):
            return 'NULL'
        return repr(value)
    if isinstance(value, Decimal):
        return format(value, 'f')
    if isinstance(value, datetime):
        if timezone.is_aware(value):
            value = timezone.localtime(value)
            return _quote_str(value.strftime('%Y-%m-%d %H:%M:%S.%f%z'))
        return _quote_str(value.strftime('%Y-%m-%d %H:%M:%S.%f'))
    if isinstance(value, date):
        return _quote_str(value.isoformat())
    if isinstance(value, time):
        return _quote_str(value.isoformat())
    if isinstance(value, (bytes, memoryview)):
        raw = bytes(value)
        return f"E'\\\\x{raw.hex()}'"
    if isinstance(value, (list, dict)):
        import json
        return _quote_str(json.dumps(value, ensure_ascii=False, default=str))
    # FileField / ImageField / str / UUID / etc.
    return _quote_str(str(value))

def _quote_str(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def _quote_ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _row_values(model: type[Model], obj: Model, columns: Sequence[str]) -> List[Any]:
    values = []
    field_by_column = {f.column: f for f in model._meta.local_fields}
    for col in columns:
        field = field_by_column[col]
        values.append(getattr(obj, field.attname))
    return values


def _sql_literal_for_field(field, value: Any) -> str:
    lit = _sql_literal(value)
    if value is not None and field.get_internal_type() == 'JSONField' and lit != 'NULL':
        return f'{lit}::jsonb'
    return lit


def _queryset_for(tenant, model: type[Model], filter_path: str) -> QuerySet:
    return model.objects.filter(**{filter_path: tenant}).order_by('pk')


def wipe_tenant_backup_tables(tenant) -> None:
    """Delete all backed-up tenant rows (child → parent). Keeps the Tenant row."""
    for label, filter_path in reversed(EXPORT_TABLES):
        model = _resolve_model(label)
        model.objects.filter(**{filter_path: tenant}).delete()


def export_tenant_sql(tenant) -> str:
    """Build a full SQL backup string for one tenant."""
    now = timezone.localtime()
    lines: List[str] = [
        f'-- {BACKUP_FORMAT} {BACKUP_VERSION}',
        f'-- tenant_id: {tenant.pk}',
        f'-- tenant_slug: {tenant.slug}',
        f'-- tenant_name: {tenant.name}',
        f'-- exported_at: {now.isoformat()}',
        '-- NOTE: FileField/ImageField values are stored paths only; copy MEDIA files separately if needed.',
        '-- NOTE: Restore is intended after clearing this tenant\'s data (or via the Import UI).',
        '',
        'BEGIN;',
        '',
    ]

    # DELETE in reverse dependency order
    lines.append(f'-- Clear existing data for tenant_id={tenant.pk}')
    for label, filter_path in reversed(EXPORT_TABLES):
        model = _resolve_model(label)
        table = model._meta.db_table
        if filter_path == 'tenant':
            lines.append(
                f'DELETE FROM {_quote_ident(table)} WHERE {_quote_ident("tenant_id")} = {int(tenant.pk)};'
            )
        else:
            # Child table: delete via parent subquery
            parent_field = filter_path.split('__')[0]
            parent_model_field = model._meta.get_field(parent_field)
            parent_model = parent_model_field.related_model
            parent_table = parent_model._meta.db_table
            fk_col = parent_model_field.column
            # Remaining path after parent, e.g. journal__tenant → tenant on parent
            rest = '__'.join(filter_path.split('__')[1:])
            if rest == 'tenant':
                lines.append(
                    f'DELETE FROM {_quote_ident(table)} WHERE {_quote_ident(fk_col)} IN '
                    f'(SELECT {_quote_ident("id")} FROM {_quote_ident(parent_table)} '
                    f'WHERE {_quote_ident("tenant_id")} = {int(tenant.pk)});'
                )
            else:
                # Should not happen with current EXPORT_TABLES; fall back to ORM ids
                ids = list(
                    model.objects.filter(**{filter_path: tenant}).values_list('pk', flat=True)
                )
                if ids:
                    id_list = ', '.join(str(i) for i in ids)
                    lines.append(
                        f'DELETE FROM {_quote_ident(table)} WHERE {_quote_ident("id")} IN ({id_list});'
                    )
                else:
                    lines.append(f'-- (no rows) DELETE skipped for {_quote_ident(table)}')
    lines.append('')

    # INSERT in forward order
    for label, filter_path in EXPORT_TABLES:
        model = _resolve_model(label)
        table = model._meta.db_table
        all_columns = _concrete_columns(model)
        db_columns = _db_columns_for_table(table)
        columns = [col for col in all_columns if col in db_columns]
        qs = _queryset_for(tenant, model, filter_path)
        count = qs.count()
        lines.append(f'-- {label} → {table} ({count} rows)')
        if count == 0:
            lines.append('')
            continue
        if not columns:
            lines.append(f'-- skipped: no compatible columns found in DB table "{table}"')
            lines.append('')
            continue
        col_sql = ', '.join(_quote_ident(c) for c in columns)
        field_by_column = {f.column: f for f in model._meta.local_fields if f.column in columns}
        field_attnames = [field_by_column[c].attname for c in columns]
        for vals in qs.values_list(*field_attnames):
            val_sql = ', '.join(
                _sql_literal_for_field(field_by_column[c], v)
                for c, v in zip(columns, vals)
            )
            lines.append(
                f'INSERT INTO {_quote_ident(table)} ({col_sql}) VALUES ({val_sql});'
            )
        lines.append('')

    # Bump sequences so future inserts don't collide
    lines.append('-- Reset sequences')
    seen_tables = set()
    for label, _fp in EXPORT_TABLES:
        model = _resolve_model(label)
        table = model._meta.db_table
        if table in seen_tables:
            continue
        seen_tables.add(table)
        pk = model._meta.pk
        if not pk or not getattr(pk, 'column', None):
            continue
        if pk.get_internal_type() not in ('AutoField', 'BigAutoField', 'SmallAutoField'):
            continue
        lines.append(
            f"SELECT setval(pg_get_serial_sequence('{table}', '{pk.column}'), "
            f"COALESCE((SELECT MAX({_quote_ident(pk.column)}) FROM {_quote_ident(table)}), 1));"
        )

    lines.append('')
    lines.append('COMMIT;')
    lines.append('')
    return '\n'.join(lines)


def _parse_header(sql_text: str) -> dict:
    meta = {}
    for line in sql_text.splitlines()[:20]:
        if not line.startswith('--'):
            continue
        body = line[2:].strip()
        if body.startswith(BACKUP_FORMAT):
            parts = body.split()
            meta['format'] = parts[0]
            if len(parts) > 1 and parts[1].isdigit():
                meta['version'] = int(parts[1])
        elif ':' in body:
            key, _, val = body.partition(':')
            key = key.strip().lower().replace(' ', '_')
            if key in ('tenant_id', 'tenant_slug', 'tenant_name', 'exported_at'):
                meta[key] = val.strip()
    return meta


def _rewrite_tenant_ids(sql_text: str, source_tenant_id: int, target_tenant_id: int) -> str:
    if source_tenant_id == target_tenant_id:
        return sql_text
    # Rewrite only tenant_id literals in DELETE/INSERT we generate.
    # Pattern: "tenant_id" = N   or   tenant_id column value between commas after id
    out = sql_text
    out = re.sub(
        rf'(DELETE FROM "[^"]+" WHERE "tenant_id" = ){source_tenant_id}(;)',
        rf'\g<1>{target_tenant_id}\2',
        out,
    )
    out = re.sub(
        rf'(WHERE "tenant_id" = ){source_tenant_id}(\))',
        rf'\g<1>{target_tenant_id}\2',
        out,
    )
    # INSERT column lists always include "tenant_id"; replace the value that sits in that column.
    # Safer approach: replace `, {source},` when preceded by opening values that start with (id, tenant_id, ...)
    # Match VALUES (pk, source_tenant_id, ...) — tenant_id is always the column named tenant_id;
    # for tables with tenant_id, our export puts it at its natural column order (often 2nd).
    def repl_insert(match: re.Match) -> str:
        prefix, cols, values = match.group(1), match.group(2), match.group(3)
        col_list = [c.strip().strip('"') for c in cols.split(',')]
        if 'tenant_id' not in col_list:
            return match.group(0)
        idx = col_list.index('tenant_id')
        # Split values respecting quotes — simple scanner
        parts: List[str] = []
        buf: List[str] = []
        in_str = False
        i = 0
        while i < len(values):
            ch = values[i]
            if in_str:
                buf.append(ch)
                if ch == "'":
                    if i + 1 < len(values) and values[i + 1] == "'":
                        buf.append(values[i + 1])
                        i += 2
                        continue
                    in_str = False
                i += 1
                continue
            if ch == "'":
                in_str = True
                buf.append(ch)
                i += 1
                continue
            if ch == ',':
                parts.append(''.join(buf).strip())
                buf = []
                i += 1
                continue
            buf.append(ch)
            i += 1
        if buf or values.endswith(','):
            parts.append(''.join(buf).strip())
        if idx >= len(parts):
            return match.group(0)
        if parts[idx] == str(source_tenant_id):
            parts[idx] = str(target_tenant_id)
        return f'{prefix}({cols}) VALUES ({", ".join(parts)});'

    out = re.sub(
        r'(INSERT INTO "[^"]+" )'
        r'\(([^)]+)\) VALUES \((.*)\);',
        repl_insert,
        out,
    )
    return out


def _split_sql_statements(sql_text: str) -> List[str]:
    """Split on semicolons outside quotes (good enough for our generated SQL)."""
    stmts: List[str] = []
    buf: List[str] = []
    in_str = False
    i = 0
    text = sql_text
    while i < len(text):
        ch = text[i]
        if in_str:
            buf.append(ch)
            if ch == "'":
                if i + 1 < len(text) and text[i + 1] == "'":
                    buf.append(text[i + 1])
                    i += 2
                    continue
                in_str = False
            i += 1
            continue
        if ch == "'":
            in_str = True
            buf.append(ch)
            i += 1
            continue
        if ch == ';':
            stmt = ''.join(buf).strip()
            if stmt:
                stmts.append(stmt)
            buf = []
            i += 1
            continue
        # strip full-line comments when buffer empty
        if ch == '-' and i + 1 < len(text) and text[i + 1] == '-' and not ''.join(buf).strip():
            while i < len(text) and text[i] != '\n':
                i += 1
            continue
        buf.append(ch)
        i += 1
    tail = ''.join(buf).strip()
    if tail:
        stmts.append(tail)
    return stmts


def import_tenant_sql(tenant, sql_text: str, *, wipe_first: bool = True) -> dict:
    """
    Restore a tenant SQL backup into ``tenant``.

    - Validates backup header
    - Optionally wipes current tenant business data (recommended)
    - Rewrites tenant_id from the dump to the target tenant
    - Executes INSERT/SELECT setval statements (skips DELETE; wipe handles that)
    """
    meta = _parse_header(sql_text)
    if meta.get('format') != BACKUP_FORMAT:
        raise TenantBackupError(
            'ไฟล์นี้ไม่ใช่รูปแบบ SQL backup ของระบบ (ต้องมี header ACCOUNTING2_TENANT_SQL_BACKUP)'
        )
    try:
        source_tenant_id = int(meta.get('tenant_id') or '')
    except (TypeError, ValueError) as exc:
        raise TenantBackupError('ไม่พบ tenant_id ใน header ของไฟล์ backup') from exc

    rewritten = _rewrite_tenant_ids(sql_text, source_tenant_id, int(tenant.pk))
    statements = _split_sql_statements(rewritten)

    # Prefer INSERT + sequence reset only; Django wipe is safer than dump DELETEs
    # when target tenant_id differs from source.
    runnable = []
    for stmt in statements:
        upper = stmt.lstrip().upper()
        if upper.startswith('BEGIN') or upper.startswith('COMMIT') or upper.startswith('ROLLBACK'):
            continue
        if upper.startswith('DELETE'):
            continue
        if upper.startswith('INSERT') or upper.startswith('SELECT SETVAL') or upper.startswith('SELECT SETVAL'.lower()):
            runnable.append(stmt)
        elif upper.startswith('SELECT') and 'SETVAL' in upper:
            runnable.append(stmt)

    inserted = 0
    with transaction.atomic():
        if wipe_first:
            wipe_tenant_backup_tables(tenant)
        with connection.cursor() as cursor:
            for stmt in runnable:
                try:
                    cursor.execute(stmt)
                except Exception as exc:
                    raise TenantBackupError(
                        f'นำเข้าไม่สำเร็จใกล้คำสั่ง: {stmt[:160]}… — {exc}'
                    ) from exc
                if stmt.lstrip().upper().startswith('INSERT'):
                    inserted += 1

    return {
        'source_tenant_id': source_tenant_id,
        'source_slug': meta.get('tenant_slug', ''),
        'source_name': meta.get('tenant_name', ''),
        'target_tenant_id': tenant.pk,
        'inserted_rows': inserted,
        'wiped': wipe_first,
    }


def export_tenant_sql_response_bytes(tenant) -> Tuple[str, bytes]:
    """Return (filename, utf-8 bytes) for download."""
    name = backup_filename(tenant)
    content = export_tenant_sql(tenant)
    return name, content.encode('utf-8')
