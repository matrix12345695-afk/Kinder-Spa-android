import urllib.request

from kinder.site import plural, TEXT
from test_api import PNG


def get(server, path):
    with urllib.request.urlopen(server + path) as r:
        return r.geturl(), r.read().decode()


def test_plural_forms():
    v = TEXT['ru']['visits']
    assert [plural(n, v) for n in (1, 2, 5, 11, 21, 22, 112)] == [
        '1 посещение', '2 посещения', '5 посещений', '11 посещений', '21 посещение', '22 посещения', '112 посещений']
    assert plural(1, TEXT['ru']['days']) == '1 день' and plural(3, TEXT['uz']['days']) == '3 kun'


def test_plan_page_with_photo_and_description(owner, anon, server):
    pool = next(s['id'] for s in owner.get('/api/services')[1] if s['code'] == 'pool')
    _, p = owner.post('/api/plans', {'name': 'Бассейн Страница', 'validity_days': 1, 'price': '120000',
                                     'items': [{'service_id': pool, 'visits': 1}],
                                     'description_ru': 'Для детей от 6 месяцев.\nЗанятие с инструктором.'}, expect=200)
    pid = p['id']
    owner.call('PUT', f'/api/plans/{pid}/photo', {'content_type': 'image/png', 'data': PNG}, expect=200)
    v = next(x for x in anon.get('/api/plans')[1] if x['id'] == pid)['photo_v']
    assert v and anon.call('GET', f'/api/plans/{pid}/photo?v={v}', raw=True)[0] == 200

    _, home = get(server, '/?lang=ru')
    assert f'href="/plan/{pid}?lang=ru"' in home and 'Бассейн, 1 посещение' in home and '1 день' in home
    assert '1 посещений' not in home and '1 дней' not in home
    _, html = get(server, f'/plan/{pid}?lang=ru')
    assert '<h1>Бассейн Страница</h1>' in html and '<p>Для детей от 6 месяцев.</p><p>Занятие с инструктором.</p>' in html
    assert f'/api/plans/{pid}/photo?v={v}' in html and 'Бассейн — 1 посещение' in html
    _, uz = get(server, f'/plan/{pid}?lang=uz')
    assert '1 ta tashrif' in uz and '<p>Для детей от 6 месяцев.</p>' in uz   # falls back to Russian text

    owner.call('PATCH', f'/api/plans/{pid}', {'description_uz': "6 oylikdan boshlab."}, expect=200)
    _, uz = get(server, f'/plan/{pid}?lang=uz')
    assert "<p>6 oylikdan boshlab.</p>" in uz
    owner.call('PATCH', f'/api/plans/{pid}', {'active': False}, expect=200)
    url, _ = get(server, f'/plan/{pid}?lang=ru')
    assert url.endswith('/?lang=ru#prices')
    assert anon.call('GET', f'/api/plans/{pid}/photo?v={v}')[0] == 404


def test_call_button_shows_number_and_instagram_is_clean(owner, server):
    owner.call('PATCH', '/api/settings', {'phone': '+998 91 795 94 94',
                                          'instagram': 'https://www.instagram.com/kinderspa.uz?igsh=MXFiem=='}, expect=200)
    _, home = get(server, '/?lang=ru')
    assert 'href="tel:+998917959494"' in home and '📞 +998 91 795 94 94</a>' in home
    assert 'href="https://www.instagram.com/kinderspa.uz"' in home and '@kinderspa.uz</a>' in home and 'igsh' not in home
