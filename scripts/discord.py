#!/usr/bin/env python3
"""Wiadomość o nowej wersji na Discorda. Tylko biblioteka standardowa.

discord.py --tytul "KRS Visuals 1.2.3" --strona URL --opis plik.md [--link "Pobierz=URL"]... [--plik mod.jar]

Adres webhooka tylko ze zmiennej DISCORD_WEBHOOK: działa jak hasło, więc nie trafia do argumentów ani komunikatów.
"""
import argparse
import json
import os
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

HOSTS = {'discord.com', 'discordapp.com', 'ptb.discord.com', 'canary.discord.com'}
FILE_LIMIT = 10 * 1024 * 1024
TITLE_LIMIT = 256
TEXT_LIMIT = 4096


class Wrong(Exception):
    pass


def address(url):
    """The webhook address, only when it really leads to Discord; wait=true makes Discord answer whether it was posted."""
    u = urllib.parse.urlsplit(url.strip())
    if u.scheme != 'https' or u.netloc not in HOSTS or not u.path.startswith('/api/'):
        raise Wrong('DISCORD_WEBHOOK nie jest adresem webhooka Discorda')
    query = [p for p in urllib.parse.parse_qsl(u.query) if p[0] != 'wait'] + [('wait', 'true')]
    return urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, urllib.parse.urlencode(query), ''))


def shorten(text, limit):
    return text if len(text) <= limit else text[:limit - 1].rstrip() + '…'


def message(title, page, text, links=()):
    """Links are never cut off; a long description is."""
    end = '\n'.join(f'**[{name}]({url})**' for name, url in links)
    text = shorten(text.strip(), TEXT_LIMIT - len(end) - 2)
    return {
        # opis zmian i commita to cudzy tekst: nie może nikogo zawołać (@everyone)
        'allowed_mentions': {'parse': []},
        'embeds': [{'title': shorten(title, TITLE_LIMIT), 'url': page, 'description': f'{text}\n\n{end}'.strip(), 'color': 0x8B5CF6}],
    }


def body(content, file=None):
    """The body of the request and its type."""
    data = json.dumps(content, ensure_ascii=False).encode('utf8')
    if not file:
        return data, 'application/json'
    edge = uuid.uuid4().hex
    return b''.join((
        f'--{edge}\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n'.encode(), data,
        f'\r\n--{edge}\r\nContent-Disposition: form-data; name="files[0]"; filename="{file.name}"\r\n'
        'Content-Type: application/java-archive\r\n\r\n'.encode(), file.read_bytes(),
        f'\r\n--{edge}--\r\n'.encode())), f'multipart/form-data; boundary={edge}'


def send(url, data, kind):
    # Discord odrzuca domyślny User-Agent Pythona
    request = urllib.request.Request(url, data=data, method='POST', headers={
        'Content-Type': kind, 'User-Agent': 'DiscordBot (https://github.com/DEPLOY-HOUSE/krs-visuals, 1.0)'})
    try:
        with urllib.request.urlopen(request, timeout=60) as answer:
            answer.read()
    except urllib.error.HTTPError as e:
        raise Wrong(f'Discord odpowiedział {e.code}: {e.read(500).decode("utf8", "replace")}') from None
    except OSError as e:
        raise Wrong(f'Brak połączenia z Discordem ({type(e).__name__})') from None


def link(text):
    name, _, url = text.partition('=')
    if not name or not url.startswith('https://'):
        raise argparse.ArgumentTypeError('link ma mieć postać Nazwa=https://…')
    return name, url


def main(args):
    p = argparse.ArgumentParser(description='Wiadomość o nowej wersji na Discorda')
    p.add_argument('--tytul', required=True)
    p.add_argument('--strona', required=True)
    p.add_argument('--opis', required=True, type=pathlib.Path)
    p.add_argument('--link', action='append', default=[], type=link)
    p.add_argument('--plik', type=pathlib.Path)
    a = p.parse_args(args)
    url = address(os.environ.get('DISCORD_WEBHOOK', ''))
    file = a.plik
    if file and file.stat().st_size > FILE_LIMIT:
        print(f'::warning::{file.name} jest większy niż 10 MB, idzie sam link')
        file = None
    send(url, *body(message(a.tytul, a.strona, a.opis.read_text(encoding='utf8'), a.link), file))
    print('Wysłano na Discorda', f'z plikiem {file.name}' if file else 'bez pliku')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    try:
        main(sys.argv[1:])
    except Wrong as e:
        sys.exit(f'BŁĄD: {e}')
