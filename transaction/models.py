from django.db import models
from accounts.models import User, BankAccount

class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ("withdraw", "withdraw"),
        ("deposit","deposit"),
    )
    SOURCE_TYPES = (
        ("card", "Card"),
        ("wallet", "Wallet"),
    )
    bank_acc = models.ForeignKey(BankAccount, on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=20,  choices=TRANSACTION_TYPES)
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES)
    amount = models.IntegerField()
    status = models.CharField(default="success", max_length=20)
    current_balance = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    




