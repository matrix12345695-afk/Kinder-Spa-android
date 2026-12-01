import urllib.request
from datetime import date, datetime, timedelta, timezone

from kinder.app import new_year

TZ = timezone(timedelta(hours=5))


def test_new_year_window():
    assert not new_year(date(2026, 11, 30))
    assert new_year(date(2026, 12, 1)) and new_year(date(2026, 12, 31))
    assert new_year(date(2027, 1, 1)) and new_year(date(2027, 1, 14))
    assert not new_year(date(2027, 1, 15)) and not new_year(date(2027, 6, 1))


def test_site_switches_back_on_15_january(server, clock):
    def page():
        with urllib.request.urlopen(server + '/?lang=ru') as r:
            return r.read().decode()
    clock(datetime(2027, 1, 14, 23, 0, tzinfo=TZ))
    html = page()
    assert '<body class="ny">' in html and 'С Новым годом' in html
    clock(datetime(2027, 1, 15, 0, 5, tzinfo=TZ))
    html = page()
    assert '<body>' in html and 'С Новым годом' not in html
