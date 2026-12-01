from django.db import migrations, models


def build_existing(apps, schema_editor):
    """既存のブログ投稿に表示用画像（大・小）を作る。"""
    from input_page.image_utils import build_display_image, SMALL_MAX_SIDE
    Blog = apps.get_model('input_page', 'Blog')
    for post in Blog.objects.all():
        if not post.image:
            continue
        try:
            fields = []
            if not post.display_image:
                name, content = build_display_image(post.image)
                post.display_image.save(name, content, save=False)
                fields.append('display_image')
            if not post.display_small:
                name, content = build_display_image(post.image, max_side=SMALL_MAX_SIDE, suffix='small')
                post.display_small.save(name, content, save=False)
                fields.append('display_small')
        except Exception:
            continue
        if fields:
            post.save(update_fields=fields)


class Migration(migrations.Migration):

    dependencies = [
        ('input_page', '0011_blog_display_image'),
    ]

    operations = [
        migrations.AddField(
            model_name='blog',
            name='display_small',
            field=models.ImageField(blank=True, editable=False, upload_to='blog_photos/display/', verbose_name='表示用画像(小)'),
        ),
        migrations.RunPython(build_existing, migrations.RunPython.noop),
    ]
