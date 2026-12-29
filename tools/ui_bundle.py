"""Build an offline WebView document with a fixed, explicit load order."""
import html
import json
import re
from pathlib import Path

UI = Path(__file__).resolve().parents[1] / 'app' / 'ui'
INCLUDE = re.compile(r'^/\* @include ((?:js|css)/[\w-]+\.(?:js|css)) \*/$', re.M)
CATALOG = '/* @translations */'
PLACEHOLDER = re.compile(r'{[a-zA-Z_]\w*}')


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f'Duplicate translation: {key}')
        result[key] = value
    return result


def catalogs(ui):
    translations = ui / 'translations'
    languages = {}
    for lang in ('cs', 'en'):
        values = json.loads((translations / f'{lang}.json').read_text('utf8'),
                            object_pairs_hook=_unique)
        if not isinstance(values, dict) or not all(isinstance(v, str) for v in values.values()):
            raise ValueError(f'Expected a flat string catalog: {lang}')
        if 'helpHtml' in values:
            raise ValueError('helpHtml is reserved for the HTML guide')
        values['helpHtml'] = '\n' + (translations / f'help.{lang}.html').read_text('utf8').rstrip('\n')
        languages[lang] = values
    cs, en = languages.values()
    if cs.keys() != en.keys():
        raise ValueError(f'Missing translations: {sorted(cs.keys() ^ en.keys())}')
    for key in cs:
        if sorted(PLACEHOLDER.findall(cs[key])) != sorted(PLACEHOLDER.findall(en[key])):
            raise ValueError(f'Different translation placeholders: {key}')
    return languages


def render_ui(ui=UI):
    template = (ui / 'index.html').read_text('utf8')
    if template.count(CATALOG) != 1:
        raise ValueError('Expected exactly one translation marker')
    languages = catalogs(ui)
    # Provide Czech text while WebView is waiting for the saved language setting.
    def fallback(match):
        key = match[1]
        if key not in languages['cs']:
            raise ValueError(f'Unknown initial text: {key}')
        return html.escape(languages['cs'][key])

    template = re.sub(r'\{\{([\w.-]+)\}\}', fallback, template)
    included = set()

    def include(match):
        name = match[1]
        kind = name.split('/')[0]
        parent = 'script' if kind == 'js' else 'style'
        before = template[:match.start()]
        if before.rfind(f'<{parent}>') <= before.rfind(f'</{parent}>'):
            raise ValueError(f'Expected {name} inside <{parent}>')
        if name in included or not name.endswith('.' + kind):
            raise ValueError(f'Invalid or repeated UI file: {name}')
        included.add(name)
        body = (ui / name).read_text('utf8').rstrip('\n')
        if re.search(r'</(?:style|script)\b', body, re.I):
            raise ValueError(f'Unexpected closing tag in {name}')
        return f'/* {name} */\n{body}'

    preamble = template[:template.index(CATALOG)]
    if preamble.rfind('<script>') <= preamble.rfind('</script>'):
        raise ValueError('Translations must be inside the script')
    if template.find('/* @include js/') < template.index(CATALOG):
        raise ValueError('Translations must precede the JavaScript files')
    document = INCLUDE.sub(include, template)
    expected = {p.relative_to(ui).as_posix() for kind in ('js','css')
                for p in (ui / kind).glob(f'*.{kind}')}
    if included != expected or '/* @include' in document:
        raise ValueError(f'Check UI includes: {sorted(included ^ expected)}')
    keys = set(re.findall(r"""\bt\(\s*['"]([\w.-]+)['"]""", document))
    keys.update(re.findall(r'data-i18n(?:-hint|-title|-placeholder)?="([\w.-]+)"', document))
    if keys - languages['cs'].keys():
        raise ValueError(f'Unknown translation keys: {sorted(keys - languages["cs"].keys())}')
    payload = json.dumps(languages, ensure_ascii=False, indent=2).replace('<', r'\u003c')
    return document.replace(CATALOG, 'const I18N = ' + payload + ';')
