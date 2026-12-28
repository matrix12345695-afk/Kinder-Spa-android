"""Public website of the centre (server-rendered, RU/UZ). Data comes from the catalogue and centre settings."""
from html import escape as e

from starlette.concurrency import run_in_threadpool
from starlette.responses import HTMLResponse, RedirectResponse

from . import i18n

TEXT = {
    'ru': {
        'title': 'Kinder Spa — детский массаж, гидромассаж и бассейн',
        'h1': 'Массаж, гидромассаж и бассейн для детей', 'ny': 'С Новым годом! 🎄',
        'book': 'Записаться в Telegram', 'call': 'Позвонить', 'other_lang': "O'zbekcha", 'other_code': 'uz',
        'services': 'Услуги', 'minutes': 'мин', 'from': 'от', 'specialists_of': 'Ведут', 'prices': 'Абонементы и цены',
        'visits': ('посещение', 'посещения', 'посещений'), 'days': ('день', 'дня', 'дней'), 'price_ask': 'Стоимость уточняйте у администратора.',
        'how': 'Как это работает',
        'steps': ['Оформите абонемент на ресепшене и получите логин и пароль.',
                  'Откройте наш Telegram-бот и войдите — там остаток посещений и история.',
                  'Запишитесь на удобный день и время прямо в боте.',
                  'Покажите QR-код из бота на ресепшене — посещение отметится само.'],
        'team': 'Специалисты', 'contacts': 'Ждём вас', 'address': 'Адрес', 'hours': 'Часы работы', 'phone': 'Телефон',
        'more': 'Подробнее', 'no_bio': 'Скоро здесь появится рассказ о специалисте.', 'valid': 'Срок действия', 'includes': 'Что входит',
        'plan_no_desc': 'Подробности расскажет администратор.', 'all_prices': 'Все абонементы',
        'map': 'Открыть на карте', 'staff': 'Вход для сотрудников', 'rules': 'Отмена записи в бассейн — бесплатно до 19:00 накануне.',
        'meta': 'Детский оздоровительный центр: массаж, гидромассаж и бассейн. Запись и абонементы в Telegram-боте.',
    },
    'uz': {
        'title': 'Kinder Spa — bolalar massaji, gidromassaj va basseyn',
        'h1': 'Bolalar uchun massaj, gidromassaj va basseyn', 'ny': 'Yangi yil muborak! 🎄',
        'book': 'Telegram orqali yozilish', 'call': "Qo'ng'iroq qilish", 'other_lang': 'Русский', 'other_code': 'ru',
        'services': 'Xizmatlar', 'minutes': 'daqiqa', 'from': '', 'specialists_of': 'Mutaxassislar', 'prices': 'Abonementlar va narxlar',
        'visits': ('ta tashrif',) * 3, 'days': ('kun',) * 3, 'price_ask': "Narxni administratordan so'rang.",
        'how': 'Qanday ishlaydi',
        'steps': ['Qabulxonada abonement rasmiylashtiring va login hamda parol oling.',
                  'Telegram botimizni oching va kiring — u yerda qolgan tashriflar va tarix bor.',
                  'Botning o‘zida qulay kun va vaqtga yoziling.',
                  "Qabulxonada botdagi QR-kodni ko'rsating — tashrif avtomatik belgilanadi."],
        'team': 'Mutaxassislar', 'contacts': 'Sizni kutamiz', 'address': 'Manzil', 'hours': 'Ish vaqti', 'phone': 'Telefon',
        'more': 'Batafsil', 'no_bio': "Tez orada bu yerda mutaxassis haqida ma'lumot paydo bo'ladi.", 'valid': 'Amal qilish muddati', 'includes': 'Tarkibi',
        'plan_no_desc': "Batafsil ma'lumotni administrator beradi.", 'all_prices': 'Barcha abonementlar',
        'map': "Xaritada ko'rish", 'staff': 'Xodimlar uchun kirish', 'rules': "Basseynga yozuvni oldingi kuni soat 19:00 gacha bepul bekor qilish mumkin.",
        'meta': "Bolalar sog'lomlashtirish markazi: massaj, gidromassaj va basseyn. Yozilish va abonementlar Telegram botda.",
    },
}

RIPPLES = '''<svg class="ripples" viewBox="0 0 600 600" aria-hidden="true" focusable="false">
  <circle class="r r5" cx="300" cy="300" r="290"/><circle class="r r4" cx="300" cy="300" r="236"/>
  <circle class="r r3" cx="300" cy="300" r="182"/><circle class="r r2" cx="300" cy="300" r="128"/>
  <circle class="r r1" cx="300" cy="300" r="76"/>
  <circle class="bubble b1" cx="468" cy="148" r="16"/><circle class="bubble b2" cx="512" cy="214" r="8"/>
  <circle class="bubble b3" cx="118" cy="452" r="12"/><circle class="bubble b4" cx="152" cy="506" r="6"/>
  <path class="drop" d="M300 252c0 0-34 40-34 64a34 34 0 0 0 68 0c0-24-34-64-34-64z"/>
</svg>'''


def money(v, lang):
    return f"{int(v):,}".replace(',', ' ') + ' ' + i18n.CURRENCY[lang]


def plural(n, forms):
    """'1 посещение', '3 посещения', '5 посещений' (forms: one, few, many)."""
    n10, n100 = n % 10, n % 100
    form = forms[0] if n10 == 1 and n100 != 11 else forms[1] if 2 <= n10 <= 4 and not 12 <= n100 <= 14 else forms[2]
    return f'{n} {form}'


def plan_contents(p, data, lang):
    return '; '.join(f'{e(service_name(data, i["service_id"], lang))}, {plural(i["visits"], TEXT[lang]["visits"])}' for i in p['items'])


def render_plan(data, lang, public_url, p):
    T = TEXT[lang]
    desc = (p.get('description_uz') if lang == 'uz' else '') or p.get('description_ru') or ''
    paras = ''.join(f'<p>{e(par)}</p>' for par in desc.split('\n') if par.strip()) or f'<p class="muted">{T["plan_no_desc"]}</p>'
    items = ''.join(f'<li>{e(service_name(data, i["service_id"], lang))} — {plural(i["visits"], T["visits"])}</li>' for i in p['items'])
    bot = data['bot_username']
    cta = f'<a class="btn btn-primary" href="https://t.me/{e(bot)}" rel="noopener">{T["book"]}</a>' if bot else ''
    photo = (f'<img class="plan-photo" src="/api/plans/{p["id"]}/photo?v={p["photo_v"]}" alt="{e(p["name"])}">' if p.get('photo_v')
             else '<div class="plan-photo svc-art" aria-hidden="true"><span></span><span></span><span></span></div>')
    og = f'{public_url}/api/plans/{p["id"]}/photo?v={p["photo_v"]}' if public_url and p.get('photo_v') else ''
    body = f'''<section class="specialist plan-page wrap">
  <a class="back" href="/?lang={lang}#prices">← {T["all_prices"]}</a>
  <div class="specialist-card">
    {photo}
    <div class="specialist-text">
      <h1>{e(p["name"])}</h1>
      <p class="plan-price">{money(p["price"], lang)}</p>
      <dl class="plan-facts">
        <div><dt>{T["includes"]}</dt><dd><ul>{items}</ul></dd></div>
        <div><dt>{T["valid"]}</dt><dd>{plural(p["validity_days"], T["days"])}</dd></div>
      </dl>
      <div class="specialist-bio">{paras}</div>
      <div class="cta">{cta}</div>
    </div>
  </div>
</section>'''
    return page(T, lang, data, f'{p["name"]} — Kinder Spa', (desc or T['meta'])[:160], og, f'/plan/{p["id"]}?lang={T["other_code"]}', body)


def render(data, lang, public_url):
    T = TEXT[lang]
    s = data['settings']
    bot = data['bot_username']
    book_url = f'https://t.me/{bot}' if bot else ''
    phone_href = 'tel:' + ''.join(ch for ch in s['phone'] if ch.isdigit() or ch == '+') if s['phone'] else ''
    about = s['about_uz'] if lang == 'uz' and s['about_uz'] else s['about_ru']

    def nm(row, field='name'):
        return (row.get(field + '_uz') if lang == 'uz' else None) or row.get(field + '_ru') or row.get(field, '')

    cta = []
    if book_url:
        cta.append(f'<a class="btn btn-primary" href="{e(book_url)}" rel="noopener">{T["book"]}</a>')
    if phone_href:
        cta.append(f'<a class="btn btn-ghost" href="{e(phone_href)}" aria-label="{T["call"]} {e(s["phone"])}">📞 {e(s["phone"])}</a>')  # number visible: on a computer tel: only opens an app chooser

    # cheapest plan per service (only single-service plans count as "from")
    from_price = {}
    for p in data['plans']:
        if len(p['items']) == 1 and p['price'] > 0:
            sid = p['items'][0]['service_id']
            from_price[sid] = min(from_price.get(sid, p['price']), p['price'])

    services_html = []
    for sv in data['services']:
        photo = (f'<img src="/api/photos/{sv["photos"][0]}" alt="" loading="lazy">' if sv['photos']
                 else '<div class="svc-art" aria-hidden="true"><span></span><span></span><span></span></div>')
        specs = ', '.join(e(p['full_name']) for p in sv['specialists'])
        price = (f'<p class="svc-price">{T["from"]} {money(from_price[sv["id"]], lang)}</p>'.replace('> ', '>')
                 if sv['id'] in from_price else '')
        services_html.append(f'''<article class="svc">
  <div class="svc-media">{photo}</div>
  <div class="svc-body">
    <h3>{e(nm(sv))}</h3>
    <p class="svc-meta">{sv["duration_min"]} {T["minutes"]}</p>
    <p>{e(nm(sv, "description"))}</p>
    {f'<p class="svc-team">{T["specialists_of"]}: {specs}</p>' if specs else ''}
    {price}
  </div>
</article>''')

    order = {sv['id']: (sv['sort'], sv['id']) for sv in data['services']}
    plans = sorted((p for p in data['plans'] if p['price'] > 0),
                   key=lambda p: (len(p['items']) > 1, order.get(p['items'][0]['service_id'], (99, 0)) if p['items'] else (99, 0), p['price']))
    if plans:
        rows = ''.join(f'''<li><a class="plan" href="/plan/{p["id"]}?lang={lang}">
  {f'<img class="plan-thumb" src="/api/plans/{p["id"]}/photo?v={p["photo_v"]}" alt="" loading="lazy">' if p.get("photo_v") else ''}
  <div class="plan-main"><h3>{e(p["name"])}</h3><p>{plan_contents(p, data, lang)}</p></div>
  <div class="plan-side"><strong>{money(p["price"], lang)}</strong><span>{plural(p["validity_days"], T["days"])}</span><span class="more">{T["more"]} →</span></div>
</a></li>''' for p in plans)
        prices_html = f'<ul class="plans">{rows}</ul>'
    else:
        prices_html = f'<p class="muted">{T["price_ask"]}</p>'

    team = [p for p in data['specialists'] if p.get('active', True)]
    team_html = ''
    if team:
        team_html = f'''<section id="team" class="team wrap" aria-labelledby="team-h">
  <h2 id="team-h">{T["team"]}</h2>
  <ul class="people">{"".join(f'<li>{person_card(p, data, lang)}</li>' for p in team)}</ul>
</section>'''

    contacts = []
    if s['address']:
        contacts.append(f'<div><dt>{T["address"]}</dt><dd>{e(s["address"])}'
                        + (f'<a class="map" href="{e(s["map_url"])}" rel="noopener">{T["map"]}</a>' if s['map_url'] else '') + '</dd></div>')
    if s['hours']:
        contacts.append(f'<div><dt>{T["hours"]}</dt><dd>{e(s["hours"])}</dd></div>')
    if s['phone']:
        contacts.append(f'<div><dt>{T["phone"]}</dt><dd><a href="{e(phone_href)}">{e(s["phone"])}</a></dd></div>')
    if s['instagram']:
        ig = s['instagram'].strip().split('?', 1)[0].split('#', 1)[0].rstrip('/')  # drop share-tracking like ?igsh=...
        if not ig.startswith('http'):
            ig = 'https://instagram.com/' + ig.lstrip('@')
        handle = ig.rsplit('/', 1)[-1]
        contacts.append(f'<div><dt>Instagram</dt><dd><a href="{e(ig)}" rel="noopener">@{e(handle)}</a></dd></div>')

    steps = ''.join(f'<li><span class="step-n">{n}</span><p>{e(txt)}</p></li>' for n, txt in enumerate(T['steps'], 1))
    og = f'{public_url}/assets/img/welcome-{lang}.png' if public_url else ''
    return page(T, lang, data, T['title'], T['meta'], og, f'/?lang={T["other_code"]}', f'''<section class="hero wrap">
  <div class="hero-text">
    {f'<p class="ny-greet">{T["ny"]}</p>' if data.get('new_year') else ''}
    <h1>{T["h1"]}</h1>
    <p class="lead">{e(about)}</p>
    <div class="cta">{"".join(cta)}</div>
    {f'<p class="hours">{e(s["hours"])}</p>' if s["hours"] else ''}
  </div>
  <div class="hero-art">{RIPPLES}</div>
</section>
<section id="services" class="wrap" aria-labelledby="svc-h">
  <h2 id="svc-h">{T["services"]}</h2>
  <div class="svcs">{"".join(services_html)}</div>
</section>
<section id="prices" class="prices wrap" aria-labelledby="price-h">
  <h2 id="price-h">{T["prices"]}</h2>
  {prices_html}
  <p class="note">{T["rules"]}</p>
</section>
<section class="how wrap" aria-labelledby="how-h">
  <h2 id="how-h">{T["how"]}</h2>
  <ol class="steps">{steps}</ol>
</section>
{team_html}
<section id="contacts" class="contacts" aria-labelledby="c-h">
  <div class="wrap contacts-inner">
    <div>
      <h2 id="c-h">{T["contacts"]}</h2>
      <dl>{"".join(contacts)}</dl>
    </div>
    <div class="cta">{"".join(cta)}</div>
  </div>
</section>''')


def page(T, lang, data, title, description, og, other_lang_href, body):
    """Common page frame: head, header with menu and language switch, footer."""
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
{f'<meta property="og:image" content="{e(og)}">' if og else ''}
<meta name="theme-color" content="#FF8A80">
<link rel="icon" href="/admin/static/icon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/Nunito.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body{' class="ny"' if data.get('new_year') else ''}>
<header class="top wrap">
  <a class="logo" href="/?lang={lang}"><img src="/admin/static/icon.svg" alt="" width="36" height="36">Kinder Spa</a>
  <nav class="top-nav">
    <a href="/?lang={lang}#services">{T["services"]}</a><a href="/?lang={lang}#prices">{T["prices"].split()[0]}</a><a href="/?lang={lang}#contacts">{T["contacts"]}</a>
    <a class="lang" href="{e(other_lang_href)}" hreflang="{T["other_code"]}">{T["other_lang"]}</a>
  </nav>
</header>
<main>
{body}
</main>
<footer class="foot wrap">
  <span>© Kinder Spa</span>
  <a href="/admin/">{T["staff"]}</a>
</footer>
</body>
</html>'''


def photo_or_initial(p, cls):
    if p.get('photo_v'):
        return f'<img class="{cls}" src="/api/specialists/{p["id"]}/photo?v={p["photo_v"]}" alt="{e(p["full_name"])}" loading="lazy">'
    return f'<div class="{cls} avatar" aria-hidden="true">{e(p["full_name"][:1])}</div>'


def person_card(p, data, lang):
    T = TEXT[lang]
    services = ', '.join(e(service_name(data, sid, lang)) for sid in p['service_ids'])
    bio = (p.get('bio') or '').strip()
    short = e(bio if len(bio) <= 110 else bio[:110].rsplit(' ', 1)[0] + '…')
    return (f'<a class="person" href="/specialist/{p["id"]}?lang={lang}">{photo_or_initial(p, "person-photo")}'
            f'<div><h3>{e(p["full_name"])}</h3><p class="muted">{services}</p>'
            + (f'<p class="person-bio">{short}</p>' if short else '') + f'<span class="more">{T["more"]} →</span></div></a>')


def render_specialist(data, lang, public_url, p):
    T = TEXT[lang]
    services = ', '.join(e(service_name(data, sid, lang)) for sid in p['service_ids'])
    bio = ''.join(f'<p>{e(par)}</p>' for par in (p.get('bio') or '').split('\n') if par.strip()) or f'<p class="muted">{T["no_bio"]}</p>'
    bot = data['bot_username']
    cta = f'<a class="btn btn-primary" href="https://t.me/{e(bot)}" rel="noopener">{T["book"]}</a>' if bot else ''
    og = f'{public_url}/api/specialists/{p["id"]}/photo?v={p["photo_v"]}' if public_url and p.get('photo_v') else ''
    body = f'''<section class="specialist wrap">
  <a class="back" href="/?lang={lang}#team">← {T["team"]}</a>
  <div class="specialist-card">
    {photo_or_initial(p, "specialist-photo")}
    <div class="specialist-text">
      <h1>{e(p["full_name"])}</h1>
      <p class="specialist-services">{services}</p>
      <div class="specialist-bio">{bio}</div>
      <div class="cta">{cta}</div>
    </div>
  </div>
</section>'''
    return page(T, lang, data, f'{p["full_name"]} — Kinder Spa', (p.get('bio') or T['meta'])[:160], og,
                f'/specialist/{p["id"]}?lang={T["other_code"]}', body)


def service_name(data, sid, lang):
    for sv in data['services']:
        if sv['id'] == sid:
            return (sv.get('name_uz') if lang == 'uz' else None) or sv['name_ru']
    return ''


def load(db, bot_username):
    from . import app as A
    from .telegram import DbCtx
    with db.conn() as c:
        x = DbCtx(c)
        return {'services': [s for s in A.services_list(x) if s['active']], 'specialists': A.specialists_list(x),
                'plans': A.plans_query(x, True), 'settings': A.load_settings(x), 'bot_username': bot_username,
                'new_year': A.new_year()}


def pick_lang(request):
    lang = request.query_params.get('lang')
    if lang not in i18n.LANGS:
        accept = request.headers.get('accept-language', '')
        lang = 'uz' if accept.lower().startswith('uz') else 'ru'
    return lang


async def home(request):
    lang = pick_lang(request)
    st = request.app.state
    data = await run_in_threadpool(load, st.db, getattr(st, 'bot_username', '') or '')
    return HTMLResponse(render(data, lang, st.public_url), headers={'Cache-Control': 'no-cache'})


async def specialist(request):
    lang = pick_lang(request)
    st = request.app.state
    data = await run_in_threadpool(load, st.db, getattr(st, 'bot_username', '') or '')
    sid = request.path_params['id']
    p = next((p for p in data['specialists'] if p['id'] == sid and p.get('active', True)), None)
    if not p:
        return RedirectResponse(f'/?lang={lang}#team', status_code=302)
    return HTMLResponse(render_specialist(data, lang, st.public_url, p), headers={'Cache-Control': 'no-cache'})


async def plan(request):
    lang = pick_lang(request)
    st = request.app.state
    data = await run_in_threadpool(load, st.db, getattr(st, 'bot_username', '') or '')
    pid = request.path_params['id']
    p = next((p for p in data['plans'] if p['id'] == pid and p['price'] > 0), None)
    if not p:
        return RedirectResponse(f'/?lang={lang}#prices', status_code=302)
    return HTMLResponse(render_plan(data, lang, st.public_url, p), headers={'Cache-Control': 'no-cache'})
