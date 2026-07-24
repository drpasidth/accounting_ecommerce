#!/usr/bin/env python3
"""Deploy journal print UI (journals.html) to accounting_3 cloud server."""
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
    'templates/accounting/journals.html',
]


def main():
    if not PASSWORD:
        print('Set DEPLOY_PASSWORD environment variable first.', file=sys.stderr)
        sys.exit(1)

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f'Connecting to {HOST}...')
    ssh.connect(HOST, username=USER, password=PASSWORD, timeout=60)

    with SCPClient(ssh.get_transport()) as scp:
        for rel in UPLOAD_FILES:
            local = LOCAL_ROOT / rel
            if not local.exists():
                print(f'SKIP missing: {rel}')
                continue
            remote = f'{REMOTE_ROOT}/{rel.replace(chr(92), "/")}'
            print(f'Upload {rel}')
            scp.put(str(local), remote)

    commands = [
        'grep -c journal-export-actions /var/www/accounting_3/templates/accounting/journals.html',
        'systemctl restart gunicorn-accounting_3.service',
        'systemctl is-active gunicorn-accounting_3.service',
    ]
    for cmd in commands:
        print(f'RUN: {cmd}')
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=120)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode().strip()
        err = stderr.read().decode().strip()
        if out:
            print(out)
        if err:
            print(err, file=sys.stderr)
        if exit_code != 0:
            print(f'Command failed with exit {exit_code}', file=sys.stderr)
            ssh.close()
            sys.exit(exit_code)

    ssh.close()
    print('Journal print UI deployed successfully.')


if __name__ == '__main__':
    main()
