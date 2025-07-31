# apps/_accounts_user/models.py

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.validators import RegexValidator
from .managers import CustomUserManager


class User(AbstractBaseUser, PermissionsMixin):
    """
    Modèle utilisateur personnalisé avec compte, email et téléphone comme champs principaux
    Authentification via (compte, password)
    """

    # Identifiant principal pour l'authentification
    compte = models.CharField(
        _('compte'),
        max_length=150,
        unique=True,
        help_text=_('Requis. 150 caractères ou moins. Lettres, chiffres et @/./+/-/_ uniquement.'),
        validators=[
            RegexValidator(
                regex=r'^[\w.@+-]+$',
                message=_(
                    'Entrez un compte valide. Il ne peut contenir que des lettres, des chiffres et les caractères @/./+/-/_.')
            )
        ],
        error_messages={
            'unique': _("Un utilisateur avec ce compte existe déjà."),
        },
    )

    # Email obligatoire
    email = models.EmailField(
        _('adresse email'),
        unique=True,
        error_messages={
            'unique': _("Un utilisateur avec cet email existe déjà."),
        },
    )

    # Téléphone obligatoire
    phone = models.CharField(
        _('numéro de téléphone'),
        max_length=20,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message=_("Entrez un numéro de téléphone valide.")
            )
        ],
        error_messages={
            'unique': _("Un utilisateur avec ce numéro de téléphone existe déjà."),
        },
    )

    # Photo facultative
    photo = models.ImageField(
        _('photo de profil'),
        upload_to='users/photos/',
        blank=True,
        null=True
    )

    created_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_users',
        verbose_name=_('créé par'),
        help_text=_('Utilisateur qui a créé ce compte')
    )

    # Champs standards Django
    first_name = models.CharField(_('prénom'), max_length=150, blank=True)
    last_name = models.CharField(_('nom'), max_length=150, blank=True)

    is_staff = models.BooleanField(
        _('statut équipe'),
        default=False,
        help_text=_('Designates whether the user can log into this admin site.'),
    )

    is_active = models.BooleanField(
        _('actif'),
        default=True,
        help_text=_(
            'Designates whether this user should be treated as active. '
            'Unselect this instead of deleting accounts.'
        ),
    )

    date_joined = models.DateTimeField(_('date d\'inscription'), default=timezone.now)

    is_email_verified = models.BooleanField(_('email vérifié'), default=False)
    is_phone_verified = models.BooleanField(_('téléphone vérifié'), default=False)

    # Configuration du modèle
    objects = CustomUserManager()

    USERNAME_FIELD = 'compte'
    REQUIRED_FIELDS = ['email', 'phone']

    class Meta:
        verbose_name = _('utilisateur')
        verbose_name_plural = _('utilisateurs')
        db_table = 'accounts_user'
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.compte}"

    def get_full_name(self):
        """
        Return the first_name plus the last_name, with a space in between.
        """
        full_name = '%s %s' % (self.first_name, self.last_name)
        return full_name.strip()

    def get_short_name(self):
        """Return the short name for the user."""
        return self.first_name

    @property
    def has_profile_complete(self):
        """Vérifie si le profil utilisateur est complet"""
        return bool(self.first_name and self.last_name and self.email and self.phone)

    def assign_role(self, role):
        """Attribue un rôle à l'utilisateur"""
        from .services import RoleService
        RoleService.assign_role(self, role)

    def get_role(self):
        """Retourne le rôle de l'utilisateur"""
        from .services import RoleService
        return RoleService.get_user_role(self)

    def get_role_display_name(self):
        """Retourne le nom affichable du rôle"""
        from .services import RoleService
        return RoleService.get_user_role_display(self)

    @property
    def is_fully_verified(self):
        """Vérifie si l'utilisateur a vérifié son email et son téléphone"""
        return self.is_email_verified and self.is_phone_verified

    def verify_email(self):
        """Marque l'email comme vérifié"""
        self.is_email_verified = True
        self.save()

    def verify_phone(self):
        """Marque le téléphone comme vérifié"""
        self.is_phone_verified = True
        self.save()

    @property
    def is_super_admin(self):
        return self.groups.filter(name='super-admin').exists()

    @property
    def is_admin(self):
        return self.groups.filter(name='admin').exists()

    @property
    def is_user_staff(self):
        return self.groups.filter(name='admin-staff').exists()

    @property
    def is_marchand(self):
        return self.groups.filter(name='marchand').exists()

    @property
    def is_vendeur(self):
        return self.groups.filter(name='vendeur').exists()

    @property
    def is_created_by_marchand(self):
        """Vérifie si l'utilisateur a été créé par un commerçant"""
        return self.created_by and self.created_by.is_marchand

    def get_creator_marchand(self):
        """Retourne le commerçant qui a créé cet utilisateur (s'il existe)"""
        if self.created_by and self.created_by.is_marchand:
            return self.created_by
        return None

    def get_created_vendeurs(self):
        """Si c'est un commerçant, retourne les vendeurs qu'il a créés"""
        if self.is_marchand:
            return self.created_users.filter(groups__name='vendeur')
        return User.objects.none()

    # Ajouter ces méthodes à la classe User :

    def can_manage_user(self, target_user):
        """
        Vérifie si l'utilisateur peut gérer un autre utilisateur
        selon la logique métier
        """
        # Super admin peut tout gérer
        if self.is_super_admin:
            return True

        # Admin peut gérer les staff (mais pas les activer/désactiver)
        if self.is_admin:
            return target_user.groups.filter(name='staff').exists()

        # Merchant peut gérer les vendeurs qu'il a créés
        if self.is_marchand:
            if target_user.groups.filter(name='vendeur').exists():
                # Soit le marchand l'a créé, soit c'est un vendeur non assigné
                return (target_user.created_by == self) or (target_user.created_by is None)
            return False

        # Un utilisateur peut se gérer lui-même
        if self == target_user:
            return True

        return False

    def assign_to_marchand(self, marchand):
        """
        Assigner cet utilisateur (vendeur) à un commerçant
        """
        if self.groups.filter(name='vendeur').exists() and marchand.is_marchand:
            self.created_by = marchand
            self.save()
            return True
        return False

    @property
    def assigned_marchand(self):
        """
        Retourne le commerçant assigné à ce vendeur
        """
        if self.groups.filter(name='vendeur').exists() and self.created_by:
            if self.created_by.is_marchand:
                return self.created_by
        return None

