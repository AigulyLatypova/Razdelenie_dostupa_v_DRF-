from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q

from advertisements.models import Advertisement, AdvertisementStatusChoices, Favorite
from advertisements.serializers import AdvertisementSerializer
from advertisements.filters import AdvertisementFilter
from advertisements.permissions import IsOwnerOrAdminOrReadOnly


class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений."""
    
    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    filterset_class = AdvertisementFilter

    def get_queryset(self):
        """
        Переопределяем queryset, чтобы правильно отображать черновики (DRAFT).
        """
        user = self.request.user
        queryset = super().get_queryset()

        if user.is_authenticated:
            if user.is_staff:
                # Админы видят вообще все объявления (включая чужие черновики)
                return queryset
            
            # Обычные авторизованные пользователи видят:
            # - Все OPEN и CLOSED объявления
            # - Свои собственные DRAFT (черновики)
            return queryset.filter(
                Q(status__in=[AdvertisementStatusChoices.OPEN, AdvertisementStatusChoices.CLOSED]) | 
                Q(creator=user)
            )
        
        # Неавторизованные пользователи видят только OPEN и CLOSED
        return queryset.filter(
            status__in=[AdvertisementStatusChoices.OPEN, AdvertisementStatusChoices.CLOSED]
        )

    def get_permissions(self):
        """Получение прав для действий."""
        
        # Для создания объявления и добавления в избранное нужно быть просто авторизованным
        if self.action in ["create", "favorite"]:
            return [IsAuthenticated()]
            
        # Для обновления и удаления нужно быть авторизованным И быть автором (или админом)
        elif self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOwnerOrAdminOrReadOnly()]
            
        # Для просмотра (list, retrieve) права не требуются
        return []

    @action(detail=True, methods=['post'])
    def favorite(self, request, pk=None):
        """
        Дополнительное задание: Добавление/удаление объявления в избранное.
        Доступно по POST-запросу на /api/advertisements/{id}/favorite/
        """
        advertisement = self.get_object()
        user = request.user

        # Проверка: нельзя добавить собственное объявление в избранное
        if advertisement.creator == user:
            return Response(
                {"detail": "Вы не можете добавить собственное объявление в избранное."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        # Пытаемся получить или создать запись в таблице избранного
        favorite_obj, created = Favorite.objects.get_or_create(user=user, advertisement=advertisement)
        
        # Если запись уже была (created == False), значит пользователь хочет убрать из избранного
        if not created:
            favorite_obj.delete()
            return Response({"detail": "Объявление удалено из избранного."}, status=status.HTTP_204_NO_CONTENT)
        
        return Response({"detail": "Объявление добавлено в избранное."}, status=status.HTTP_201_CREATED)