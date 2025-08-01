# apps/_accounts_profile/api/serializers.py
from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class ProfileSerializer(serializers.ModelSerializer):
    nom = serializers.CharField(source='first_name', read_only=True)
    prenom = serializers.CharField(source='last_name', read_only=True)

    # Ajoutez ce champ pour sérialiser les groupes de l'utilisateur
    roles = serializers.StringRelatedField(source='groups', many=True)

    # C'est ici que vous définissez le format de la date
    # date_joined = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'compte', 'email', 'phone', 'nom', 'prenom',
            'photo', 'date_joined', 'is_email_verified', 'is_phone_verified',
            'is_active', 'roles'
        ]
        read_only_fields = [
            'id', 'compte', 'email', 'phone', 'date_joined',
            'is_email_verified', 'is_phone_verified', 'roles'
        ]


class ProfileUpdateSerializer(serializers.ModelSerializer):
    # "source='first_name'" indique que le champ 'nom' du sérialiseur
    # correspond au champ 'first_name' du modèle.
    nom = serializers.CharField(source='first_name', required=False, min_length=2)
    prenom = serializers.CharField(source='last_name', required=False)

    class Meta:
        model = User
        fields = [
            'nom',
            'prenom'
        ]


class ProfileChangePasswordSerializer(serializers.Serializer):
    """Serializer pour le changement de mot de passe"""
    old_password = serializers.CharField(required=True, write_only=True, min_length=5)
    new_password = serializers.CharField(required=True, write_only=True, min_length=5)
    new_password2 = serializers.CharField(required=True, write_only=True, min_length=5)

    def validate_new_password2(self, value):
        # valide new_password2 ==> value
        new_password = self.initial_data.get('new_password')
        if new_password and value != new_password:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas")
        return value


class ProfileAvatarSerializer(serializers.ModelSerializer):
    photo = serializers.ImageField(required=True)

    class Meta:
        model = User
        fields = ['photo']

    def validate_photo(self, value):
        # Validation de la taille (déjà présente)
        MAX_FILE_SIZE_MB = 5
        if value.size > MAX_FILE_SIZE_MB * 1024 * 1024:
            raise serializers.ValidationError(
                f"La taille de l'image ne doit pas dépasser {MAX_FILE_SIZE_MB}MB."
            )

        # Validation du type de fichier (ajoutée)
        VALID_IMAGE_EXTENSIONS = ['jpeg', 'jpg', 'png', 'gif']
        file_extension = value.name.split('.')[-1].lower()
        if file_extension not in VALID_IMAGE_EXTENSIONS:
            raise serializers.ValidationError(
                f"Format de fichier non valide. Formats acceptés : {', '.join(VALID_IMAGE_EXTENSIONS)}."
            )

        return value
