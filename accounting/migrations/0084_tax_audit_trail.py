from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('accounting', '0083_appsetting_rd_software_notice'),
    ]

    operations = [
        migrations.CreateModel(
            name='TaxAuditTrail',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('username', models.CharField(blank=True, default='', max_length=150)),
                ('action', models.CharField(
                    choices=[
                        ('create', 'สร้าง'),
                        ('update', 'แก้ไข'),
                        ('adjust', 'รายการปรับปรุง'),
                        ('reverse', 'กลับรายการ'),
                        ('delete_blocked', 'พยายามลบ (ถูกปฏิเสธ)'),
                    ],
                    db_index=True,
                    max_length=20,
                )),
                ('scopes', models.CharField(
                    blank=True,
                    default='',
                    help_text='comma-separated: sales_vat,purchase_vat,wht,gl',
                    max_length=80,
                )),
                ('object_type', models.CharField(db_index=True, max_length=80)),
                ('object_id', models.CharField(blank=True, db_index=True, default='', max_length=80)),
                ('object_label', models.CharField(blank=True, default='', max_length=255)),
                ('summary', models.CharField(max_length=500)),
                ('reason', models.TextField(
                    blank=True,
                    default='',
                    help_text='จำเป็นสำหรับรายการปรับปรุง / กลับรายการ ตามข้อกำหนดกรมสรรพากร',
                    verbose_name='เหตุผลประกอบ',
                )),
                ('before_data', models.JSONField(blank=True, null=True)),
                ('after_data', models.JSONField(blank=True, null=True)),
                ('ip_address', models.CharField(blank=True, default='', max_length=64)),
                ('created_at', models.DateTimeField(auto_now_add=True, db_index=True)),
                ('tenant', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='tax_audit_trails',
                    to='accounting.tenant',
                )),
                ('user', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='tax_audit_trails',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'verbose_name': 'Audit Trail (ภาษี/บัญชี)',
                'verbose_name_plural': 'Audit Trail (ภาษี/บัญชี)',
                'ordering': ['-created_at', '-id'],
            },
        ),
        migrations.AddIndex(
            model_name='taxaudittrail',
            index=models.Index(fields=['tenant', '-created_at'], name='accounting__tenant__taxaud_idx'),
        ),
        migrations.AddIndex(
            model_name='taxaudittrail',
            index=models.Index(fields=['tenant', 'object_type', 'object_id'], name='accounting__tenant__taxobj_idx'),
        ),
        migrations.AddIndex(
            model_name='taxaudittrail',
            index=models.Index(fields=['tenant', 'action', '-created_at'], name='accounting__tenant__taxact_idx'),
        ),
    ]
