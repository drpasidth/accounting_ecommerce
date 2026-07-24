from django.apps import AppConfig
 
 
class AccountingConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounting'

    def ready(self):
        # Patch broken openssl_md5(usedforsecurity=...) before reportlab/pypdf use it.
        try:
            from accounting.exports import _ensure_hashlib_md5_compat
            _ensure_hashlib_md5_compat()
        except Exception:
            pass
        import accounting.signals
