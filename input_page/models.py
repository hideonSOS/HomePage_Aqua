from django.db import models
from django.utils import timezone

class Schedule(models.Model):
    day = models.DateField()
    title = models.CharField(max_length=30, blank=True, default='')
    time = models.CharField(max_length=30, blank=True, default='')
    seminar = models.BooleanField(default=False)
    artist1 = models.CharField(max_length=50, null=True, blank=True)
    artist2 = models.CharField(max_length=50, null=True, blank=True)
    artist3 = models.CharField(max_length=50, null=True, blank=True)
    artist4 = models.CharField(max_length=50, null=True, blank=True)
    def __str__(self):
        return f"{self.day} - {self.title} - {self.time} - {self.artist1}- {self.artist2}- {self.artist3}- {self.artist4}"





class SlideImage(models.Model):
    
    # 画像ファイルの実体は 'media/slides/' フォルダに保存されます
    image = models.ImageField("スライド画像", upload_to='slides/')
    
    # 表示順を制御するためのフィールド
    order = models.IntegerField("表示順", default=0, help_text="小さい数字ほど先に表示されます")

    class Meta:
        ordering = ['order'] # デフォルトで order 順に並ぶように設定

    def __str__(self):
        return f"スライド画像 {self.id}"

class AccessLog(models.Model):
    page = models.CharField(max_length=255)
    accessed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "アクセスログ"


class YouTubeLive(models.Model):
    video_id   = models.CharField("YouTube Video ID", max_length=20,
                                  help_text="youtu.be/XXXXX の XXXXX 部分")
    label      = models.CharField("ラベル（管理用メモ）", max_length=100, blank=True)
    is_active  = models.BooleanField("表示する", default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "YouTube ライブ"
        verbose_name_plural = "YouTube ライブ一覧"

    def __str__(self):
        return f"{self.label or self.video_id} ({'表示中' if self.is_active else '非表示'})"


class Blog(models.Model):
     # 画像フィールド：upload_toで保存先フォルダを指定
    image = models.ImageField(upload_to='blog_photos/', verbose_name="投稿画像")
    # 表示用の縮小版（保存時に自動生成。元画像はそのまま）
    display_image = models.ImageField(upload_to='blog_photos/display/', blank=True, editable=False, verbose_name="表示用画像")
    display_small = models.ImageField(upload_to='blog_photos/display/', blank=True, editable=False, verbose_name="表示用画像(小)")
    # srcset 用の幅バリエーション {"400": "blog_photos/display/xxx_400w.jpg", ...}
    display_variants = models.JSONField(default=dict, blank=True, editable=False, verbose_name="表示用画像(幅別)")
    
    # 日付フィールド：デフォルトで現在の投稿時刻が入る
    post_date = models.DateField(default=timezone.now, verbose_name="投稿日")
    
    # 説明文フィールド
    description = models.TextField(max_length=500, verbose_name="説明文")
    
    # 管理画面で見やすくするための設定
    def __str__(self):
        return f"{self.post_date} の投稿"

    @property
    def display_url(self):
        """表示用画像があればそのURL、なければ元画像のURL。"""
        if self.display_image:
            return self.display_image.url
        return self.image.url if self.image else ''

    @property
    def display_srcset(self):
        """<img srcset> 用。幅別の縮小版をブラウザに選ばせる。"""
        from django.core.files.storage import default_storage
        if self.display_variants:
            items = sorted(self.display_variants.items(), key=lambda kv: int(kv[0]))
            return ", ".join(f"{default_storage.url(name)} {w}w" for w, name in items)
        parts = []
        if self.display_small:
            parts.append(f"{self.display_small.url} {self.display_small.width}w")
        if self.display_image:
            parts.append(f"{self.display_image.url} {self.display_image.width}w")
        return ", ".join(parts)

    def save(self, *args, **kwargs):
        # 新規投稿 or 画像差し替えのときだけ表示用画像を作り直す
        image_changed = True
        if self.pk:
            old = Blog.objects.filter(pk=self.pk).only('image').first()
            image_changed = (old is None) or (old.image.name != self.image.name)
        if self.image and (image_changed or not self.display_image or not self.display_small or not self.display_variants):
            from .image_utils import build_display_image, SMALL_MAX_SIDE
            try:
                for field, size, suffix in ((self.display_image, None, 'display'),
                                            (self.display_small, SMALL_MAX_SIDE, 'small')):
                    if size:
                        name, content = build_display_image(self.image, max_side=size, suffix=suffix)
                    else:
                        name, content = build_display_image(self.image)
                    if field:
                        field.delete(save=False)
                    field.save(name, content, save=False)
                from django.core.files.storage import default_storage
                from .image_utils import save_width_variants, delete_width_variants
                delete_width_variants(self.display_variants, default_storage)
                self.display_variants = save_width_variants(self.image, default_storage)
            except Exception:
                # 生成に失敗しても投稿自体は保存する（元画像で表示される）
                pass
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "ブログ投稿"
        verbose_name_plural = "ブログ投稿一覧"
        ordering = ['-id']  # 新しい投稿が上にくるように設定

# ── 初心者コーナー 動画 ─────────────────────────────────────────
import re as _re

_YT_ID_RE = _re.compile(r'(?:youtu\.be/|[?&]v=|/embed/|/shorts/|/live/)([A-Za-z0-9_-]{11})')
_KANJI = ['〇', '一', '二', '三', '四', '五', '六', '七', '八', '九']


def extract_youtube_id(value):
    """YouTubeのURLまたはIDから11桁のVideo IDを取り出す。取れなければ空文字。"""
    value = (value or '').strip()
    if _re.fullmatch(r'[A-Za-z0-9_-]{11}', value):
        return value
    m = _YT_ID_RE.search(value)
    return m.group(1) if m else ''


def kanji_number(n):
    """1→一, 10→十, 12→十二, 20→二十 （99まで）"""
    if n < 10:
        return _KANJI[n]
    tens, ones = divmod(n, 10)
    return ('' if tens == 1 else _KANJI[tens]) + '十' + ('' if ones == 0 else _KANJI[ones])


class BeginnerVideo(models.Model):
    title       = models.CharField("タイトル", max_length=60,
                                   help_text="「その一・」は自動で付きます")
    description = models.TextField("説明文", blank=True)
    video_id    = models.CharField("YouTube Video ID", max_length=20)
    order       = models.PositiveIntegerField("表示順", default=0,
                                              help_text="小さい順に上から表示")
    is_active   = models.BooleanField("表示する", default=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "初心者コーナー動画"
        verbose_name_plural = "初心者コーナー動画一覧"
        ordering = ['order', 'id']

    def __str__(self):
        return self.title
