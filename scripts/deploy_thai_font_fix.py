#!/usr/bin/env python3
"""Deploy Thai PDF font fix (exports.py) to accounting_3 cloud server."""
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
    'accounting/exports.py',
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
        f'test -f /usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf && echo "Noto Thai font: OK" || echo "Noto Thai font: MISSING"',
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
    print('Thai font fix deployed successfully.')


if __name__ == '__main__':
    main()
