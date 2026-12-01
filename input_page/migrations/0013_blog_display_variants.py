from django.db import migrations, models


def build_existing(apps, schema_editor):
    """既存のブログ投稿に幅別の縮小版を作る。"""
    from django.core.files.storage import default_storage
    from input_page.image_utils import save_width_variants
    Blog = apps.get_model('input_page', 'Blog')
    for post in Blog.objects.all():
        if not post.image or post.display_variants:
            continue
        try:
            post.display_variants = save_width_variants(post.image, default_storage)
        except Exception:
            continue
        post.save(update_fields=['display_variants'])


class Migration(migrations.Migration):

    dependencies = [
        ('input_page', '0012_blog_display_small'),
    ]

    operations = [
        migrations.AddField(
            model_name='blog',
            name='display_variants',
            field=models.JSONField(blank=True, default=dict, editable=False, verbose_name='表示用画像(幅別)'),
        ),
        migrations.RunPython(build_existing, migrations.RunPython.noop),
    ]
