import tempfile
import unittest
from pathlib import Path
from app import app, init_db

class Integracao(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = app.config.copy()
        app.config.update(TESTING=True, DATABASE=str(Path(self.tmp.name)/'test.db'))
        with app.app_context(): init_db()
        self.client = app.test_client()

    def tearDown(self):
        app.config.update(self.old)
        self.tmp.cleanup()

    def post(self, url, data=None, method='POST', expected=302):
        self.client.get('/')
        with self.client.session_transaction() as s: csrf = s['csrf']
        r = self.client.open(url, method=method, data={**(data or {}),'csrf':csrf})
        self.assertEqual(r.status_code, expected)
        return r

    def conta(self, email, perfil):
        self.post('/cadastro',dict(nome=email,email=email,senha='Teste1234',perfil=perfil))
        self.post('/login',dict(email=email,senha='Teste1234'))

    def test_fluxo(self):
        for url in ('/','/index.html','/api/pets','/conteudo.html','/mapa.html','/cadastro','/ping','/static/style.css'):
            self.assertEqual(self.client.get(url).status_code,200,url)
        self.assertEqual(self.client.get('/formulario.html').status_code,302)
        self.conta('responsavel@teste.com','responsavel')
        dados = dict(nome='Rex',especie='Cão',porte='Médio',cidade='Bauru',idade='4')
        self.assertEqual(self.client.get('/formulario.html').status_code,200)
        self.post('/api/pets',dados)
        self.assertIn(b'Rex',self.client.get('/api/pets').data)
        self.assertNotIn(b'Rex',self.client.get('/api/pets?cidade=Outra').data)
        self.assertEqual(self.client.get('/mapa/1').status_code,200)
        self.assertEqual(self.client.get('/api/pets/1').status_code,200)
        self.post('/api/pets/1',{**dados,'nome':'Rex novo'},method='PUT')
        self.post('/logout')
        self.conta('outro@teste.com','responsavel')
        self.assertEqual(self.client.get('/api/pets/1').status_code,403)
        self.post('/logout')
        self.conta('adotante@teste.com','adotante')
        self.post('/api/pets/1/pedidos',{'mensagem':'Quero adotar'})
        self.post('/api/pets/1/pedidos',expected=409)
        self.assertIn(b'pendente',self.client.get('/pedidos').data)
        self.post('/logout')
        self.post('/login',dict(email='responsavel@teste.com',senha='Teste1234'))
        self.post('/api/pedidos/1',{'status':'recusado'},method='PATCH')
        self.assertIn(b'Dispon',self.client.get('/api/pets').data)
        self.post('/logout')
        self.post('/login',dict(email='adotante@teste.com',senha='Teste1234'))
        self.post('/api/pets/1/pedidos')
        self.post('/logout')
        self.post('/login',dict(email='responsavel@teste.com',senha='Teste1234'))
        self.post('/api/pedidos/2',{'status':'aceito'},method='PATCH')
        self.assertNotIn(b'Rex novo',self.client.get('/api/pets').data)
        self.assertIn(b'Rex novo',self.client.get('/meus-pets').data)

if __name__ == '__main__': unittest.main()
