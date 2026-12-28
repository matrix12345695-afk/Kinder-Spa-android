import urllib.request

from test_api import PNG


def page(server, path):
    with urllib.request.urlopen(server + path) as r:
        return r.status, r.geturl(), r.read().decode()


def test_specialist_photo_and_page(owner, anon, server):
    _, sp = owner.post('/api/specialists', {'full_name': 'Фото Специалист', 'bio': 'Первый абзац.\nВторой абзац о работе с детьми.'}, expect=200)
    sid = sp['id']
    me = lambda: next(p for p in anon.get('/api/specialists')[1] if p['id'] == sid)
    assert me()['photo_v'] is None
    assert anon.call('GET', f'/api/specialists/{sid}/photo')[0] == 404

    owner.call('PUT', f'/api/specialists/{sid}/photo', {'content_type': 'image/png', 'data': PNG}, expect=200)
    assert owner.call('PUT', f'/api/specialists/{sid}/photo', {'content_type': 'image/gif', 'data': PNG})[1]['error'] == 'unsupported_image'
    assert anon.call('PUT', f'/api/specialists/{sid}/photo', {'content_type': 'image/png', 'data': PNG})[0] == 401
    v = me()['photo_v']
    status, body, headers = anon.call('GET', f'/api/specialists/{sid}/photo?v={v}', raw=True)
    assert status == 200 and headers['content-type'] == 'image/png' and body.startswith(b'\x89PNG')

    _, _, home = page(server, '/?lang=ru')
    assert f'href="/specialist/{sid}?lang=ru"' in home and f'/api/specialists/{sid}/photo?v={v}' in home and 'Подробнее' in home
    _, _, card = page(server, f'/specialist/{sid}?lang=ru')
    assert '<h1>Фото Специалист</h1>' in card and '<p>Первый абзац.</p><p>Второй абзац о работе с детьми.</p>' in card
    assert f'href="/specialist/{sid}?lang=uz"' in card
    _, _, card_uz = page(server, f'/specialist/{sid}?lang=uz')
    assert 'Batafsil' not in card_uz and '<html lang="uz">' in card_uz

    owner.call('DELETE', f'/api/specialists/{sid}/photo', expect=200)
    assert me()['photo_v'] is None
    owner.call('PATCH', f'/api/specialists/{sid}', {'active': False}, expect=200)
    _, url, _ = page(server, f'/specialist/{sid}?lang=ru')
    assert url.endswith('/?lang=ru#team')    # inactive: back to the list
