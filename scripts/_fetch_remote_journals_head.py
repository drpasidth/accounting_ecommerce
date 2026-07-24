import os
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('178.128.92.242', username='root', password=os.environ['DEPLOY_PASSWORD'], timeout=30)
stdin, stdout, stderr = ssh.exec_command('head -n 80 /var/www/accounting_3/templates/accounting/journals.html', timeout=30)
print(stdout.read().decode())
ssh.close()
