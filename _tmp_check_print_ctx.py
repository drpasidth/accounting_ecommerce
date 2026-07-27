import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('178.128.92.242', username='root', password='pS@0922648640Sp', timeout=30)
cmd = r'''
sed -n '8405,8450p' /var/www/accounting_3/accounting/views.py
echo '---'
grep -n "for item in items\|item.line_no\|show_qty" /var/www/accounting_3/templates/accounting/_invoice_print_copy.html | head -20
'''
stdin, stdout, stderr = ssh.exec_command(cmd)
print(stdout.read().decode())
print(stderr.read().decode())
ssh.close()
