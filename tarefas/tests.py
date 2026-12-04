from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Categoria, Tarefa


class BaseTestCase(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana", password="Senha#Forte123")
        self.rui = User.objects.create_user("rui", password="Senha#Forte123")
        self.admin = User.objects.create_user("admin", password="Senha#Forte123", is_staff=True)
        self.tarefa = Tarefa.objects.create(titulo="Estudar Django", dono=self.ana)

    def autenticar(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")


class AutenticacaoTests(BaseTestCase):
    def test_registo_e_login(self):
        dados = {"username": "novo", "password": "Outra#Senha456", "email": "novo@mail.com"}
        resposta = self.client.post("/api/auth/registo/", dados)
        self.assertEqual(resposta.status_code, 201)

        resposta = self.client.post("/api/auth/login/", {"username": "novo", "password": "Outra#Senha456"})
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("token", resposta.data)

    def test_password_fraca(self):
        resposta = self.client.post("/api/auth/registo/", {"username": "x", "password": "123"})
        self.assertEqual(resposta.status_code, 400)

    def test_sem_token(self):
        self.assertEqual(self.client.get("/api/tarefas/").status_code, 401)


class TarefaTests(BaseTestCase):
    def test_criar_tarefa_define_dono(self):
        self.autenticar(self.ana)
        resposta = self.client.post("/api/tarefas/", {"titulo": "Fazer README", "prioridade": "ALTA"})
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.data["dono"], self.ana.id)
        self.assertEqual(resposta.data["estado"], "PENDENTE")

    def test_titulo_curto(self):
        self.autenticar(self.ana)
        resposta = self.client.post("/api/tarefas/", {"titulo": "ab"})
        self.assertEqual(resposta.status_code, 400)

    def test_data_limite_no_passado(self):
        self.autenticar(self.ana)
        ontem = timezone.localdate() - timedelta(days=1)
        resposta = self.client.post("/api/tarefas/", {"titulo": "Tarefa", "data_limite": str(ontem)})
        self.assertEqual(resposta.status_code, 400)

    def test_utilizador_nao_ve_tarefas_de_outro(self):
        self.autenticar(self.rui)
        self.assertEqual(self.client.get(f"/api/tarefas/{self.tarefa.id}/").status_code, 404)
        self.assertEqual(self.client.get("/api/tarefas/").data["count"], 0)

    def test_admin_ve_todas(self):
        self.autenticar(self.admin)
        self.assertEqual(self.client.get("/api/tarefas/").data["count"], 1)

    def test_categoria_de_outro_utilizador(self):
        categoria_rui = Categoria.objects.create(nome="Casa", dono=self.rui)
        self.autenticar(self.ana)
        resposta = self.client.post("/api/tarefas/", {"titulo": "Limpar", "categoria": categoria_rui.id})
        self.assertEqual(resposta.status_code, 400)

    def test_filtro_por_estado(self):
        Tarefa.objects.create(titulo="Outra", dono=self.ana, estado=Tarefa.Estado.CONCLUIDA)
        self.autenticar(self.ana)
        resposta = self.client.get("/api/tarefas/?estado=concluida")
        self.assertEqual(resposta.data["count"], 1)


class ResponsavelTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.tarefa.responsavel = self.rui
        self.tarefa.save()

    def test_responsavel_ve_e_muda_estado(self):
        self.autenticar(self.rui)
        self.assertEqual(self.client.get(f"/api/tarefas/{self.tarefa.id}/").status_code, 200)
        resposta = self.client.post(f"/api/tarefas/{self.tarefa.id}/estado/", {"estado": "EM_PROGRESSO"})
        self.assertEqual(resposta.status_code, 200)

    def test_responsavel_nao_apaga_nem_edita(self):
        self.autenticar(self.rui)
        self.assertEqual(self.client.delete(f"/api/tarefas/{self.tarefa.id}/").status_code, 403)
        self.assertEqual(
            self.client.patch(f"/api/tarefas/{self.tarefa.id}/", {"titulo": "Novo título"}).status_code, 403
        )


class EstadoTests(BaseTestCase):
    def test_transicao_invalida(self):
        self.autenticar(self.ana)
        resposta = self.client.post(f"/api/tarefas/{self.tarefa.id}/estado/", {"estado": "CONCLUIDA"})
        self.assertEqual(resposta.status_code, 400)

    def test_concluir_preenche_data(self):
        self.autenticar(self.ana)
        self.client.post(f"/api/tarefas/{self.tarefa.id}/estado/", {"estado": "EM_PROGRESSO"})
        resposta = self.client.post(f"/api/tarefas/{self.tarefa.id}/estado/", {"estado": "CONCLUIDA"})
        self.assertEqual(resposta.status_code, 200)
        self.assertIsNotNone(resposta.data["concluida_em"])

    def test_resumo(self):
        self.autenticar(self.ana)
        resposta = self.client.get("/api/tarefas/resumo/")
        self.assertEqual(resposta.data["pendentes"], 1)
        self.assertEqual(resposta.data["concluidas"], 0)


class UtilizadorTests(BaseTestCase):
    def test_lista_so_para_admin(self):
        self.autenticar(self.ana)
        self.assertEqual(self.client.get("/api/utilizadores/").status_code, 403)
        self.autenticar(self.admin)
        self.assertEqual(self.client.get("/api/utilizadores/").status_code, 200)

    def test_me(self):
        self.autenticar(self.ana)
        self.assertEqual(self.client.get("/api/utilizadores/me/").data["username"], "ana")
