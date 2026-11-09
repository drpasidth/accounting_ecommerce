#!/usr/bin/env python3
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from accounting.models import AIChatSetting, AppSetting

app = AppSetting.get_singleton()
print('AppSetting ai_ocr:', (app.ai_ocr_webhook_url or '')[:120])
print('AppSetting ai_chat:', (getattr(app, 'ai_chat_webhook_url', '') or '')[:120])
for s in AIChatSetting.objects.all():
    print('AIChatSetting', s.name, 'enabled', s.is_enabled, 'webhook', (s.webhook_url or '')[:120])
print('AIChatSetting count', AIChatSetting.objects.count())
