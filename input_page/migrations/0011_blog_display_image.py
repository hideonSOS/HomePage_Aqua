from django.db import migrations, models


def build_existing(apps, schema_editor):
    """既存のブログ投稿にも表示用画像を作る。"""
    from input_page.image_utils import build_display_image
    Blog = apps.get_model('input_page', 'Blog')
    for post in Blog.objects.all():
        if not post.image or post.display_image:
            continue
        try:
            name, content = build_display_image(post.image)
        except Exception:
            continue   # 元ファイルが無い等は元画像表示のまま
        post.display_image.save(name, content, save=False)
        post.save(update_fields=['display_image'])


class Migration(migrations.Migration):

    dependencies = [
        ('input_page', '0010_alter_schedule_time_alter_schedule_title'),
    ]

    operations = [
        migrations.AddField(
            model_name='blog',
            name='display_image',
            field=models.ImageField(blank=True, editable=False, upload_to='blog_photos/display/', verbose_name='表示用画像'),
        ),
        migrations.RunPython(build_existing, migrations.RunPython.noop),
    ]
