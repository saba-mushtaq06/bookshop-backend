from rest_framework import generics, permissions
from .models import Category, Book, Cart
from .serializers import (
    CategorySerializer, BookSerializer, UserSerializer, CartSerializer
)
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.generics import CreateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework.authentication import TokenAuthentication
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt  
from django.http import JsonResponse
import json
from django.db import transaction
from rest_framework import viewsets
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.generics import CreateAPIView


# ----------- USER REGISTRATION AND LOGIN -----------#

class UserCreateView(CreateAPIView):

    serializer_class = UserSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        Token.objects.create(user=user)


class UserLoginView(APIView):

    authentication_classes = [TokenAuthentication]

    def post(self, request, *args, **kwargs):
        email = request.data.get('email')
        password = request.data.get('password')

        user = authenticate(request, email=email, password=password)
        if user is None:
            return Response({'error': 'Invalid email or password.'}, status=status.HTTP_401_UNAUTHORIZED)

        token, created = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'message': 'User logged in successfully'})


# ----------- CATEGORY -----------#

class CategoryViewSet(viewsets.ModelViewSet):

    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
       
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAdminUser]
        else:
            permission_classes = [permissions.AllowAny]
        return [permission() for permission in permission_classes]
    
    

# ----------- BOOK -----------#

class BookViewSet(viewsets.ModelViewSet):

    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def get_permissions(self):

        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAdminUser]
        else:
            permission_classes = [permissions.AllowAny]
        return [permission() for permission in permission_classes]


# ----------- CART -----------#

class CartViewSet(viewsets.ModelViewSet):

    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    def list(self, request, *args, **kwargs):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(cart)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        book_ids = request.data.get('book_id', [])

        out_of_stock_books = []
        added_books = []

        for book_id in book_ids:
            try:
                book = Book.objects.get(id=book_id)
            except Book.DoesNotExist:
                continue
            if book.copies_in_stock > 0:
                if cart.books.filter(id=book_id).exists():
                    continue  
                cart.add_book(book)
                added_books.append(book)
            else:
                out_of_stock_books.append(book)

        if out_of_stock_books:
            return Response({'error': f"The following books are out of stock: {', '.join([book.title for book in out_of_stock_books])}"}, status=status.HTTP_400_BAD_REQUEST)

        if not added_books:
            return Response({'error': "No valid books were added to the cart."}, status=status.HTTP_400_BAD_REQUEST)

        cart.expire_cart()
        return Response({'message': 'Books added to cart.'}, status=status.HTTP_201_CREATED)


    def destroy(self, request, *args, **kwargs):
        try:
            book = Book.objects.get(id=kwargs['pk'])
        except Book.DoesNotExist:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)

        cart, _ = Cart.objects.get_or_create(user=request.user)
        if book in cart.books.all():
            cart.remove_book(book)
            cart.expire_cart()
            return Response({'message': 'Book removed from cart'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Book not in cart'}, status=status.HTTP_400_BAD_REQUEST)

# ----------- CHECKOUT -----------#

class CheckoutViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        books = cart.books.all()

        if not books:
            return Response({'error': 'Your cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            with transaction.atomic():
                for book in books:
                    book.copies_in_stock -= 1
                    book.save()

                cart.books.clear()
                cart.delete()

        except Exception as e:
            return Response({'error': f'An error occurred: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'message': 'Checkout successful'}, status=status.HTTP_200_OK)

#------------ SEND DATA IN DB ------------
@csrf_exempt
def bulk_create(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            instances = []
            for item in data:
                instance = Book(
                    title=item['title'],
                    year_published=item['year_published'],
                    author_name=item['author_name'],
                    price_usd=item['price_usd'],
                    category_id=item['category'], 
                    copies_in_stock=item['copies_in_stock'],
                    available_on=item['available_on']
                )
                instances.append(instance)
            Book.objects.bulk_create(instances)
            return JsonResponse({'message': 'Bulk data added successfully'}, status=201)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    else:
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)