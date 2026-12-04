from rest_framework.permissions import BasePermission


def eh_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


class IsDonoOuAdmin(BasePermission):
    """Só quem criou a tarefa (ou um admin) pode editar ou apagar."""

    def has_object_permission(self, request, view, obj):
        return eh_admin(request.user) or obj.dono == request.user


class IsDonoOuResponsavelOuAdmin(BasePermission):
    """O responsável também pode mudar o estado da tarefa."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        return eh_admin(user) or obj.dono == user or obj.responsavel == user
