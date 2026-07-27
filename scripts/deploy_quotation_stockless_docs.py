import paramiko
from pathlib import Path

host = '178.128.92.242'
user = 'root'
password = 'pS@0922648640Sp'
remote_root = '/var/www/accounting_3'
local_root = Path(r'E:/accounting_2')

files = [
    'manual_accounting.html',
    'accounting/views.py',
    'templates/accounting/quotation_print.html',
    'templates/accounting/_quotation_print_copy.html',
    'templates/accounting/quotations.html',
    'templates/accounting/quotation_edit.html',
]

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(host, username=user, password=password, timeout=30)
sftp = ssh.open_sftp()

for rel in files:
    local = local_root / rel
    remote = f'{remote_root}/{rel.replace(chr(92), "/")}'
    print(f'upload {rel} ({local.stat().st_size} bytes)')
    sftp.put(str(local), remote)

stdin, stdout, stderr = ssh.exec_command(
    f"grep -n '6.1.1\\|show_amounts\\|ไม่แสดงจำนวนเงิน' "
    f"{remote_root}/manual_accounting.html "
    f"{remote_root}/accounting/views.py "
    f"{remote_root}/templates/accounting/_quotation_print_copy.html "
    f"| head -n 20"
)
print(stdout.read().decode('utf-8', 'replace'))
print(stderr.read().decode('utf-8', 'replace'))

stdin, stdout, stderr = ssh.exec_command(
    'systemctl restart gunicorn-accounting_3.service && systemctl is-active gunicorn-accounting_3.service'
)
print('service:', stdout.read().decode().strip(), stderr.read().decode().strip())

sftp.close()
ssh.close()
print('done')
