# config/settings/test.py

from .dev import *

# Utiliser une base de données en mémoire pour les tests
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Désactiver les validations de mot de passe pour faciliter les tests
AUTH_PASSWORD_VALIDATORS = []
