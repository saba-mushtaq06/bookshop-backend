from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    BookViewSet,
    CartViewSet,
    CheckoutViewSet,
    UserCreateView,
    UserLoginView,
    bulk_create,
)

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'books', BookViewSet, basename='book')
router.register(r'cart', CartViewSet, basename='cart')
router.register(r'checkout', CheckoutViewSet, basename='checkout')

urlpatterns = [
    path('users/', UserCreateView.as_view(), name='user_create'),
    path('users/login/', UserLoginView.as_view(), name='user_login'),
    path('bulk-create/', bulk_create, name='bulk_create'),
] + router.urls