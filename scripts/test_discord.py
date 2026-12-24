import contextlib
import email
import http.server
import io
import json
import os
import pathlib
import tempfile
import threading
import unittest
from unittest import mock

import discord

HOOK = 'https://discord.com/api/webhooks/1/tajne'


class Discord(unittest.TestCase):
    def test_adres_tylko_do_discorda(self):
        self.assertEqual(discord.address(HOOK + '\n'), HOOK + '?wait=true')
        self.assertEqual(discord.address(HOOK + '?thread_id=5&wait=false'), HOOK + '?thread_id=5&wait=true')
        for bad in ('', 'http://discord.com/api/webhooks/1/tajne', 'https://discord.com.zly.pl/api/webhooks/1/tajne',
                    'https://discord.com@zly.pl/api/webhooks/1/tajne', 'https://zly.pl/api/webhooks/1/tajne'):
            with self.assertRaises(discord.Wrong) as e:
                discord.address(bad)
            self.assertNotIn('tajne', str(e.exception))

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

    def run_main(self, size, code=200):
        """Runs the whole script against a local server; gives what the server received and what was printed."""
        got = {}

        class Server(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                got.update(path=self.path, headers=dict(self.headers), data=self.rfile.read(int(self.headers['Content-Length'])))
                self.send_response(code)
                self.end_headers()
                self.wfile.write(b'{"message": "odpowiedz"}')

            def log_message(self, *_):
                pass

        server = http.server.HTTPServer(('127.0.0.1', 0), Server)
        threading.Thread(target=server.serve_forever, kwargs={'poll_interval': 0.01}, daemon=True).start()
        out = io.StringIO()
        try:
            with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(out), \
                    mock.patch.dict(os.environ, DISCORD_WEBHOOK=HOOK), \
                    mock.patch.object(discord, 'address', lambda _: f'http://127.0.0.1:{server.server_port}/tajne'):
                jar, text = pathlib.Path(d, 'krs-visuals-nightly.jar'), pathlib.Path(d, 'opis.md')
                jar.write_bytes(b'\x00\r\n--PK' + b'x' * size)
                text.write_text('Śnieg @everyone', encoding='utf8')
                discord.main(['--tytul', 'Nightly', '--strona', 'https://x', '--opis', str(text), '--link', 'Pobierz=https://x/a?b=c', '--plik', str(jar)])
        finally:
            server.shutdown()
            server.server_close()
        return got, out.getvalue()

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

    def test_odmowa_discorda_jest_bledem_bez_adresu(self):
        with self.assertRaises(discord.Wrong) as e:
            self.run_main(1, 404)
        self.assertIn('404', str(e.exception))
        self.assertNotIn('tajne', str(e.exception))


if __name__ == '__main__':
    unittest.main()
