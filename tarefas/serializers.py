from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from .models import Categoria, Tarefa


class UtilizadorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "is_staff"]
        read_only_fields = fields


class RegistoSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "first_name", "last_name"]

    def validate_email(self, valor):
        if valor and User.objects.filter(email__iexact=valor).exists():
            raise serializers.ValidationError("Este email já está registado.")
        return valor

    def validate_password(self, valor):
        validate_password(valor)
        return valor

    def create(self, dados):
        return User.objects.create_user(**dados)


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nome"]

    def validate_nome(self, valor):
        user = self.context["request"].user
        existe = Categoria.objects.filter(dono=user, nome__iexact=valor)
        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise serializers.ValidationError("Já tens uma categoria com este nome.")
        return valor


class TarefaSerializer(serializers.ModelSerializer):
    dono_nome = serializers.CharField(source="dono.username", read_only=True)
    responsavel_nome = serializers.CharField(source="responsavel.username", read_only=True)

    class Meta:
        model = Tarefa
        fields = [
            "id", "titulo", "descricao", "prioridade", "estado", "data_limite",
            "dono", "dono_nome", "responsavel", "responsavel_nome",
            "categoria", "criado_em", "concluida_em",
        ]
        # o estado só muda através do endpoint /estado/
        read_only_fields = ["id", "estado", "dono", "criado_em", "concluida_em"]

    def validate_titulo(self, valor):
        valor = valor.strip()
        if len(valor) < 3:
            raise serializers.ValidationError("O título deve ter pelo menos 3 caracteres.")
        return valor

    def validate_data_limite(self, valor):
        # só impede datas passadas ao criar
        if self.instance is None and valor and valor < timezone.localdate():
            raise serializers.ValidationError("A data limite não pode estar no passado.")
        return valor

    def validate_categoria(self, categoria):
        if categoria and categoria.dono != self.context["request"].user:
            raise serializers.ValidationError("Categoria inválida.")
        return categoria


class MudarEstadoSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=Tarefa.Estado.choices)
