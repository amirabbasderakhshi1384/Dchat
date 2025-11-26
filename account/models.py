from django.db import models
from django.contrib.auth.models import AbstractUser


class Account(AbstractUser):
    """_summary_

    Args:
        AbstractUser (_type_): _description_

    Returns:
        _type_: _description_
    """
    email = models.EmailField(("email address"), unique=True)
    username = models.CharField(max_length=30, unique=True)

    USERNAME_FIELD = "email" 
    REQUIRED_FIELDS = ["username"]  

    def __str__(self):
        return self.email

        