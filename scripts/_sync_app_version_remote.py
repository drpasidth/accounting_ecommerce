from datetime import date
from accounting.models import AppVersion
v = '2.0.1'
notes = 'Minor change in Product Repository in Git Hub'
obj, created = AppVersion.objects.get_or_create(
    version=v,
    defaults={"release_date": date.today(), "notes": notes, "is_current": True},
)
if not created:
    obj.notes = notes or obj.notes
    obj.is_current = True
    obj.save()
AppVersion.objects.exclude(pk=obj.pk).update(is_current=False)
print("synced", obj.version, "created=", created, "current=", obj.is_current)
print("file_version=", open("VERSION", encoding="utf-8").read().strip())
print("all=", list(AppVersion.objects.order_by("-release_date", "-id").values_list("version", "is_current")))
