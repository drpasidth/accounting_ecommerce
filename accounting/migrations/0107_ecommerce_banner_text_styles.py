from django.db import migrations, models

FONT_CHOICES = [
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
]


def banner_style_fields(idx):
    return [
        migrations.AddField(
            model_name='ecommercesetting',
            name=f'banner_{idx}_title_font',
            field=models.CharField(
                blank=True,
                choices=FONT_CHOICES,
                default='Cormorant Garamond',
                max_length=80,
            ),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name=f'banner_{idx}_title_color',
            field=models.CharField(blank=True, default='#ffffff', max_length=20),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name=f'banner_{idx}_title_size',
            field=models.PositiveIntegerField(default=42),
        ),
    ]


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0106_ecommerce_hero_text_styles'),
    ]

    operations = [
        *banner_style_fields(1),
        *banner_style_fields(2),
        *banner_style_fields(3),
        *banner_style_fields(4),
    ]
