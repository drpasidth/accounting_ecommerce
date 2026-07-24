# Accounting Django Conversion

This project converts `F:/AI/streamlit/accounting.py` into a Django web app.

## Project path

- `F:/AI/accounting_django`

## Database

PostgreSQL is configured in `config/settings.py` with:

- User: `root`
- Password: `pS@0922648640Sp`
- Database: `accounting_db`
- Host: `localhost`
- Port: `5432`

Create the database first in PostgreSQL if it does not exist.

## Install

```bash
pip install -r requirements.txt
```

## Run migrations

```bash
python manage.py makemigrations accounting
python manage.py migrate
```

Default chart of accounts will be seeded automatically after migration.

## Start server

```bash
python manage.py runserver
```

## Import existing SQLite data

```bash
python manage.py import_sqlite_accounting --sqlite-path "F:/AI/streamlit/accounting.db"
```

To replace existing PostgreSQL data during import:

```bash
python manage.py import_sqlite_accounting --sqlite-path "F:/AI/streamlit/accounting.db" --truncate
```

## Included modules

- Dashboard
- Chart of accounts and ledger view
- Journal entries
- Inventory and stock movements
- AR invoices
- AP purchases
- Receipts and payments
- Financial reports

## Notes

- This is a Django conversion of the main accounting workflow from the Streamlit app.
- Excel and PDF report export endpoints are available from the financial reports page.
- Print-ready invoice and receipt pages are available from the invoice and payment history screens.
- The project includes a management command to import data from the legacy SQLite database into PostgreSQL.
