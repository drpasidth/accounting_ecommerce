from django.db import migrations, models

TEXT_ALIGN_CHOICES = [
    ('left', 'ซ้าย'),
    ('center', 'กลาง'),
    ('right', 'ขวา'),
]
VERTICAL_ALIGN_CHOICES = [
    ('top', 'บน'),
    ('center', 'กลาง'),
    ('bottom', 'ล่าง'),
]


def banner_align_fields(idx):
    return [
        migrations.AddField(
            model_name='ecommercesetting',
            name=f'banner_{idx}_title_align',
            field=models.CharField(
                blank=True,
                choices=TEXT_ALIGN_CHOICES,
                default='center',
                max_length=10,
            ),
        ),
        migrations.AddField(
            model_name='ecommercesetting',
            name=f'banner_{idx}_title_valign',
            field=models.CharField(
                blank=True,
                choices=VERTICAL_ALIGN_CHOICES,
                default='center',
                max_length=10,
            ),
        ),
    ]


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0107_ecommerce_banner_text_styles'),
    ]

    operations = [
        *banner_align_fields(1),
        *banner_align_fields(2),
        *banner_align_fields(3),
        *banner_align_fields(4),
    ]
