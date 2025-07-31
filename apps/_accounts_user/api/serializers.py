# apps/_accounts_user/api/serializers.py

from rest_framework import serializers
from apps._accounts_user.models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializer pour la lecture des utilisateurs"""

    class Meta:
        model = User
        fields = [
            'id', 'compte', 'email', 'phone', 'first_name', 'last_name',
            'photo', 'date_joined', 'is_email_verified', 'is_phone_verified',
            'is_active', 'is_staff'
        ]
        read_only_fields = [
            'id', 'date_joined', 'is_email_verified', 'is_phone_verified'
        ]


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création d'utilisateurs"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            'compte', 'email', 'phone', 'password', 'password_confirm',
            'first_name', 'last_name', 'photo'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas")
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')

        request = self.context.get('request')
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            validated_data['created_by'] = request.user

        user = User.objects.create_user(**validated_data, password=password)
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour la mise à jour des utilisateurs (sans mot de passe)"""

    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'photo'
            # Retirer compte, email, phone pour éviter les problèmes de validation d'unicité
            # Si tu veux les inclure, il faut implémenter une validation personnalisée
        ]


    def update(self, instance, validated_data):
        # Mise à jour personnalisée pour éviter les validateurs d'unicité automatiques
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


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
    created_by_compte = serializers.CharField(
        source='created_by.compte',
        read_only=True,
        allow_null=True
    )
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'compte', 'email', 'phone', 'first_name', 'last_name',
            'photo', 'date_joined', 'is_email_verified', 'is_phone_verified',
            'is_active', 'is_staff', 'created_by_compte', 'created_by_name'
        ]
        read_only_fields = [
            'id', 'date_joined', 'is_email_verified', 'is_phone_verified',
            'created_by_compte'
        ]

    def get_created_by_name(self, obj):
        if obj.created_by:
            return f"{obj.created_by.first_name} {obj.created_by.last_name}".strip()
        return None

