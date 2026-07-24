from django.db import migrations, models


DEFAULT_TUTORIALS = [
    {
        'title': 'ขายเชื่อ → รับเงิน',
        'content': '''ตัวอย่าง: ขายเชื่อ 10,000 + VAT 7% = 10,700

1) ตอนขายเชื่อ
Dr ลูกหนี้การค้า 10,700
    Cr รายได้จากการขาย 10,000
    Cr ภาษีขายรอนำส่ง 700

2) ตอนรับเงิน
Dr เงินสด/ธนาคาร 10,700
    Cr ลูกหนี้การค้า 10,700

บัญชีที่ใช้บ่อย:
1200/1201 ลูกหนี้การค้า
4001 รายได้จากการขาย
2201 ภาษีมูลค่าเพิ่มขายรอนำส่ง
1101/1102 เงินสดหรือธนาคาร''',
        'sort_order': 10,
    },
    {
        'title': 'ซื้อเชื่อ → จ่ายเงิน',
        'content': '''ตัวอย่าง: ซื้อเชื่อ 5,000 + VAT 7% = 5,350

1) ตอนซื้อเชื่อ
Dr สินค้าคงเหลือ/ค่าใช้จ่าย 5,000
Dr ภาษีซื้อรอเครดิต 350
    Cr เจ้าหนี้การค้า 5,350

2) ตอนจ่ายเงิน
Dr เจ้าหนี้การค้า 5,350
    Cr เงินสด/ธนาคาร 5,350

บัญชีที่ใช้บ่อย:
1300/1301 สินค้าคงเหลือ
600x ค่าใช้จ่าย
1401 ภาษีมูลค่าเพิ่มซื้อรอเครดิต
2101 เจ้าหนี้การค้า
1101/1102 เงินสดหรือธนาคาร''',
        'sort_order': 20,
    },
    {
        'title': 'จ่ายค่าจ้างทำของ → หักภาษี ณ ที่จ่าย',
        'content': '''ตัวอย่าง: ค่าจ้างทำของ 10,000 + VAT 700 หัก ณ ที่จ่าย 3% = 300
จ่ายเงินจริง = 10,700 - 300 = 10,400

ตอนจ่ายทันที
Dr ค่าจ้างทำของ/ค่าบริการ 10,000
Dr ภาษีซื้อรอเครดิต 700
    Cr เงินสด/ธนาคาร 10,400
    Cr ภาษีหัก ณ ที่จ่ายรอนำส่ง 300

ตอนนำส่งภาษีหัก ณ ที่จ่าย
Dr ภาษีหัก ณ ที่จ่ายรอนำส่ง 300
    Cr เงินสด/ธนาคาร 300

บัญชีที่ใช้บ่อย:
600x ค่าจ้างทำของ/ค่าบริการ
1401 ภาษีมูลค่าเพิ่มซื้อรอเครดิต
2202 ภาษีหัก ณ ที่จ่ายรอนำส่ง
1101/1102 เงินสดหรือธนาคาร''',
        'sort_order': 30,
    },
    {
        'title': 'รับจ้างทำของ → ถูกหักภาษี ณ ที่จ่าย',
        'content': '''ตัวอย่าง: รายได้ค่าจ้างทำของ 10,000 + VAT 700 ถูกหัก ณ ที่จ่าย 3% = 300
ได้รับเงินจริง = 10,700 - 300 = 10,400

1) ตอนออกบิล/ใบแจ้งหนี้
Dr ลูกหนี้การค้า 10,700
    Cr รายได้ค่าบริการ/รับจ้างทำของ 10,000
    Cr ภาษีขายรอนำส่ง 700

2) ตอนรับเงินโดยถูกหักภาษี ณ ที่จ่าย
Dr เงินสด/ธนาคาร 10,400
Dr ภาษีถูกหัก ณ ที่จ่ายรอเครดิต 300
    Cr ลูกหนี้การค้า 10,700

บัญชีที่ใช้บ่อย:
1200/1201 ลูกหนี้การค้า
400x รายได้ค่าบริการ/รับจ้างทำของ
2201 ภาษีมูลค่าเพิ่มขายรอนำส่ง
1402 ภาษีหัก ณ ที่จ่ายรอเครดิต
1101/1102 เงินสดหรือธนาคาร''',
        'sort_order': 40,
    },
]


def seed_quick_tutorials(apps, schema_editor):
    QuickTutorial = apps.get_model('accounting', 'QuickTutorial')
    for tutorial in DEFAULT_TUTORIALS:
        QuickTutorial.objects.get_or_create(
            title=tutorial['title'],
            defaults={
                'content': tutorial['content'],
                'sort_order': tutorial['sort_order'],
                'is_active': True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0038_appversion'),
    ]

    operations = [
        migrations.CreateModel(
            name='QuickTutorial',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=255)),
                ('content', models.TextField()),
                ('sort_order', models.PositiveIntegerField(default=0)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ['sort_order', 'id'],
            },
        ),
        migrations.RunPython(seed_quick_tutorials, migrations.RunPython.noop),
    ]
