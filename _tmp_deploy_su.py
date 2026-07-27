import paramiko
from pathlib import Path

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('178.128.92.242', username='root', password='pS@0922648640Sp', timeout=30)
sftp = ssh.open_sftp()
root = Path(r'E:/accounting_2')
remote = '/var/www/accounting_3'
for rel in ['accounting/views.py', 'templates/accounting/tax_reports.html']:
    sftp.put(str(root / rel), f'{remote}/{rel}')
    print('uploaded', rel)
stdin, stdout, stderr = ssh.exec_command(
    'systemctl restart gunicorn-accounting_3.service; '
    'systemctl is-active gunicorn-accounting_3.service; '
    f'grep -n "_user_can_edit_vat_pdf_layout\\|user.is_superuser" {remote}/accounting/views.py {remote}/templates/accounting/tax_reports.html'
)
print(stdout.read().decode())
print(stderr.read().decode())
sftp.close()
ssh.close()
