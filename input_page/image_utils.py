"""ブログ画像の表示用縮小版を作るユーティリティ。

スマホ写真(4032x3024など)をそのまま小さな枠に表示すると、ブラウザの簡易縮小で
ノイズが粒子状に見えるため、サーバー側で高品質(LANCZOS)に縮小した版を用意する。
元画像はそのまま残す。
"""
import io
import os

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

DISPLAY_MAX_SIDE = 1600   # 長辺の最大px（表示枠370px × 高解像度スマホ3〜4倍を想定）
JPEG_QUALITY = 88


def build_display_image(src_file):
    """ImageFieldFile を受け取り、表示用JPEGの (ファイル名, ContentFile) を返す。"""
    src_file.open('rb')
    try:
        with Image.open(src_file) as im:
            im = ImageOps.exif_transpose(im)          # スマホの回転情報を反映
            if im.mode not in ('RGB', 'L'):
                im = im.convert('RGB')
            im.thumbnail((DISPLAY_MAX_SIDE, DISPLAY_MAX_SIDE), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format='JPEG', quality=JPEG_QUALITY, optimize=True, progressive=True)
    finally:
        src_file.close()
    base = os.path.splitext(os.path.basename(src_file.name))[0]
    return f'{base}_display.jpg', ContentFile(buf.getvalue())
