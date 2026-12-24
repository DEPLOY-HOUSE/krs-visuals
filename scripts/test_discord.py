import contextlib
import email
import http.server
import io
import json
import os
import pathlib
import tempfile
import threading
import traceback
import unittest
from unittest import mock

import discord

TOKEN = 'tajne-Zq7_xW9.kJ3vB5'
HOOK = f'https://discord.com/api/webhooks/1/{TOKEN}'


class Discord(unittest.TestCase):
    def assert_no_secret(self, text):
        """Neither the address nor any four characters in a row of the token."""
        for part in ('webhooks', '127.0.0.1', *(TOKEN[i:i + 4] for i in range(len(TOKEN) - 3))):
            self.assertNotIn(part, text)

    def test_adres_tylko_do_discorda(self):
        self.assertEqual(discord.address(HOOK + '\n'), HOOK + '?wait=true')
        for good in (f'https://discordapp.com/api/webhooks/1/{TOKEN}', f'https://discord.com/api/v10/webhooks/1/{TOKEN}'):
            self.assertEqual(discord.address(good), good + '?wait=true')
        for bad in ('', f'http://discord.com/api/webhooks/1/{TOKEN}', f'https://discord.com.zly.pl/api/webhooks/1/{TOKEN}',
                    f'https://discord.com@zly.pl/api/webhooks/1/{TOKEN}', f'https://zly.pl/api/webhooks/1/{TOKEN}',
                    f'https://ptb.discord.com/api/webhooks/1/{TOKEN}', f'https://discord.com:443/api/webhooks/1/{TOKEN}',
                    f'https://discordxcom/api/webhooks/1/{TOKEN}'):
            self.assert_refused(bad)

    def test_adres_tylko_webhooka(self):
        for bad in (HOOK + '?thread_id=5', HOOK + '?', HOOK + '#x', HOOK + '/', HOOK + '/slack', HOOK + '/../..', HOOK + '\nx', HOOK + ' x', HOOK + '%2F',
                    'https://discord.com/api/webhooks/1/', 'https://discord.com/api/webhooks/1', f'https://discord.com/api/webhooks/x/{TOKEN}',
                    f'https://discord.com/api/webhooks/\u0661/{TOKEN}', f'https://discord.com/api/channels/1/{TOKEN}',
                    f'https://discord.com/api/vx/webhooks/1/{TOKEN}', f'https://discord.com/webhooks/1/{TOKEN}'):
            self.assert_refused(bad)

    def assert_refused(self, bad):
        with self.subTest(bad), self.assertRaises(discord.Wrong) as e:
            discord.address(bad)
        self.assertNotIn(TOKEN, str(e.exception))

    def test_zlosliwy_opis_zostaje_tekstem(self):
        evil = '"}],"content":"@everyone" $(id) `id` \\ \'; exit 1 #'
        data, kind = discord.body(discord.message('T', 'https://x', evil))
        self.assertEqual(kind, 'application/json')
        sent = json.loads(data)
        self.assertEqual(set(sent), {'allowed_mentions', 'embeds'})
        self.assertEqual(sent['allowed_mentions'], {'parse': []})
        self.assertEqual(sent['embeds'][0]['description'], evil)

    def test_dlugi_opis_nie_ucina_linku(self):
        e = discord.message('t' * 300, 'https://x', 'ż' * 9000, [('Pobierz', 'https://x/a.jar')])['embeds'][0]
        self.assertEqual(len(e['title']), 256)
        self.assertLessEqual(len(e['description']), 4096)
        self.assertTrue(e['description'].endswith('…\n\n**[Pobierz](https://x/a.jar)**'))

    def run_main(self, size, code=200, answer=b'{"message": "odpowiedz"}', location=None, raw=None):
        """Runs the whole script against a local server; gives the last request, what was printed and the paths asked for."""
        got, paths = {}, []

        class Server(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                paths.append(self.path)
                got.update(headers=dict(self.headers), data=self.rfile.read(int(self.headers['Content-Length'])))
                if raw is not None:
                    self.wfile.write(raw)
                    return
                self.send_response(code, 'powod ' + TOKEN)
                if location:
                    self.send_header('Location', location)
                self.end_headers()
                self.wfile.write(answer)

            def do_GET(self):
                paths.append(self.path)
                self.send_response(200)
                self.end_headers()

            def log_message(self, *_):
                pass

        server = http.server.HTTPServer(('127.0.0.1', 0), Server)
        threading.Thread(target=server.serve_forever, kwargs={'poll_interval': 0.01}, daemon=True).start()
        out = io.StringIO()
        self.printed, self.paths = out, paths
        try:
            with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), \
                    mock.patch.dict(os.environ, DISCORD_WEBHOOK=HOOK), \
                    mock.patch.object(discord, 'address', lambda _: f'http://127.0.0.1:{server.server_port}/api/webhooks/1/{TOKEN}'):
                jar, text = pathlib.Path(d, 'krs-visuals-nightly.jar'), pathlib.Path(d, 'opis.md')
                jar.write_bytes(b'\x00\r\n--PK' + b'x' * size)
                text.write_text('Śnieg @everyone', encoding='utf8')
                discord.main(['--tytul', 'Nightly', '--strona', 'https://x', '--opis', str(text), '--link', 'Pobierz=https://x/a?b=c', '--plik', str(jar)])
        finally:
            server.shutdown()
            server.server_close()
        return got, out.getvalue()

    def failure(self, **kwargs):
        """The message of a failed run, after checking that nothing in it, in the output or in the exceptions repeats the secret."""
        with self.assertRaises(discord.Wrong) as e:
            self.run_main(1, **kwargs)
        self.assert_no_secret(str(e.exception) + self.printed.getvalue())
        # sam opis wyjątku razem z przyczynami, bez wierszy kodu tego testu
        self.assertTrue(e.exception.__cause__ is None and (e.exception.__context__ is None or e.exception.__suppress_context__))
        self.assert_no_secret(''.join(traceback.format_exception_only(e.exception)))
        return str(e.exception)

    def test_wiadomosc_z_plikiem(self):
        got, _ = self.run_main(100)
        self.assertTrue(got['headers']['User-Agent'].startswith('DiscordBot'))
        mail = email.message_from_bytes(b'Content-Type: ' + got['headers']['Content-Type'].encode() + b'\r\n\r\n' + got['data'])
        content, jar = mail.get_payload()
        self.assertEqual(content.get_param('name', header='Content-Disposition'), 'payload_json')
        self.assertIn('Śnieg @everyone\n\n**[Pobierz](https://x/a?b=c)**', json.loads(content.get_payload(decode=True))['embeds'][0]['description'])
        self.assertEqual(jar.get_filename(), 'krs-visuals-nightly.jar')
        self.assertEqual(jar.get_payload(decode=True), b'\x00\r\n--PK' + b'x' * 100)

    def test_za_duzy_plik_idzie_jako_link(self):
        got, out = self.run_main(discord.FILE_LIMIT)
        self.assertEqual(got['headers']['Content-Type'], 'application/json')
        self.assertIn('::warning::', out)

    def test_odmowa_discorda_bez_tresci_odpowiedzi(self):
        for echo in (HOOK, TOKEN, TOKEN[:9], TOKEN[-9:]):
            for code in (400, 401, 404, 429, 500):
                with self.subTest(echo=echo, code=code):
                    self.assertEqual(self.failure(code=code, answer=f'{{"message": "zly adres {echo}"}}'.encode()), f'Discord odmówił (HTTP {code})')

    def test_przekierowanie_jest_bledem(self):
        for code in (301, 302, 303, 307, 308):
            for location in ('/cel?' + TOKEN, 'file:///etc/' + TOKEN, None):
                with self.subTest(code=code, location=location):
                    self.assertIn(f'HTTP {code}', self.failure(code=code, location=location))
                    self.assertEqual(self.paths, [f'/api/webhooks/1/{TOKEN}'])

    def test_awaria_sieci_nie_pokazuje_adresu(self):
        for raw in (b'', f'smieci {TOKEN}\r\n\r\n'.encode(), f'HTTP/1.1 {TOKEN}\r\n\r\n'.encode()):
            with self.subTest(raw):
                self.assertIn('błąd sieci', self.failure(raw=raw))


if __name__ == '__main__':
    unittest.main()
