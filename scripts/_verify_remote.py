import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from accounting.exports import export_electricity_bill_pdf, export_electricity_bills_pdf
from accounting.views import electricity_bill_view, sales_view, export_electricity_bill_pdf_view
print('imports_ok')
print('django', django.VERSION)
