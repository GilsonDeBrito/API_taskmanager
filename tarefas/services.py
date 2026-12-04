"""Regras de negócio das tarefas (fora das views)."""
from django.db.models import Count
from django.utils import timezone

from .models import Tarefa


class ErroNegocio(Exception):
    pass


# estado atual -> estados para onde pode ir
TRANSICOES = {
    Tarefa.Estado.PENDENTE: [Tarefa.Estado.EM_PROGRESSO],
    Tarefa.Estado.EM_PROGRESSO: [Tarefa.Estado.PENDENTE, Tarefa.Estado.CONCLUIDA],
    Tarefa.Estado.CONCLUIDA: [Tarefa.Estado.PENDENTE],
}


def mudar_estado(tarefa, novo_estado):
    permitidos = TRANSICOES[tarefa.estado]
    if novo_estado not in permitidos:
        raise ErroNegocio(
            f"Não é possível passar de {tarefa.estado} para {novo_estado}."
        )

    tarefa.estado = novo_estado
    if novo_estado == Tarefa.Estado.CONCLUIDA:
        tarefa.concluida_em = timezone.now()
    else:
        tarefa.concluida_em = None
    tarefa.save()
    return tarefa


def resumo_tarefas(queryset):
    """Conta as tarefas por estado e quantas estão atrasadas."""
    contagem = dict(
        queryset.order_by().values_list("estado").annotate(total=Count("id"))
    )
    atrasadas = (
        queryset.exclude(estado=Tarefa.Estado.CONCLUIDA)
        .filter(data_limite__lt=timezone.localdate())
        .count()
    )
    return {
        "pendentes": contagem.get(Tarefa.Estado.PENDENTE, 0),
        "em_progresso": contagem.get(Tarefa.Estado.EM_PROGRESSO, 0),
        "concluidas": contagem.get(Tarefa.Estado.CONCLUIDA, 0),
        "atrasadas": atrasadas,
    }
