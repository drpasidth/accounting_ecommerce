from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0092_quotation_discount_type'),
    ]

    operations = [
        migrations.AddField(
            model_name='companysetting',
            name='logo_height',
            field=models.PositiveSmallIntegerField(
                default=72,
                help_text='ความสูงสูงสุดของโลโก้บนเอกสารพิมพ์ (แนะนำ 40–120)',
                verbose_name='ความสูงโลโก้ (px)',
            ),
        ),
    ]
