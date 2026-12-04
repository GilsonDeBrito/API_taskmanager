from django.conf import settings
from django.db import models


class Categoria(models.Model):
    """Cada utilizador cria as suas próprias categorias."""

    nome = models.CharField(max_length=80)
    dono = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="categorias"
    )

    class Meta:
        ordering = ["nome"]
        unique_together = ("dono", "nome")

    def __str__(self):
        return self.nome


class Tarefa(models.Model):
    class Prioridade(models.TextChoices):
        BAIXA = "BAIXA", "Baixa"
        MEDIA = "MEDIA", "Média"
        ALTA = "ALTA", "Alta"

    class Estado(models.TextChoices):
        PENDENTE = "PENDENTE", "Pendente"
        EM_PROGRESSO = "EM_PROGRESSO", "Em progresso"
        CONCLUIDA = "CONCLUIDA", "Concluída"

    titulo = models.CharField(max_length=150)
    descricao = models.TextField(blank=True)
    prioridade = models.CharField(max_length=10, choices=Prioridade.choices, default=Prioridade.MEDIA)
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDENTE)
    data_limite = models.DateField(null=True, blank=True)

    dono = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tarefas_criadas"
    )
    responsavel = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="tarefas_atribuidas",
    )
    categoria = models.ForeignKey(
        Categoria, on_delete=models.SET_NULL, null=True, blank=True, related_name="tarefas"
    )

    criado_em = models.DateTimeField(auto_now_add=True)
    concluida_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-criado_em"]

    def __str__(self):
        return self.titulo
