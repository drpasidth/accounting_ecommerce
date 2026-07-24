from django.db import migrations


def backfill_package_permissions(apps, schema_editor):
    Tenant = apps.get_model('accounting', 'Tenant')
    UserFeaturePermission = apps.get_model('accounting', 'UserFeaturePermission')

    for tenant in Tenant.objects.select_related('package').prefetch_related('user_profiles__user'):
        if not tenant.package_id:
            continue
        allowed = set(tenant.package.feature_keys or [])
        allowed.add('dashboard')
        for profile in tenant.user_profiles.all():
            if profile.role == 'tenant_admin':
                continue
            rows = list(UserFeaturePermission.objects.filter(tenant=tenant, user_id=profile.user_id))
            has_view = any(row.can_view for row in rows if row.feature_key in allowed)
            if rows and has_view:
                missing = [key for key in allowed if key not in {row.feature_key for row in rows}]
                if missing:
                    UserFeaturePermission.objects.bulk_create([
                        UserFeaturePermission(
                            tenant=tenant,
                            user_id=profile.user_id,
                            feature_key=key,
                            can_view=True,
                            can_create=True,
                            can_update=True,
                            can_delete=True,
                        )
                        for key in missing
                    ])
                continue
            UserFeaturePermission.objects.filter(tenant=tenant, user_id=profile.user_id).delete()
            UserFeaturePermission.objects.bulk_create([
                UserFeaturePermission(
                    tenant=tenant,
                    user_id=profile.user_id,
                    feature_key=key,
                    can_view=True,
                    can_create=True,
                    can_update=True,
                    can_delete=True,
                )
                for key in allowed
            ])


class Migration(migrations.Migration):

    dependencies = [
        ('accounting', '0062_journal_attachment'),
    ]

    operations = [
        migrations.RunPython(backfill_package_permissions, migrations.RunPython.noop),
    ]
