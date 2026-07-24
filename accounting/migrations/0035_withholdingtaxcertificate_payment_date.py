from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0034_merge_20260504_2103'),
    ]

    operations = [
        migrations.AddField(
            model_name='withholdingtaxcertificate',
            name='payment_date',
            field=models.DateField(blank=True, null=True),
        ),
    ]
