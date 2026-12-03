"""ブログ画像の表示用縮小版を作るユーティリティ。

スマホ写真(4032x3024など)をそのまま小さな枠に表示すると、ブラウザの簡易縮小で
ノイズが粒子状に見えるため、サーバー側で高品質(LANCZOS)に縮小した版を用意する。
元画像はそのまま残す。
"""
import io
import os

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

DISPLAY_MAX_SIDE = 1600   # 高精細スマホ向け（表示枠370px × 3〜4倍）
SMALL_MAX_SIDE = 800      # PC・通常画面向け（表示枠370px × 約2倍）
JPEG_QUALITY = 88


def _load_image(src_file):
    """元画像を読み込んでPIL画像を返す。
    アップロード直後(未保存)のファイルは閉じずに先頭へ戻す。
    ※閉じると、その後Djangoが元画像を保存するときに
      "I/O operation on closed file" になるため。"""
    was_closed = getattr(src_file, 'closed', True)
    src_file.open('rb')
    try:
        src_file.seek(0)
        with Image.open(src_file) as im:
            im = ImageOps.exif_transpose(im)
            if im.mode not in ('RGB', 'L'):
                im = im.convert('RGB')
            im.load()
            img = im.copy()
    finally:
        if was_closed:
            src_file.close()
        else:
            src_file.seek(0)
    return img


def build_display_image(src_file, max_side=DISPLAY_MAX_SIDE, suffix='display'):
    """ImageFieldFile を受け取り、表示用JPEGの (ファイル名, ContentFile) を返す。"""
    im = _load_image(src_file)                       # スマホの回転情報も反映
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format='JPEG', quality=JPEG_QUALITY, optimize=True, progressive=True)
    base = os.path.splitext(os.path.basename(src_file.name))[0]
    return f'{base}_{suffix}.jpg', ContentFile(buf.getvalue())


# srcset 用の幅バリエーション（ブラウザが画面にほぼ等倍のものを選べるように）
VARIANT_WIDTHS = (400, 600, 800, 1200, 1600)


def build_width_variants(src_file, widths=VARIANT_WIDTHS):
    """元画像から幅ごとの縮小JPEGを作る。[(実幅, ファイル名, ContentFile), ...] を返す。
    元画像より大きい幅は作らない（拡大しない）。"""
    base_img = _load_image(src_file)
    base = os.path.splitext(os.path.basename(src_file.name))[0]
    ow, oh = base_img.size
    results = []
    for w in widths:
        if w >= ow:
            continue
        h = round(oh * w / ow)
        resized = base_img.resize((w, h), Image.LANCZOS)
        buf = io.BytesIO()
        resized.save(buf, format='JPEG', quality=JPEG_QUALITY, optimize=True, progressive=True)
        results.append((w, f'{base}_{w}w.jpg', ContentFile(buf.getvalue())))
    return results


def save_width_variants(src_file, storage, upload_dir='blog_photos/display/'):
    """幅バリエーションを保存し、{幅(str): 保存名} を返す。"""
    saved = {}
    for w, name, content in build_width_variants(src_file):
        saved[str(w)] = storage.save(upload_dir + name, content)
    return saved


def delete_width_variants(variants, storage):
    for name in (variants or {}).values():
        try:
            storage.delete(name)
        except Exception:
            pass
