from urllib.parse import quote

from test_api import mk_client


def test_clients_import_groups_by_phone_and_is_repeatable(owner):
    old = mk_client(owner, 'Уже есть Родитель', phone='+998 90 555 00 11')
    rows = [
        {'name': ' Долганов  Марк ', 'phone': '+998909990001', 'birth_date': '2020-05-01', 'note': 'Долг в BILLZ: 50 000 сум'},
        {'name': 'Долганова Ева', 'phone': '90 999 00 01'},            # same phone -> same parent
        {'name': 'Новый Ребёнок', 'phone': '+998905550011'},           # matches the existing client
        {'name': 'Без Телефона', 'phone': ''},
        {'name': 'x', 'phone': '+998901111111'},                       # too short -> skipped
    ]
    _, r = owner.post('/api/clients/import', {'rows': rows}, expect=200)
    assert r == {'created': 2, 'updated': 1, 'children_added': 4, 'skipped': 1}

    _, found = owner.get('/api/clients?q=909990001')
    assert len(found) == 1 and found[0]['children'] == 'Долганов Марк, Долганова Ева'
    _, card = owner.get(f'/api/clients/{found[0]["id"]}')
    assert 'Импорт из BILLZ' in card['note'] and 'Долг в BILLZ' in card['note']
    assert card['children'][0]['birth_date'] == '2020-05-01'
    _, card = owner.get(f'/api/clients/{old["id"]}')
    assert [c['full_name'] for c in card['children']][-1] == 'Новый Ребёнок'

    _, again = owner.post('/api/clients/import', {'rows': rows}, expect=200)
    assert again == {'created': 0, 'updated': 0, 'children_added': 0, 'skipped': 1}
    owner.post('/api/clients/import', {'rows': []}, expect=400)


def test_clients_sort(owner):
    a = mk_client(owner, 'Яковлева Сорт', phone='+998 90 000 00 01')
    b = mk_client(owner, 'Абрамова Сорт', phone='+998 90 000 00 02')
    ids = lambda sort: [c['id'] for c in owner.get(f'/api/clients?q={quote("Сорт")}&sort={sort}')[1]]
    assert ids('id') == [a['id'], b['id']] and ids('-id') == [b['id'], a['id']]
    assert ids('name') == [b['id'], a['id']] and ids('-name') == [a['id'], b['id']]
    assert ids('bogus') == ids('name')   # unknown value falls back to the default
