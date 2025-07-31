# apps/_accounts_user/admin.py

from django import forms
from django.contrib import admin
from django.contrib.admin.widgets import FilteredSelectMultiple
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin, Group
from django.contrib.auth.models import Permission
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class GroupPermissionsForm(forms.ModelForm):
    """Formulaire personnalisé pour gérer les permissions de groupe"""

    # Permissions disponibles
    available_permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.all(),
        widget=FilteredSelectMultiple(_("Permissions disponibles"), False),
        required=False,
        label=_("Permissions disponibles")
    )

    # Permissions choisies
    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.all(),
        widget=FilteredSelectMultiple(_("Permissions choisies"), False),
        required=False,
        label=_("Permissions choisies")
    )

    class Meta:
        model = Group
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.pk:
            # Permissions déjà assignées au groupe
            self.fields['permissions'].initial = self.instance.permissions.all()

            # Permissions disponibles (toutes sauf celles déjà assignées)
            assigned_perms = self.instance.permissions.values_list('pk', flat=True)
            self.fields['available_permissions'].queryset = Permission.objects.exclude(
                pk__in=assigned_perms
            )
        else:
            # Nouveau groupe
            self.fields['available_permissions'].queryset = Permission.objects.all()


try:
    admin.site.unregister(Group)
except admin.sites.NotRegistered:
    pass  # Le modèle n'était pas enregistré, pas de problème


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    # ... other configurations
    filter_horizontal = ('permissions',)  # This is the key line


# Configuration de l'interface d'administration
admin.site.site_header = _("GestionShops Administration")
admin.site.site_title = _("GestionShops Admin")
admin.site.index_title = _("Administration GestionShops")


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Configuration de l'interface d'administration pour l'utilisateur personnalisé"""

    # Champs à afficher dans la liste
    list_display = (
        'compte', 'email', 'phone', 'first_name', 'last_name',
        'is_active', 'is_staff', 'is_superuser', 'is_email_verified', 'is_phone_verified',
        'created_by_display', 'date_joined'
    )

    # Champs de filtrage
    list_filter = (
        'is_active', 'is_staff', 'is_superuser', 'is_email_verified', 'is_phone_verified',
        'date_joined'
    )

    # Champs de recherche
    search_fields = ('compte', 'email', 'phone', 'first_name', 'last_name')

    # Hiérarchie de date
    date_hierarchy = 'date_joined'

    # Tri par défaut
    ordering = ('-date_joined',)

    # Configuration des fieldsets pour l'édition
    fieldsets = (
        (None, {
            'fields': ('compte', 'password')
        }),
        (_('Relations'), {
            'fields': ('created_by',)
        }),
        (_('Informations personnelles'), {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'photo')
        }),
        (_('Permissions'), {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'is_email_verified', 'is_phone_verified',
                'groups', 'user_permissions'
            )
        }),
        (_('Dates importantes'), {
            'fields': ('last_login', 'date_joined')
        }),
    )

    # Configuration pour la création d'utilisateur
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'compte', 'email', 'phone', 'password1', 'password2',
                'first_name', 'last_name', 'is_active', 'is_staff'
            )
        }),
    )

    # Champs en lecture seule
    readonly_fields = ('last_login', 'date_joined')

    # Actions personnalisées
    actions = ['activate_users', 'deactivate_users']

    def created_by_display(self, obj):
        """Affichage du créateur dans l'admin"""
        if obj.created_by:
            return obj.created_by.compte
        return "-"

    created_by_display.short_description = _('Créé par')

    def activate_users(self, request, queryset):
        """Action pour activer les utilisateurs sélectionnés"""
        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f'{updated} utilisateur(s) activé(s) avec succès.'
        )

    activate_users.short_description = _("Activer les utilisateurs sélectionnés")

    def deactivate_users(self, request, queryset):
        """Action pour désactiver les utilisateurs sélectionnés"""
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f'{updated} utilisateur(s) désactivé(s) avec succès.'
        )

    deactivate_users.short_description = _("Désactiver les utilisateurs sélectionnés")


# Configuration de l'interface d'administration
admin.site.site_header = _("GestionShops Administration")
admin.site.site_title = _("GestionShops Admin")
admin.site.index_title = _("Administration GestionShops")
