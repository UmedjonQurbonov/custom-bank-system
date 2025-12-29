from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class User(AbstractUser):

    phone_number = models.CharField(max_length=15)
    password = models.CharField(max_length=50)

class BankAccount(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bank_account")
    passport = models.CharField(max_length=50)
    id_cart = models.CharField(max_length=16)

class Profiile(models.Model):
    bank_acc = models.OneToOneField(BankAccount, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    avatar = models.ImageField(upload_to='avatar/')

class Balance(models.Model):
    bank_acc = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    balance = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    