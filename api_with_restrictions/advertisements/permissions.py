from rest_framework import permissions

class IsOwnerOrAdminOrReadOnly(permissions.BasePermission):
    """
    Кастомное разрешение:
    - Читать могут все.
    - Изменять и удалять может только автор объявления или администратор.
    """

    def has_object_permission(self, request, view, obj):
        # Если это безопасный запрос (GET, HEAD или OPTIONS) - разрешаем доступ
        if request.method in permissions.SAFE_METHODS:
            return True

        # Если это запрос на изменение/удаление (PUT, PATCH, DELETE):
        # Разрешаем, если пользователь — автор объявления ИЛИ если он админ (is_staff)
        return obj.creator == request.user or request.user.is_staff