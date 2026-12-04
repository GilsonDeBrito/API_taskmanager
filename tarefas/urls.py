from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from .views import CategoriaViewSet, RegistoView, TarefaViewSet, UtilizadorViewSet

router = DefaultRouter()
router.register("tarefas", TarefaViewSet, basename="tarefa")
router.register("categorias", CategoriaViewSet, basename="categoria")
router.register("utilizadores", UtilizadorViewSet, basename="utilizador")

urlpatterns = [
    path("auth/registo/", RegistoView.as_view(), name="registo"),
    path("auth/login/", obtain_auth_token, name="login"),
    path("", include(router.urls)),
]
