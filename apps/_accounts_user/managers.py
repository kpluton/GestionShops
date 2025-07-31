# apps/_accounts_user/managers.py

from django.contrib.auth.base_user import BaseUserManager
from django.utils.translation import gettext_lazy as _


class CustomUserManager(BaseUserManager):
    """
    Custom user model manager where compte (username) is the unique identifier
    for authentication instead of email.
    """

    def create_user(self, compte, email, phone, password, **extra_fields):
        """
        Create and save a User with the given compte, email, phone and password.
        """
        if not compte:
            raise ValueError(_('Le compte doit être défini'))
        if not email:
            raise ValueError(_('L\'email doit être défini'))
        if not phone:
            raise ValueError(_('Le téléphone doit être défini'))

        email = self.normalize_email(email)
        user = self.model(compte=compte, email=email, phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, compte, email, phone=None, password=None, **extra_fields):
        """
        Create and save a SuperUser with the given compte, email, phone and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        return self.create_user(compte, email, phone, password, **extra_fields)

