from rest_framework import serializers
from .models import Category, Book, CustomUser,Cart
from django.contrib.auth import get_user_model
from rest_framework.validators import UniqueValidator
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import IntegrityError

User = get_user_model()


class CategorySerializer(serializers.ModelSerializer):
    name = serializers.CharField(validators=[UniqueValidator(queryset=Category.objects.all())])
    class Meta:
        model = Category
        fields = '__all__'

class BookSerializer(serializers.ModelSerializer):
    title = serializers.CharField(validators=[UniqueValidator(queryset=Book.objects.all())])
    category = CategorySerializer()
    class Meta:
        model = Book
        fields = '__all__'


class CartSerializer(serializers.ModelSerializer):
    class Meta:
        model=Cart
        fields='__all__'

class UserSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(validators=[UniqueValidator(queryset=CustomUser.objects.all())])
    
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'password']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True},
        }


    def create(self, validated_data):
        is_admin = validated_data.pop('is_admin', False)
        email = validated_data['email'].lower()
        try:
            user = CustomUser.objects.create_user(email=email, password=validated_data['password'])
            user.is_admin = is_admin
            user.save()
            return user
        except IntegrityError:
            raise serializers.ValidationError("User with this email already exists.")