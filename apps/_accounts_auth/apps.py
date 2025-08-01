# apps/_accounts_auth/apps.py

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AccountsUserConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps._accounts_auth'
    verbose_name = _('Gestion des _accounts_auth')
