#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
build-i18n-home.py: gera en/, es/, fr/, it/ index.html a partir da home em pt (index.html da raiz).

Troca só texto visível e atributos (alt, aria-label, placeholder, title, content) por
correspondência exata, usando i18n/home-traducoes.json (texto pt -> {en, es, fr, it}).
Não toca em <script> nem <style>. Ajusta lang, og:locale, canonical, og:url e o seletor de idioma.

O bloco "Viagens em destaque" (entre <!-- destaques:inicio --> e <!-- destaques:fim -->) não é traduzido:
cada idioma mantém o seu, que o build-destinos.py gera a partir da vitrine. Sem bloco no idioma, vai o
de português até o próximo build-destinos.py.

Rode depois de mudar a home:  python build-i18n-home.py
Texto novo sem tradução aparece listado no final (fica em pt até ser traduzido).
"""
import os, re, json

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://ondviajar.com.br/'
LOC = {'en': ('en', 'en_US', 'EN', 'Language'), 'es': ('es', 'es_ES', 'ES', 'Idioma'),
       'fr': ('fr', 'fr_FR', 'FR', 'Langue'), 'it': ('it', 'it_IT', 'IT', 'Lingua')}
DESTAQUES = re.compile(r'<!-- destaques:inicio -->\n.*?<!-- destaques:fim -->\n', re.S)
GUARDA_DESTAQUES = '<script data-destaques-guardado></script>'
ATTR = re.compile(r'\b(alt|aria-label|placeholder|title|content)="([^"]*)"')


def carrega():
    with open(os.path.join(ROOT, 'i18n', 'home-traducoes.json'), encoding='utf-8') as fh:
        return json.load(fh)


def traduz(doc, tr, lang, faltando):
    partes = re.split(r'(<[^>]+>)', doc)
    dentro = None  # 'script' | 'style' | None
    for i, p in enumerate(partes):
        if p.startswith('<'):
            low = p[:8].lower()
            if dentro:
                if low.startswith('</' + dentro): dentro = None
                continue
            if low.startswith('<script') and not p.endswith('/>'): dentro = 'script'
            elif low.startswith('<style'): dentro = 'style'
            partes[i] = ATTR.sub(lambda m: '%s="%s"' % (m.group(1), tr[m.group(2)][lang]) if m.group(2) in tr else m.group(0), p)
        elif not dentro:
            t = p.strip()
            if not t: continue
            if t in tr:
                partes[i] = p.replace(t, tr[t][lang], 1)
            elif re.search(r'[A-Za-zÀ-ú]{3,}', t):
                faltando.add(t)
    return ''.join(partes)


def absolutiza(s):
    for a, b in (('href="assets/', 'href="/assets/'), ('src="assets/', 'src="/assets/'),
                 ('href="tokens/', 'href="/tokens/'), ('href="blog.html"', 'href="/blog.html"'),
                 ('href="index.html"', 'href="/"')):
        s = s.replace(a, b)
    return s


def main():
    tr = carrega()
    wa = tr.pop('__whatsapp__', {})
    with open(os.path.join(ROOT, 'index.html'), encoding='utf-8') as fh:
        pt = fh.read().replace('\r\n', '\n')
    faltando = set()
    bloco_pt = DESTAQUES.search(pt)
    base = DESTAQUES.sub(GUARDA_DESTAQUES, pt, count=1) if bloco_pt else pt
    for code, (htmllang, ogloc, short, rotulo) in LOC.items():
        doc = traduz(base, tr, code, faltando)
        if bloco_pt:
            atual = os.path.join(ROOT, code, 'index.html')
            existente = DESTAQUES.search(open(atual, encoding='utf-8').read()) if os.path.exists(atual) else None
            doc = doc.replace(GUARDA_DESTAQUES, (existente or bloco_pt).group(0), 1)
        for k, v in wa.items():
            doc = doc.replace(k, v[code])
        url = SITE + code + '/'
        doc = doc.replace('<html lang="pt-BR"', '<html lang="%s"' % htmllang, 1)
        doc = doc.replace('<meta property="og:locale" content="pt_BR">', '<meta property="og:locale" content="%s">' % ogloc, 1)
        doc = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, doc, count=1)
        doc = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url, doc, count=1)
        # seletor de idioma: marca o idioma atual
        doc = doc.replace('lang="pt-BR" aria-current="true">', 'lang="pt-BR">', 1)
        doc = doc.replace('hreflang="%s" lang="%s">' % (code, htmllang), 'hreflang="%s" lang="%s" aria-current="true">' % (code, htmllang), 1)
        doc = doc.replace('<span class="langsel-cur">PT</span>', '<span class="langsel-cur">%s</span>' % short, 1)
        doc = doc.replace('<div class="mobile-lang"><span>Idioma</span><a href="/" aria-current="true">PT</a>',
                          '<div class="mobile-lang"><span>%s</span><a href="/">PT</a>' % rotulo, 1)
        doc = doc.replace('<a href="/%s/">%s</a>' % (code, short), '<a href="/%s/" aria-current="true">%s</a>' % (code, short), 1)
        # o blog só existe em português: tira o Blog do menu
        doc = re.sub(r'\s*<li><a href="/blog\.html">[^<]*</a></li>', '', doc, count=1)
        doc = re.sub(r'\s*<a href="/blog\.html" onclick="closeMenu\(\)">[^<]*</a>', '', doc, count=1)
        # excursões e lua de mel também só existem em português
        doc = re.sub(r'\s*<li><a href="/(?:excursoes|lua-de-mel)/"[^>]*>[^<]*</a></li>', '', doc)
        doc = re.sub(r'\s*<a href="/(?:excursoes|lua-de-mel)/" onclick="closeMenu\(\)">[^<]*</a>', '', doc)
        doc = re.sub(r'\s*<a class="vo-esp" href="/(?:excursoes|lua-de-mel)/"[^>]*>[^<]*</a>', '', doc)
        doc = re.sub(r'\s*<div class="footer-col">\s*<h3>[^<]*</h3>\s*<ul>\s*</ul>\s*</div>', '', doc)
        doc = absolutiza(doc)
        doc = re.sub(r'href="/viagens/(?!quando-viajar/)', 'href="/%s/viagens/' % code, doc)
        # o que ja existe traduzido aponta para a versao do idioma, senao o menu
        # devolve o visitante para o portugues no primeiro clique
        doc = doc.replace('href="/agencias.html"', 'href="/%s/agencias.html"' % code)
        doc = doc.replace('href="/assessoria.html"', 'href="/%s/assessoria.html"' % code)
        doc = doc.replace('href="/#como-funciona"', 'href="/%s/#como-funciona"' % code)
        doc = re.sub(r'<a href="/" class="header-logo"', '<a href="/%s/" class="header-logo"' % code, doc, count=1)
        doc = doc.replace('data-dados="/assets/viagens/destaques/pt.json"', 'data-dados="/assets/viagens/destaques/%s.json"' % code)
        os.makedirs(os.path.join(ROOT, code), exist_ok=True)
        with open(os.path.join(ROOT, code, 'index.html'), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(doc)
        print('ok', code)
    if faltando:
        print('\nsem tradução (ficou em pt):')
        for t in sorted(faltando): print('  -', t[:90])


if __name__ == '__main__':
    main()
