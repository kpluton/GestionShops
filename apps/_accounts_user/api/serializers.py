# apps/_accounts_user/api/serializers.py
from django.contrib.auth.models import Group
from rest_framework import serializers
from apps._accounts_user.models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializer pour la lecture des utilisateurs"""
    nom = serializers.CharField(source='first_name', required=False, min_length=2)
    prenom = serializers.CharField(source='last_name', required=False)

    # Ajoutez ce champ pour sérialiser les groupes de l'utilisateur
    roles = serializers.StringRelatedField(source='groups', many=True)

    class Meta:
        model = User
        fields = [
            'id', 'compte', 'email', 'phone', 'nom', 'prenom',
            'photo', 'date_joined', 'is_email_verified', 'is_phone_verified',
            'is_active', 'is_staff', 'roles'
        ]
        read_only_fields = [
            'id', 'date_joined', 'is_email_verified', 'is_phone_verified', 'roles'
        ]


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création d'utilisateurs"""
    nom = serializers.CharField(source='first_name', required=False, min_length=2)
    prenom = serializers.CharField(source='last_name', required=False)
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    # Utilisez 'source' pour mapper le champ 'role' du sérialiseur
    # au champ 'groups' du modèle.
    role = serializers.SlugRelatedField(
        many=True,
        slug_field='name',  # La clé ici : DRF utilise le nom du groupe pour la recherche
        queryset=Group.objects.all(),
        source='groups'
    )

    class Meta:
        model = User
        fields = [
            'compte', 'email', 'phone', 'password', 'password_confirm',
            'nom', 'prenom', 'photo', 'role'
        ]
        extra_kwargs = {
            'role': {'required': False}
        }

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "Les mots de passe ne correspondent pas."})
        return attrs

    def create(self, validated_data):
        # Récupérez et retirez les champs sensibles des données validées
        password = validated_data.pop('password')
        validated_data.pop('password_confirm')

        request = self.context.get('request')
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            validated_data['created_by'] = request.user

        user = User.objects.create_user(**validated_data, password=password)

        # La relation 'groups' sera présente dans validated_data grâce à `source`
        groups_data = validated_data.pop('groups', [])

        # Ajoutez l'utilisateur aux groupes spécifiés
        if groups_data:
            user.groups.set(groups_data)

        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour la mise à jour des utilisateurs (sans mot de passe)"""
    nom = serializers.CharField(source='first_name', required=False, min_length=2)
    prenom = serializers.CharField(source='last_name', required=False)

    class Meta:
        model = User
        fields = [
            'nom', 'prenom'
            # Retirer compte, email, phone pour éviter les problèmes de validation d'unicité
            # Si tu veux les inclure, il faut implémenter une validation personnalisée
        ]

    def update(self, instance, validated_data):
        # Mise à jour personnalisée pour éviter les validateurs d'unicité automatiques
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class UserChangePhotoSerializer(serializers.ModelSerializer):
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


class UserChangePasswordSerializer(serializers.Serializer):
    """Serializer pour le changement de mot de passe"""
    new_password = serializers.CharField(required=True, write_only=True, min_length=8)
    new_password2 = serializers.CharField(required=True, write_only=True, min_length=8)

    def validate_new_password2(self, value):
        new_password = self.initial_data.get('new_password')
        if new_password and value != new_password:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas")
        return value


class UserDetailSerializer(serializers.ModelSerializer):
    nom = serializers.CharField(source='first_name', read_only=True)
    prenom = serializers.CharField(source='last_name', read_only=True)

    # Ajoutez ce champ pour sérialiser les groupes de l'utilisateur
    roles = serializers.StringRelatedField(source='groups', many=True)
    created_by_compte = serializers.CharField(
        source='created_by.compte',
        read_only=True,
        allow_null=True
    )
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'compte', 'email', 'phone', 'nom', 'prenom', 'roles'
            'photo', 'date_joined', 'is_email_verified', 'is_phone_verified',
            'is_active', 'is_staff', 'created_by_compte', 'created_by_name'
        ]
        read_only_fields = [
            'id', 'date_joined', 'is_email_verified', 'is_phone_verified',
            'created_by_compte', 'roles'
        ]

    def get_created_by_name(self, obj):
        if obj.created_by:
            return f"{obj.created_by.first_name} {obj.created_by.last_name}".strip()
        return None
