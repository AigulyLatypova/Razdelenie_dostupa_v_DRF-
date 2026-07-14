from django_filters import rest_framework as filters

from advertisements.models import Advertisement


class AdvertisementFilter(filters.FilterSet):
    """Фильтры для объявлений."""

    # Фильтр для даты "от и до"
    created_at = filters.DateFromToRangeFilter()
    
    # Дополнительное задание: фильтр по избранному
    is_favorite = filters.BooleanFilter(method='filter_is_favorite')

    class Meta:
        model = Advertisement
        # Указываем поля, для которых фильтры (exact match) сгенерируются автоматически
        fields = ['created_at', 'status', 'creator']

    def filter_is_favorite(self, queryset, name, value):
        """Метод для фильтрации по избранным объявлениям текущего пользователя."""
        user = self.request.user
        # Если передан параметр is_favorite=true и пользователь авторизован
        if value and user.is_authenticated:
            # Фильтруем объявления, связываясь с моделью Favorite 
            # через related_name 'favorited_by'
            return queryset.filter(favorited_by__user=user)
        return queryset