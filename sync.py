"""Build a public, alphabetical directory using only the IA Brasil public page."""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

BASE = "https://www.gustavocaetano.com/ia-brasil"


def extract(page):
    chunks = re.findall(r'self\.__next_f\.push\(\[1,(".*?")\]\)</script>', page, re.S)
    data = ''.join(json.loads(chunk) for chunk in chunks)
    products, _ = json.JSONDecoder().raw_decode(data.split('"products":', 1)[1].lstrip())
    return products


def clean(rows):
    result = {}
    for row in rows:
        item = {k: ' '.join(row[k].split()) for k in
                ('slug', 'name', 'category', 'about', 'url', 'source', 'license')}
        slug = item['slug']
        if not re.fullmatch('[a-z0-9-]+', slug) or slug in result:
            raise ValueError('Slug inválido ou repetido')
        if not all(item[k] for k in ('name','category','about')):
            raise ValueError('Ficha incompleta')
        for key in ('url','source'):
            url = item[key]
            parts = urlsplit(url)
            if (parts.scheme != 'https' or not parts.hostname or parts.username
                    or re.search(r'[<>\\\s]', url)):
                raise ValueError('URL inválida em ' + slug)
        item['profile'] = BASE + '/' + slug
        result[slug] = item
    if not result:
        raise ValueError('Catálogo vazio')
    return sorted(result.values(), key=lambda p: (p['category'].casefold(), p['name'].casefold()))


def esc(value):
    return re.sub(r'([\\|*_`\[\]~])', r'\\\1', html.escape(value, quote=False))


def render(items):
    categories = sorted(set(p['category'] for p in items))
    licensed = [p for p in items if p['license']]
    lines = ['# Awesome Brazilian AI', '',
             'Um mapa de projetos de inteligência artificial criados no Brasil ou por brasileiros. '
             'A lista reúne bibliotecas, modelos, ferramentas e produtos comerciais.', '',
             f"**{len(items)} soluções** · **{len(categories)} categorias** · **{len(licensed)} com licença informada**", '',
             f'[Explorar o IA Brasil]({BASE}) · [Sugerir ou corrigir um projeto](CONTRIBUTING.md) · [Dados em JSON](catalog.json)', '',
             '## Por onde começar', '',
             '- **Quero rodar o código.** Escolha uma licença na tabela abaixo e confira o arquivo de licença da versão que pretende usar.',
             '- **Quero avaliar um produto.** A ficha no IA Brasil traz um teste sugerido. Use exemplos fictícios e compare os resultados.',
             '- **Quero pesquisar o ecossistema.** O JSON inclui a fonte de cada ficha e um identificador estável para comparar versões.', '',
             '## Projetos com licença informada', '',
             '| Projeto | Área | Licença declarada |','|---|---|---|']
    for p in sorted(licensed,key=lambda x:x['name'].casefold()):
        lines.append(f"| [{esc(p['name'])}](<{p['url']}>) | {esc(p['category'])} | {esc(p['license'])} |")
    lines += ['', '## Diretório por área','']
    for category in categories:
        lines += ['### '+esc(category),'']
        for p in items:
            if p['category'] != category:
                continue
            lines.append(f"- **[{esc(p['name'])}](<{p['url']}>)** — {esc(p['about'])} [Ficha]({p['profile']}) · [Fonte](<{p['source']}>)")
        lines.append('')
    lines += ['## Critérios e transparência','',
              f"A lista segue o [IA Brasil]({BASE}), organizado por Gustavo Caetano. A ordem é alfabética dentro de cada área. Pontos editoriais e votos ficam fora deste diretório.",
              '', 'O catálogo inclui projetos ligados ao organizador, entre eles Super Agent Skill e Liquid Cybersecurity. A inclusão não representa certificação independente. A falta de uma licença na ficha não determina que o código seja fechado.',
              '', 'O fluxo semanal compara os dados públicos e abre uma proposta de atualização para revisão. Veja [como contribuir](CONTRIBUTING.md).','']
    return '\n'.join(lines)


if __name__ == '__main__':
    if '--check' in sys.argv:
        rows = json.loads(Path('catalog.json').read_text())
    else:
        page = (Path(sys.argv[1]).read_text() if len(sys.argv)>1
                else urlopen(BASE,timeout=30).read().decode())
        rows = extract(page)
        match = re.search(r'Hoje reúne (\d+) soluções',page)
        if match and int(match[1]) != len(rows):
            raise ValueError('Total inconsistente')
    items = clean(rows)
    files = {'catalog.json': json.dumps(items, ensure_ascii=False, indent=2)+'\n',
             'README.md': render(items)}
    for name, content in files.items():
        if '--check' in sys.argv:
            if Path(name).read_text() != content:
                raise SystemExit('Arquivo divergente: '+name)
        else:
            Path(name).write_text(content)
