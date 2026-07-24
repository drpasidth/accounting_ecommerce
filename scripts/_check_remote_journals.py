import os
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('178.128.92.242', username='root', password=os.environ['DEPLOY_PASSWORD'], timeout=30)

checks = [
    'grep -c "export_journal_entry_pdf" /var/www/accounting_3/accounting/urls.py || echo 0',
    'grep -c "export_journal_entry_pdf" /var/www/accounting_3/accounting/views.py || echo 0',
    'grep -c "export_journal_entry_pdf" /var/www/accounting_3/accounting/exports.py || echo 0',
    'grep -c "journal-export-actions" /var/www/accounting_3/templates/accounting/journals.html || echo 0',
    'grep -c "export_selected_journals_pdf" /var/www/accounting_3/templates/accounting/journals.html || echo 0',
    'wc -l /var/www/accounting_3/templates/accounting/journals.html',
    'wc -l /var/www/accounting_3/accounting/views.py',
    'wc -l /var/www/accounting_3/accounting/exports.py',
]
for cmd in checks:
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=30)
    print(f'{cmd}\n  -> {stdout.read().decode().strip()}')
ssh.close()
