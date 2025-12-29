from rest_framework import status, generics
from rest_framework import viewsets, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import viewsets, permissions
from .serializers import UserSerializer, BankAccountSerializer, ProfileUpdateSerializer
from .models import *

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        

        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Пользователь успешно зарегистрирован',
            'user': serializer.data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            }
        }, status=status.HTTP_201_CREATED)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get('refresh_token')
        
        if not refresh_token:
            return Response({
                'error': 'Необходимо указать refresh_token'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response({
                'message': 'Успешный выход'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': 'Неверный или истекший токен'
            }, status=status.HTTP_400_BAD_REQUEST)


class IdentificationView(generics.CreateAPIView):
    queryset = BankAccount.objects.all()
    serializer_class = BankAccountSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        user = request.user
        if BankAccount.objects.filter(user=user).exists():
            return Response({
                'error': 'Банковский аккаунт уже существует для этого пользователя'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        data = {
            'passport': request.data.get('passport'),
            'id_cart': request.data.get('id_cart')
        }
        
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        bank_account = serializer.save(user=user)
        
        return Response({
            'message': 'Идентификация успешно пройдена',
            'data': BankAccountSerializer(bank_account).data
        }, status=status.HTTP_201_CREATED)


class GetCartIdView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            bank_account = BankAccount.objects.get(user=request.user)
            return Response({
                'cart_id': bank_account.id_cart
            }, status=status.HTTP_200_OK)
        except BankAccount.DoesNotExist:
            return Response({
                'error': 'Банковский аккаунт не найден'
            }, status=status.HTTP_404_NOT_FOUND)


class GetPassportIdView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            bank_account = BankAccount.objects.get(user=request.user)
            return Response({
                'passport_id': bank_account.passport
            }, status=status.HTTP_200_OK)
        except BankAccount.DoesNotExist:
            return Response({
                'error': 'Банковский аккаунт не найден'
            }, status=status.HTTP_404_NOT_FOUND)


class SoftDeleteUserView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save()
        
        return Response({
            'message': 'Пользователь успешно деактивирован'
        }, status=status.HTTP_200_OK)


class BankAccountDetailView(generics.RetrieveAPIView):
    serializer_class = BankAccountSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return BankAccount.objects.get(user=self.request.user)
        except BankAccount.DoesNotExist:
            return None

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance is None:
            return Response({
                'error': 'Банковский аккаунт не найден'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class ProfileUpdate(generics.UpdateAPIView):
    queryset = Profiile.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ProfileUpdateSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_object(self):
        user = self.request.user

        # 1️⃣ Сначала убедимся, что у пользователя есть BankAccount
        bank_account, created_bank = BankAccount.objects.get_or_create(
            user=user,
            defaults={
                'passport': '',  # или можно оставить пустым / request.data.get('passport')
                'id_cart': ''
            }
        )

        # 2️⃣ Получаем или создаём Profiile, связанный с этим BankAccount
        profile, created_profile = Profiile.objects.get_or_create(bank_acc=bank_account)

        # 3️⃣ Автоматически создаём Balance для пользователя, если ещё нет
        Balance.objects.get_or_create(bank_acc=user, defaults={'balance': 0})

        return profile
