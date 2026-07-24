from django.db import migrations, models
import django.db.models.deletion

from accounting.permissions import DEFAULT_PACKAGE_FEATURES, FEATURE_KEYS


def seed_packages(apps, schema_editor):
    Package = apps.get_model('accounting', 'Package')
    seeds = [
        {
            'code': 'starter',
            'name': 'Starter',
            'tagline': 'เริ่มต้น',
            'description': 'เหมาะกับธุรกิจเริ่มต้นและฟรีแลนซ์ ทดลองใช้ฟรี 3 เดือน',
            'price_label': 'ฟรี 3 เดือน',
            'price_note': 'หมดอายุหลังครบ 90 วัน',
            'trial_days': 90,
            'is_featured': False,
            'sort_order': 1,
            'highlight_features': [
                'ออกเอกสารขาย/ซื้อพื้นฐาน',
                'ผังบัญชีและสมุดรายวัน',
                'งบการเงินพื้นฐาน',
                'ทดลองใช้ฟรี 3 เดือน',
            ],
            'feature_keys': DEFAULT_PACKAGE_FEATURES['starter'],
        },
        {
            'code': 'business',
            'name': 'Business',
            'tagline': 'แนะนำ',
            'description': 'ครบทั้งขาย ซื้อ สต็อก บัญชี ภาษี และเงินเดือน',
            'price_label': 'Business',
            'price_note': 'เหมาะกับธุรกิจที่ดำเนินงานเต็มรูปแบบ',
            'trial_days': 0,
            'is_featured': True,
            'sort_order': 2,
            'highlight_features': [
                'ทุกฟังก์ชันใน Starter',
                'สต็อก ภาษี และหัก ณ ที่จ่าย',
                'เงินเดือนและประกันสังคม',
                'วิเคราะห์ธุรกิจแบบเรียลไทม์',
            ],
            'feature_keys': DEFAULT_PACKAGE_FEATURES['business'],
        },
        {
            'code': 'enterprise',
            'name': 'Enterprise',
            'tagline': 'องค์กร',
            'description': 'ครบทุกฟีเจอร์ รวมต้นทุนการผลิตและการควบคุมสิทธิ์ขั้นสูง',
            'price_label': 'Enterprise',
            'price_note': 'กำหนดเองตามองค์กร',
            'trial_days': 0,
            'is_featured': False,
            'sort_order': 3,
            'highlight_features': [
                'ทุกฟังก์ชันใน Business',
                'ต้นทุนการผลิต (Job Costing)',
                'ควบคุมสิทธิ์รายฟีเจอร์',
                'เหมาะกับองค์กรหลายแผนก',
            ],
            'feature_keys': sorted(FEATURE_KEYS),
        },
    ]
    for data in seeds:
        Package.objects.update_or_create(code=data['code'], defaults=data)


def unseed_packages(apps, schema_editor):
    Package = apps.get_model('accounting', 'Package')
    Package.objects.filter(code__in=['starter', 'business', 'enterprise']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0054_app_setting'),
    ]

    operations = [
        migrations.CreateModel(
            name='Package',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(choices=[('starter', 'Starter'), ('business', 'Business'), ('enterprise', 'Enterprise')], max_length=30, unique=True, verbose_name='รหัสแพ็กเกจ')),
                ('name', models.CharField(max_length=100, verbose_name='ชื่อแพ็กเกจ')),
                ('tagline', models.CharField(blank=True, default='', max_length=255, verbose_name='คำโปรย')),
                ('description', models.TextField(blank=True, default='', verbose_name='รายละเอียด')),
                ('price_label', models.CharField(blank=True, default='', max_length=100, verbose_name='ป้ายราคา')),
                ('price_note', models.CharField(blank=True, default='', max_length=255, verbose_name='หมายเหตุราคา')),
                ('trial_days', models.PositiveIntegerField(default=0, verbose_name='ทดลองใช้ (วัน)')),
                ('is_featured', models.BooleanField(default=False, verbose_name='แนะนำ')),
                ('is_active', models.BooleanField(default=True, verbose_name='แสดงบนหน้าเว็บ')),
                ('sort_order', models.PositiveIntegerField(default=0, verbose_name='ลำดับ')),
                ('highlight_features', models.JSONField(blank=True, default=list, verbose_name='จุดเด่นหน้าเว็บ')),
                ('feature_keys', models.JSONField(blank=True, default=list, verbose_name='ฟีเจอร์ในแพ็กเกจ')),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'แพ็กเกจ',
                'verbose_name_plural': 'แพ็กเกจ',
                'ordering': ['sort_order', 'id'],
            },
        ),
        migrations.AddField(
            model_name='tenant',
            name='package',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='tenants', to='accounting.package', verbose_name='แพ็กเกจ'),
        ),
        migrations.AddField(
            model_name='tenant',
            name='package_started_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='เริ่มแพ็กเกจ'),
        ),
        migrations.AddField(
            model_name='tenant',
            name='trial_ends_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='สิ้นสุดทดลองใช้'),
        ),
        migrations.RunPython(seed_packages, unseed_packages),
    ]
