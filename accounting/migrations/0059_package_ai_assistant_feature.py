from django.db import migrations


def add_ai_assistant_to_packages(apps, schema_editor):
    Package = apps.get_model('accounting', 'Package')
    highlight = 'AI Assistant'
    for code in ('business', 'enterprise'):
        pkg = Package.objects.filter(code=code).first()
        if pkg is None:
            continue
        keys = list(pkg.feature_keys or [])
        if 'ai_assistant' not in keys:
            keys.append('ai_assistant')
            pkg.feature_keys = keys
        highlights = list(pkg.highlight_features or [])
        if highlight not in highlights:
            highlights.append(highlight)
            pkg.highlight_features = highlights
        pkg.save(update_fields=['feature_keys', 'highlight_features', 'updated_at'])


def remove_ai_assistant_from_packages(apps, schema_editor):
    Package = apps.get_model('accounting', 'Package')
    for pkg in Package.objects.all():
        keys = [k for k in (pkg.feature_keys or []) if k != 'ai_assistant']
        highlights = [h for h in (pkg.highlight_features or []) if h != 'AI Assistant']
        changed = keys != list(pkg.feature_keys or []) or highlights != list(pkg.highlight_features or [])
        if changed:
            pkg.feature_keys = keys
            pkg.highlight_features = highlights
            pkg.save(update_fields=['feature_keys', 'highlight_features', 'updated_at'])


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0058_onboarding_profile_fields'),
    ]

    operations = [
        migrations.RunPython(add_ai_assistant_to_packages, remove_ai_assistant_from_packages),
    ]
