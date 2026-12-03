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


# 同じブラウザが同じページを再度開いても数えない時間（秒）
DEDUP_SECONDS = 180


class AccessLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        cookie_name = None
        # 人がブラウザで開いたページ表示（GET）だけを数える
        if request.method == 'GET' and not is_bot(request):
            category = self._get_category(request.path)
            if category:
                # ページごとの目印Cookie（例: al_seen_3）。3分以内に同じページを
                # 開いた場合は目印が残っているので数えない。
                cookie_name = f"al_seen_{self._category_index(category)}"
                if cookie_name in request.COOKIES:
                    cookie_name = None
                else:
                    AccessLog.objects.create(page=category)

        response = self.get_response(request)

        if cookie_name:
            response.set_cookie(
                cookie_name, '1',
                max_age=DEDUP_SECONDS,
                httponly=True,
                samesite='Lax',
            )
        return response

    @staticmethod
    def _category_index(category):
        if category == 'ホーム':
            return 0
        for i, (_, name) in enumerate(CATEGORY_MAP, start=1):
            if name == category:
                return i
        return 99

    def _get_category(self, path):
        if path == '/':
            return 'ホーム'
        for prefix, name in CATEGORY_MAP:
            if path.startswith(prefix):
                return name
        return None
