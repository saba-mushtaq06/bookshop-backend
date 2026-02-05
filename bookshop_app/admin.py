from django.contrib import admin
from .models import Category, Book, CustomUser , Cart

admin.site.register(Category)
admin.site.register(Book)
admin.site.register(CustomUser)
admin.site.register(Cart)
