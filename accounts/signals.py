from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import BankAccount, Profiile, Balance


@receiver(post_save, sender=BankAccount)
def create_profile_and_balance(sender, instance, created, **kwargs):
    if created:
        Profiile.objects.create(
            bank_acc=instance.user,
            first_name='',
            last_name=''
        )
        Balance.objects.create(
            bank_acc=instance.user,
            balance=0.00
        )

from .models import BankAccount, Balance

@receiver(post_save, sender=BankAccount)
def create_balance(sender, instance, created, **kwargs):
    if created:
        Balance.objects.create(bank_acc=instance.user, balance=0)        