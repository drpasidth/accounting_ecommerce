#!/usr/bin/env python3
"""Deploy sales + electricity features to accounting_3 cloud server."""
import os
import sys
from pathlib import Path

import paramiko
from scp import SCPClient

HOST = '178.128.92.242'
USER = 'root'
PASSWORD = os.environ.get('DEPLOY_PASSWORD', '')
REMOTE_ROOT = '/var/www/accounting_3'
LOCAL_ROOT = Path(__file__).resolve().parent.parent

UPLOAD_FILES = [
    'accounting/models.py',
    'accounting/views.py',
    'accounting/exports.py',
    'accounting/permissions.py',
    'accounting/urls.py',
    'templates/accounting/sales.html',
    'templates/accounting/electricity_bills.html',
    'templates/accounting/journals.html',
]

MIGRATION_FILES = [
    'accounting/migrations/0061_merge_20260717_1337.py',
    'accounting/migrations/0062_journal_attachment.py',
    'accounting/migrations/0063_backfill_package_permissions.py',
    'accounting/migrations/0064_invoice_withholding_tax.py',
    'accounting/migrations/0065_invoice_other_fees.py',
    'accounting/migrations/0066_electricity_bill_file.py',
    'accounting/migrations/0067_merge_20260717_electricity.py',
]


def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f'Connecting to {HOST}...')
    ssh.connect(HOST, username=USER, password=PASSWORD, timeout=60)

    with SCPClient(ssh.get_transport()) as scp:
        for rel in UPLOAD_FILES + MIGRATION_FILES:
            local = LOCAL_ROOT / rel
            if not local.exists():
                print(f'SKIP missing: {rel}')
                continue
            remote = f'{REMOTE_ROOT}/{rel.replace(chr(92), "/")}'
            print(f'Upload {rel}')
            scp.put(str(local), remote)

        # Remove conflicting migration stubs from a previous partial deploy
        ssh.exec_command(
            'rm -f /var/www/accounting_3/accounting/migrations/0062_invoice_withholding_tax.py '
            '/var/www/accounting_3/accounting/migrations/0063_invoice_other_fees.py '
            '/var/www/accounting_3/accounting/migrations/0064_electricity_bill_file.py'
        )

    commands = [
        f'mkdir -p {REMOTE_ROOT}/media/electricity_bills',
        f'chown -R www-data:www-data {REMOTE_ROOT}/media',
        f'cd {REMOTE_ROOT} && ./venv/bin/python manage.py migrate accounting --noinput',
        'systemctl restart gunicorn-accounting_3.service',
        'systemctl is-active gunicorn-accounting_3.service',
    ]
    for cmd in commands:
        print(f'RUN: {cmd}')
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=120)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode()
        err = stderr.read().decode()
        if out.strip():
            print(out.strip())
        if err.strip():
            print(err.strip(), file=sys.stderr)
        if exit_code != 0:
            print(f'Command failed with exit {exit_code}', file=sys.stderr)
            ssh.close()
            sys.exit(exit_code)

    ssh.close()
    print('Deploy completed successfully.')


if __name__ == '__main__':
    main()
