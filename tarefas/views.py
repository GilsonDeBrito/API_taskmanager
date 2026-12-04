from django.contrib.auth.models import User
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import Categoria, Tarefa
from .permissions import IsDonoOuAdmin, IsDonoOuResponsavelOuAdmin, eh_admin
from .serializers import (
    CategoriaSerializer, MudarEstadoSerializer, RegistoSerializer,
    TarefaSerializer, UtilizadorSerializer,
)
from .services import ErroNegocio


class RegistoView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegistoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"username": user.username, "token": token.key}, status=201)


class UtilizadorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all().order_by("username")
    serializer_class = UtilizadorSerializer
    search_fields = ["username", "email"]

    def get_permissions(self):
        if self.action == "me":
            return [IsAuthenticated()]
        return [IsAdminUser()]  # listar utilizadores é só para admin

    @action(detail=False, methods=["get"])
    def me(self, request):
        return Response(UtilizadorSerializer(request.user).data)


class CategoriaViewSet(viewsets.ModelViewSet):
    serializer_class = CategoriaSerializer

    def get_queryset(self):
        return Categoria.objects.filter(dono=self.request.user)

    def perform_create(self, serializer):
        serializer.save(dono=self.request.user)


class TarefaViewSet(viewsets.ModelViewSet):
    serializer_class = TarefaSerializer
    search_fields = ["titulo", "descricao"]
    ordering_fields = ["data_limite", "criado_em", "prioridade"]

    def get_queryset(self):
        user = self.request.user
        qs = Tarefa.objects.select_related("dono", "responsavel", "categoria")

        # cada um vê as suas tarefas e as que lhe foram atribuídas
        if not eh_admin(user):
            qs = qs.filter(Q(dono=user) | Q(responsavel=user))

        params = self.request.query_params
        if params.get("estado"):
            qs = qs.filter(estado=params["estado"].upper())
        if params.get("prioridade"):
            qs = qs.filter(prioridade=params["prioridade"].upper())
        if params.get("categoria"):
            qs = qs.filter(categoria_id=params["categoria"])
        return qs

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsDonoOuAdmin()]
        if self.action == "estado":
            return [IsAuthenticated(), IsDonoOuResponsavelOuAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(dono=self.request.user)

    @action(detail=True, methods=["post"])
    def estado(self, request, pk=None):
        tarefa = self.get_object()
        serializer = MudarEstadoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.mudar_estado(tarefa, serializer.validated_data["estado"])
        except ErroNegocio as erro:
            return Response({"detail": str(erro)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self.get_serializer(tarefa).data)

    @action(detail=False, methods=["get"])
    def resumo(self, request):
        return Response(services.resumo_tarefas(self.get_queryset()))
