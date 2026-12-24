#!/usr/bin/env python3
"""Wiadomość o nowej wersji na Discorda. Tylko biblioteka standardowa.

discord.py --tytul "KRS Visuals 1.2.3" --strona URL --opis plik.md [--link "Pobierz=URL"]... [--plik mod.jar]

Adres webhooka tylko ze zmiennej DISCORD_WEBHOOK: działa jak hasło, więc nie trafia do argumentów ani komunikatów.
"""
import argparse
import http.client
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
import uuid

HOOK = re.compile(r'https://(discord\.com|discordapp\.com)/api(/v\d+)?/webhooks/\d+/[A-Za-z0-9._-]+', re.ASCII)
FILE_LIMIT = 10 * 1024 * 1024
TITLE_LIMIT = 256
TEXT_LIMIT = 4096


class Wrong(Exception):
    pass


def address(url):
    """The webhook address, only in the exact form Discord gives out; wait=true makes Discord answer whether it was posted."""
    url = url.strip()
    if not HOOK.fullmatch(url):
        raise Wrong('DISCORD_WEBHOOK nie jest adresem webhooka Discorda (https://discord.com/api/webhooks/<numer>/<token>, bez dopisków)')
    return url + '?wait=true'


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


class NoRedirects(urllib.request.HTTPRedirectHandler):
    """Discord never redirects a webhook, and following would carry the message somewhere else."""

    def refuse(self, request, answer, code, reason, headers):
        raise Wrong(f'Discord odpowiedział przekierowaniem (HTTP {int(code)}), wiadomość nie poszła')

    http_error_301 = http_error_302 = http_error_303 = http_error_307 = http_error_308 = refuse


def send(url, data, kind):
    """Errors carry only the HTTP status: the answer of the server and exceptions of the library may repeat the secret address."""
    # Discord odrzuca domyślny User-Agent Pythona
    request = urllib.request.Request(url, data=data, method='POST', headers={
        'Content-Type': kind, 'User-Agent': 'DiscordBot (https://github.com/DEPLOY-HOUSE/krs-visuals, 1.0)'})
    try:
        with urllib.request.build_opener(NoRedirects).open(request, timeout=60) as answer:
            answer.read()
    except urllib.error.HTTPError as e:
        raise Wrong(f'Discord odmówił (HTTP {int(e.code)})') from None
    except (OSError, http.client.HTTPException):
        raise Wrong('Brak poprawnej odpowiedzi Discorda (błąd sieci)') from None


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
