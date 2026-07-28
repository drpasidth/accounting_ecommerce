from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0105_ecommerce_setting_page_builder'),
    ]

    operations = [
        migrations.AddField(
            model_name='ecommercesetting',
            name='hero_title_font',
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
            name='hero_title_color',
            field=models.CharField(blank=True, default='#ffffff', max_length=20),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='hero_title_size',
            field=models.PositiveIntegerField(default=64, help_text='ขนาดตัวอักษร (px)'),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='hero_subtitle_font',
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
                default='Inter',
                max_length=80,
            ),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='hero_subtitle_color',
            field=models.CharField(blank=True, default='#efefef', max_length=20),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name='hero_subtitle_size',
            field=models.PositiveIntegerField(default=15, help_text='ขนาดตัวอักษร (px)'),
        ),
    ]
