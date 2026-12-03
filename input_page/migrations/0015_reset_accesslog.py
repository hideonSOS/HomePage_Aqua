import csv
from datetime import datetime

from django.conf import settings
from django.db import migrations


def reset_accesslog(apps, schema_editor):
    """閲覧数を0にリセットする（削除前にCSVへ退避）。"""
    AccessLog = apps.get_model('input_page', 'AccessLog')
    if not AccessLog.objects.exists():
        return
    path = settings.BASE_DIR / f"accesslog_backup_{datetime.now():%Y%m%d_%H%M%S}.csv"
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['id', 'page', 'accessed_at'])
        for row in AccessLog.objects.order_by('id').values_list('id', 'page', 'accessed_at').iterator():
            w.writerow(row)
    AccessLog.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('input_page', '0014_beginnervideo'),
    ]

    operations = [
        migrations.RunPython(reset_accesslog, migrations.RunPython.noop),
    ]
