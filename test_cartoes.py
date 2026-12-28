"""Regressões do gerador em diretório descartável, sem rede nem dados reais."""
import json
import os
import runpy
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

script = Path(__file__).resolve().with_name("cartoes.py")


class Cartoes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        Path("404.html").write_text('<title>Site</title><link rel="icon">')
        Path("boot.js").write_text('publishableKey:"teste"')
        Path("previas.json").write_text(json.dumps({f"obra/{i}": "base" for i in range(101)}))
        Path("base").mkdir()
        Path("base/index.html").write_text(''.join(
            f'<meta property="og:{key}" content="Exemplo">' for key in ("title","description","image")))
        Path("portal.json").write_text('{"items":[]}')
        self.code = "post-1234abcd"
        self.art = Path("arte", self.code + ".jpg")

    def generate(self, title=None, target="#biblioteca"):
        links = [dict(slug=c, title=c, target="#"+c, kind="permanent")
                 for c in ("inicio", "noticias", "indica")]
        links.append(dict(slug='livros-livro',title='Livros',target='#livros',kind='list'))
        if title:
            links.append(dict(slug=self.code, title=title, target=target, kind="campaign"))

        def fake(cmd, **kwargs):
            if cmd[0]=='node':
                return json.dumps([dict(name='Nova',key='nova',unit='volumes',volumes=[dict(number=1,work=dict(id='t1',kind='Livro')),dict(number=2,work=dict(id='t2',kind='Livro'))])]).encode()
            if 'works?' in cmd[-1]:
                return json.dumps([dict(id='t1',kind='Livro',collected=True),dict(id='t2',kind='Livro',collected=True)]).encode()
            if cmd[-1].endswith("rpc/ng_public_cards"):
                return json.dumps(dict(links=links, edits={})).encode()
            return b"[]"

        with patch("subprocess.check_output", fake), patch.object(sys, "argv", ["cartoes.py", ".", "portal.json"]), redirect_stdout(StringIO()):
            runpy.run_path(str(script))

    def test_serie_sem_pagina(self):
        self.generate()
        result = json.loads(Path('catalogo.json').read_text())
        self.assertIn('livros-livro', result['codes'])
        self.assertNotIn('#obra/series:nova',result['routes'])
        self.assertIn('inicio',result['codes'])

    def test_serie_com_pagina_no_segundo_volume(self):
        previas = json.loads(Path('previas.json').read_text())
        previas['obra/t2'] = 'base'
        Path('previas.json').write_text(json.dumps(previas))
        self.generate()
        detail = json.loads(Path('detalhes.json').read_text())
        card = next(v for v in detail.values() if v[5:6] == ['#obra/series:nova'])
        self.assertEqual(card[6], {'t1':1, 't2':2})

    def test_retirada_e_reaprovacao(self):
        self.generate("Pauta de teste")
        approved = self.art.read_bytes()
        generic = Path("arte/inicio.jpg").read_bytes()
        self.assertNotEqual(approved, generic)
        self.generate("Pauta de teste", "#obra/1")
        self.assertTrue(self.art.read_bytes() == generic)
        self.generate("Pauta de teste")
        fixed = [Path("arte", s+".jpg") for s in ("noticias", "indica", "acervo-videos")]
        before = [p.read_bytes() for p in fixed]
        self.generate()
        for p in ("catalogo.json", "detalhes.json"):
            self.assertNotIn(self.code, Path(p).read_text())
        self.assertEqual(Path(self.code, "index.html").read_bytes(), Path("404.html").read_bytes())
        self.assertTrue(self.art.read_bytes() == generic, "a imagem da pauta retirada ficou pública")
        self.assertTrue([p.read_bytes() for p in fixed] == before)
        self.generate("Pauta de teste")
        self.assertTrue(self.art.read_bytes() == approved)

    def test_arte_anterior_ausente_do_catalogo(self):
        self.art.parent.mkdir()
        self.art.write_bytes(b"anterior")
        duplicate = Path("arte/post-1234abcd-2.jpg")
        duplicate.write_bytes(b"anterior")
        self.generate()
        self.assertTrue(duplicate.read_bytes() == Path("arte/inicio.jpg").read_bytes())
        self.assertTrue(self.art.read_bytes() == Path("arte/inicio.jpg").read_bytes(), "imagem órfã")
