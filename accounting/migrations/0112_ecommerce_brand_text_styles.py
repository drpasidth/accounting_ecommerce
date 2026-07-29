from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0111_onlineorder_payment_slip'),
    ]

    operations = [
        migrations.AddField(
            model_name='ecommercesetting',
            name='brand_font',
            field=models.CharField(
                blank=True,
                choices=[
                    ('Cormorant Garamond', 'Cormorant Garamond'),
                    ('Playfair Display', 'Playfair Display'),
                    ('Inter', 'Inter'),
                    ('Montserrat', 'Montserrat'),
                    ('Lora', 'Lora'),
                    ('Roboto Slab', 'Roboto Slab'),
                    ('Prompt', 'Prompt (ไทย)'),
                    ('Kanit', 'Kanit (ไทย)'),
                    ('Sarabun', 'Sarabun (ไทย)'),
                    ('Noto Sans Thai', 'Noto Sans Thai'),
                ],
                default='Cormorant Garamond',
                max_length=80,
            ),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='brand_color',
            field=models.CharField(blank=True, default='#151515', max_length=20),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='brand_size',
            field=models.PositiveIntegerField(default=28, help_text='ขนาดตัวอักษรชื่อแบรนด์ (px)'),
        ),
    ]
