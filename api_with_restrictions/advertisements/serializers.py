from django.contrib.auth.models import User
from rest_framework import serializers

from advertisements.models import Advertisement, AdvertisementStatusChoices


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name',
                  'last_name',)


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""

    creator = UserSerializer(
        read_only=True,
    )

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator',
                  'status', 'created_at', 'updated_at') # добавил updated_at для полноты

    def create(self, validated_data):
        """Метод для создания"""

        # Простановка значения поля создатель по-умолчанию.
        # Текущий пользователь является создателем объявления
        # изменить или переопределить его через API нельзя.
        # обратите внимание на `context` – он выставляется автоматически
        # через методы ViewSet.
        # само поле при этом объявляется как `read_only=True`
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        """Метод для валидации. Вызывается при создании и обновлении."""

        request = self.context.get('request')
        user = request.user

        # Определяем, какой статус будет у объявления после сохранения.
        # Если статус передан явно, берем его. 
        # Если это частичное обновление (PATCH) без передачи статуса, берем старый статус из self.instance.
        # В остальных случаях (создание без явного статуса) статус по умолчанию — OPEN.
        if 'status' in data:
            status = data['status']
        elif self.instance:
            status = self.instance.status
        else:
            status = AdvertisementStatusChoices.OPEN

        # Валидируем количество только если объявление сохраняется со статусом OPEN
        if status == AdvertisementStatusChoices.OPEN:
            # Считаем текущие открытые объявления пользователя
            queryset = Advertisement.objects.filter(
                creator=user, 
                status=AdvertisementStatusChoices.OPEN
            )
            
            # Если это обновление существующего объявления, исключаем его из подсчета,
            # чтобы не блокировать сохранение, если мы просто редактируем текст.
            if self.instance:
                queryset = queryset.exclude(id=self.instance.id)
                
            open_ads_count = queryset.count()
            
            # Математическое условие: если объявлений $10$ или больше, кидаем ошибку
            if open_ads_count >= 10:
                raise serializers.ValidationError(
                    {"status": "У вас не может быть больше 10 открытых объявлений."}
                )

        return data