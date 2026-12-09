import unittest
from app import create_app, db

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:', 'SECRET_KEY': 'test-only', 'ADMIN_EMAIL': 'admin@vitalis.com', 'ADMIN_PASSWORD': 'test-password', 'SESSION_COOKIE_SECURE': False})
        self.client = self.app.test_client()

    def login(self, email='admin@vitalis.com', password='test-password'):
        return self.client.post('/auth/login', json={'email': email, 'password': password})

    def test_guia_crud(self):
        c = self.client
        self.assertEqual(c.get('/').status_code, 200)
        self.assertEqual(c.get('/health').status_code, 200)
        self.assertEqual(c.get('/pacientes').status_code, 401)
        self.assertEqual(self.login().status_code, 200)
        self.assertEqual(c.get('/pacientes').json, [])
        data = {'ci':'DEMO-1','nombre':'Paciente ficticio','telefono':'70000000','fecha_nacimiento':'2000-05-10'}
        r = c.post('/pacientes', json=data); self.assertEqual(r.status_code, 201)
        url = '/pacientes/' + str(r.json['id'])
        self.assertEqual(c.get(url).status_code, 200)
        self.assertEqual(c.get('/pacientes/99999').status_code, 404)
        self.assertEqual(c.post('/pacientes', json=[]).status_code, 400)
        self.assertEqual(c.post('/pacientes', json=data).status_code, 409)
        data['nombre'] = 'Paciente actualizado'
        self.assertEqual(c.put(url, json=data).json['nombre'], data['nombre'])
        self.assertEqual(c.delete(url).status_code, 200)
        self.assertEqual(c.delete(url).status_code, 404)
        self.assertEqual(c.post('/auth/logout').status_code, 200)
        self.assertEqual(c.get('/pacientes').status_code, 401)

    def test_roles(self):
        c = self.client
        self.login()
        roles = c.get('/auth/roles').json
        rid = next(r['id'] for r in roles if r['nombre']=='recepcionista')
        self.assertEqual(c.post('/auth/register',json={'nombre':'Demo','email':'demo@example.test','password':'demo-password','rol_id':rid}).status_code,201)
        c.post('/auth/logout')
        self.assertEqual(self.login('demo@example.test','demo-password').status_code,200)
        self.assertEqual(c.post('/medicos',json={}).status_code,403)
        self.assertEqual(c.get('/estadisticas/resumen').status_code,403)

if __name__ == '__main__':
    unittest.main()
