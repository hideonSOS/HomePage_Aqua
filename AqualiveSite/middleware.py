import re

from input_page.models import AccessLog

CATEGORY_MAP = [
    ('/blog/',       'ブログ'),
    ('/gaidline/',   '番組説明'),
    ('/room/',       '住之江ゼミナール'),
    ('/beginner/',   '初心者コーナー'),
    ('/artist/',     '出演者イラスト'),
    ('/history/',    '沿革'),
    ('/top_page/',   'トップページ'),
]
# 開発者ページ（/input_page/）は数えない

# ボット・自動アクセスとみなす User-Agent
BOT_UA_RE = re.compile(
    r'bot|crawl|spider|slurp|archiver|fetch|monitor|preview|scan|'
    r'headless|phantom|python|curl|wget|httpclient|okhttp|go-http|java/|'
    r'libwww|powershell|facebookexternalhit|bingpreview|lighthouse|pagespeed',
    re.IGNORECASE,
)


def is_bot(request):
    ua = request.META.get('HTTP_USER_AGENT', '')
    return (not ua) or bool(BOT_UA_RE.search(ua))


class AccessLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 人がブラウザで開いたページ表示（GET）だけを数える
        if request.method == 'GET' and not is_bot(request):
            category = self._get_category(request.path)
            if category:
                AccessLog.objects.create(page=category)
        return self.get_response(request)

    def _get_category(self, path):
        if path == '/':
            return 'ホーム'
        for prefix, name in CATEGORY_MAP:
            if path.startswith(prefix):
                return name
        return None
