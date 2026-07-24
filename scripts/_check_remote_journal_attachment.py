import os
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('178.128.92.242', username='root', password=os.environ['DEPLOY_PASSWORD'], timeout=30)
cmds = [
    'test -f /var/www/accounting_3/accounting/migrations/0062_journal_attachment.py && echo mig_ok || echo mig_missing',
    'cd /var/www/accounting_3 && ./venv/bin/python manage.py shell -c "from accounting.models import JournalAttachment; print(JournalAttachment._meta.db_table)"',
]
for cmd in cmds:
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=60)
    print(stdout.read().decode().strip())
    e = stderr.read().decode().strip()
    if e:
        print('ERR', e)
ssh.close()
