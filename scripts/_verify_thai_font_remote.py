import os
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('178.128.92.242', username='root', password=os.environ['DEPLOY_PASSWORD'], timeout=30)
cmd = (
    "cd /var/www/accounting_3 && ./venv/bin/python manage.py shell -c "
    "\"from accounting.exports import _thai_font; print(_thai_font())\""
)
stdin, stdout, stderr = ssh.exec_command(cmd, timeout=60)
print(stdout.read().decode())
err = stderr.read().decode()
if err:
    print('ERR', err)
ssh.close()
