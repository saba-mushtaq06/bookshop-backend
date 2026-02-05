from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from datetime import timedelta

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email

class Category(models.Model):
    name = models.CharField(max_length=100)
    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=100)
    year_published = models.IntegerField()
    author_name = models.CharField(max_length=100)
    price_usd = models.DecimalField(max_digits=6, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    copies_in_stock = models.IntegerField()
    available_on = models.DateTimeField()



    def __str__(self):
        return self.title

class Cart(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='cart')
    books = models.ManyToManyField(Book, related_name='carts')
    created_at = models.DateTimeField(auto_now_add=True)

    def add_book(self, book):
        if book.copies_in_stock > 0:
            self.books.add(book)
            book.save()
        else:
            raise ValueError(f'{book.title} is out of stock')

    def remove_book(self, book):
        self.books.remove(book)
        book.copies_in_stock += 1
        book.save()

    def expire_cart(self):
        expired_books = self.books.filter(
            carts__created_at__lte=timezone.now() - timedelta(minutes=5)
        )
        for book in expired_books:
            self.remove_book(book)
        if not self.books.exists():
            self.delete()

    def __str__(self):
        return f"Cart for {self.user.email}"