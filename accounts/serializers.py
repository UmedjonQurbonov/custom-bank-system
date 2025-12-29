from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import BankAccount, Profiile, Balance
import re

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField(max_length=15)
    password = serializers.CharField(write_only=True, max_length=50)

    class Meta:
        model = User
        fields = ['id', 'username', 'phone_number', 'password']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def validate_phone_number(self, value):
        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("Этот номер телефона уже зарегистрирован.")
        if not re.match(r'^\+?\d{10,15}$', value):
            raise serializers.ValidationError("Некорректный формат номера телефона.")
        
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data.get('username', validated_data['phone_number']),
            phone_number=validated_data['phone_number'],
            password=validated_data['password']
        )
        return user


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profiile
        fields = ["id","first_name", "last_name", "avatar"]
    



class BalanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Balance
        fields = ['balance']


class BankAccountSerializer(serializers.ModelSerializer):

    class Meta:
        model = BankAccount
        fields = ['id', 'passport', 'id_cart']
        extra_kwargs = {
            'passport': {'write_only': True},
            'id_cart': {'write_only': True},
        }

    def validate_id_cart(self, value):
        if not re.match(r'^\d{16}$', value):
            raise serializers.ValidationError("Номер карты должен состоять из 16 цифр.")
        return value

    def get_user_info(self, obj):
        return {
            'id': obj.user.id,
            'username': obj.user.username,
            'phone_number': obj.user.phone_number
        }

    def to_representation(self, instance):
        representation = super().to_representation(instance)

        representation['user'] = {
            'id': instance.user.id,
            'username': instance.user.username,
            'phone_number': instance.user.phone_number
    }

        try:
        # instance это BankAccount, профайл связан через bank_acc=BankAccount
            profile = Profiile.objects.get(bank_acc=instance)
            representation['profile'] = {
                'first_name': profile.first_name,
                'last_name': profile.last_name,
                'avatar': profile.avatar.url if profile.avatar else None
        }
        except Profiile.DoesNotExist:
            representation['profile'] = None
    
        try:
            balance = Balance.objects.get(bank_acc=instance.user)
            representation['balance'] = str(balance.balance)
        except Balance.DoesNotExist:
            representation['balance'] = None
        
        return representation
