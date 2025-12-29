from django.urls import path
from .views import *
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.routers import DefaultRouter
from .views import *


urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('identification/', IdentificationView.as_view(), name='identification'),
    path('get_cart_id/', GetCartIdView.as_view(), name='get_cart_id'),
    path('get_passport_id/', GetPassportIdView.as_view(), name='get_passport_id'),
    path('bank_account/', BankAccountDetailView.as_view(), name='bank_account_detail'),
    path('soft_delete/', SoftDeleteUserView.as_view(), name='soft_delete_user'),
    path('update_profile', ProfileUpdate.as_view())
]