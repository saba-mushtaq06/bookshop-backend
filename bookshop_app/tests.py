from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Category, CustomUser ,Book ,Cart
from django.utils import timezone
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

#--- CATEGORY TEST CASES
class CategoryViewSetTestCase(APITestCase):
    def test_list_categories_for_all_users(self):

        """Test that the list of categories is returned correctly"""
        
        Category.objects.create(name='Fiction')
        Category.objects.create(name='Non-Fiction')

        user = CustomUser.objects.create_user(email='user@example.com', password='password')
        self.client.force_authenticate(user=user)

        url = reverse('category-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(len(response.data), 2)
        self.assertIn('Fiction', [category['name'] for category in response.data])
        self.assertIn('Non-Fiction', [category['name'] for category in response.data])

    def test_create_category_admin(self):

        """Test that an admin user can create a new category"""

        admin_user = CustomUser.objects.create_superuser(email='admin@example.com', password='password')

        self.client.force_authenticate(user=admin_user)
        response = self.client.post(reverse('category-list'), {'name': 'Science'})

        self.assertEqual(response.status_code, 201)

        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(Category.objects.first().name, 'Science')

    def test_create_category_non_admin(self):

        """Test that a non-admin user cannot create a new category"""

        user = CustomUser.objects.create_user(email='user@example.com', password='password')

        self.client.force_authenticate(user=user)
        response = self.client.post(reverse('category-list'), {'name': 'Science'})

        self.assertEqual(response.status_code, 403)

        self.assertEqual(Category.objects.count(), 0)

    def test_update_category_admin(self):

        """Test that an admin user can update an existing category"""

        category = Category.objects.create(name='Fiction')

        admin_user = CustomUser.objects.create_superuser(email='admin@example.com', password='password')

        self.client.force_authenticate(user=admin_user)
        response = self.client.put(reverse('category-detail', args=[category.id]), {'name': 'Non-Fiction'})

        self.assertEqual(response.status_code, 200)

        updated_category = Category.objects.get(id=category.id)
        self.assertEqual(updated_category.name, 'Non-Fiction')


    def test_update_category_non_admin(self):

        """Test that a non-admin user cannot update an existing category"""

        category = Category.objects.create(name='Fiction')

        user = CustomUser.objects.create_user(email='user@example.com', password='password')

        self.client.force_authenticate(user=user)
        response = self.client.put(reverse('category-detail', args=[category.id]), {'name': 'Non-Fiction'})

        self.assertEqual(response.status_code, 403)

        updated_category = Category.objects.get(id=category.id)
        self.assertEqual(updated_category.name, 'Fiction')


    def test_delete_category_admin(self):

        """Test that an admin user can delete an existing category"""

        category = Category.objects.create(name='Fiction')

        admin_user = CustomUser.objects.create_superuser(email='admin@example.com', password='password')

        self.client.force_authenticate(user=admin_user)
        response = self.client.delete(reverse('category-detail', args=[category.id]))

        self.assertEqual(response.status_code, 204)

        self.assertEqual(Category.objects.count(), 0)


    def test_delete_category_non_admin(self):

        """Test that a non-admin user cannot delete an existing category"""

        category = Category.objects.create(name='Fiction')

        user = CustomUser.objects.create_user(email='user@example.com', password='password')

        self.client.force_authenticate(user=user)
        response = self.client.delete(reverse('category-detail', args=[category.id]))

        self.assertEqual(response.status_code, 403)

        self.assertEqual(Category.objects.count(), 1)
        
#---------BOOK TEST CASES

class BookViewSetTest(APITestCase):

    def setUp(self):

        """Set up the test environment"""

        self.admin_user = CustomUser.objects.create_superuser(email='admin@example.com', password='adminpassword')
        self.client.force_authenticate(user=self.admin_user)

        self.category = Category.objects.create(name='Test Category')

        self.category = Category.objects.create(name='Test Category')
        self.book_data = {
            'title': 'Test Book',
            'year_published': 2022,
            'author_name': 'Test Author',
            'price_usd': 10.00,
            'category': self.category,
            'copies_in_stock': 10,
            'available_on': timezone.now()
        }

    def test_list_books(self):

        """Test that the list of books is returned correctly"""

        url = reverse('book-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_book(self):

        """Test that a single book can be retrieved correctly"""

        book = Book.objects.create(**self.book_data)
        url = reverse('book-detail', kwargs={'pk': book.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_book_as_non_admin(self):

        """Test that a non-admin user cannot create a new book"""

        self.client.force_authenticate(user=None)
        user = CustomUser.objects.create_user(email='user@example.com', password='userpassword')
        self.client.force_authenticate(user=user)

        category = Category.objects.create(name='Test Category')

        self.book_data['category'] = category.id

        url = reverse('book-list')
        response = self.client.post(url, self.book_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_book_as_admin(self):

        """Test that an admin user can update an existing book"""

        book = Book.objects.create(**self.book_data)
        update_data = {'title': 'Updated Book Title'}
        url = reverse('book-detail', kwargs={'pk': book.id})
        response = self.client.patch(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_book_as_non_admin(self):

        """Test that a non-admin user cannot update an existing book"""

        book = Book.objects.create(**self.book_data)
        self.client.force_authenticate(user=None)
        user = CustomUser.objects.create_user(email='user@example.com', password='userpassword')
        self.client.force_authenticate(user=user)
        update_data = {'title': 'Updated Book Title'}
        url = reverse('book-detail', kwargs={'pk': book.id})
        response = self.client.patch(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_book_as_admin(self):

        """Test that an admin user can delete an existing book"""

        book = Book.objects.create(**self.book_data)
        url = reverse('book-detail', kwargs={'pk': book.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_book_as_non_admin(self):

        """Test that a non-admin user cannot delete an existing book"""

        book = Book.objects.create(**self.book_data)
        self.client.force_authenticate(user=None)
        user = CustomUser.objects.create_user(email='user@example.com', password='userpassword')
        self.client.force_authenticate(user=user)
        url = reverse('book-detail', kwargs={'pk': book.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

#------ CART TEST CASES        

class CartListTestCase(APITestCase):

    def setUp(self):

        """Set up the test environment"""

        self.user = CustomUser.objects.create_user(email='test@example.com', password='testpassword')
        self.client.force_authenticate(user=self.user)

        self.cart = Cart.objects.create(user=self.user)

        self.category = Category.objects.create(name='Test Category')
        self.book = Book.objects.create(
            title='Test Book',
            year_published=2022,
            author_name='Test Author',
            price_usd=10.00,
            category=self.category,
            copies_in_stock=1,
            available_on=timezone.now()
        )

    def test_add_book_to_cart(self):

        """Test that a user can add a book to their cart"""

        url = reverse('cart-list')
        data = {'book_id': [self.book.id]}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.user.cart.books.count(), 1)

    def test_add_out_of_stock_book_to_cart(self):

        """Test that a user cannot add an out-of-stock book to their cart"""

        self.book.copies_in_stock = 0
        self.book.save()
        url = reverse('cart-list')
        data = {'book_id': [self.book.id]}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_remove_book_from_cart(self):

        """Test that a user can remove a book from their cart"""

        self.user.cart.books.add(self.book)
        url = reverse('cart-detail', kwargs={'pk': self.book.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.user.cart.books.count(), 0)

    def test_remove_nonexistent_book_from_cart(self):

        """Test that a user cannot remove a book that is not in their cart"""

        url = reverse('cart-detail', kwargs={'pk': self.book.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

#--------- CHECKOUT TEST CASES       

class CheckoutViewSetTest(APITestCase):

    def setUp(self):

        """Set up the test environment"""

        self.user = CustomUser.objects.create_user(email='test@example.com', password='testpassword')
        self.client.force_authenticate(user=self.user)

        self.category = Category.objects.create(name='Test Category')
        self.book = Book.objects.create(
            title='Test Book',
            year_published=2022,
            author_name='Test Author',
            price_usd=10.00,
            category=self.category,
            copies_in_stock=1,
            available_on=timezone.now()
        )
        self.cart = Cart.objects.create(user=self.user)

    def test_checkout_with_empty_cart(self):

        """Test that a user cannot checkout with an empty cart"""

        url = reverse('checkout-list')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    def test_successful_checkout(self):
        
        """Test that a user can successfully checkout with items in their cart"""

        self.user.cart.books.add(self.book)

        url = reverse('checkout-list')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.book.refresh_from_db()
        self.assertEqual(self.book.copies_in_stock, 0)

        self.assertEqual(self.user.cart.books.count(), 0)

        with self.assertRaises(Cart.DoesNotExist):
            self.user.cart.refresh_from_db()



#------ USER REGISTRATION AND LOGIN

class UserCreateViewTest(APITestCase):

    """Test cases for the UserCreateView"""

    def test_create_user(self):
        """Test that a user can be created successfully"""
        User = get_user_model()  
        url = reverse('user_create')
        data = {'email': 'test@example.com', 'password': 'testpassword'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='test@example.com').exists())

    def test_create_user_with_existing_email(self):

        """Test that a user cannot be created with an existing email"""

        User = get_user_model() 
        User.objects.create_user(email='existing@example.com', password='existingpassword')
        url = reverse('user_create')
        data = {'email': 'existing@example.com', 'password': 'testpassword'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(email='test@example.com').exists())


class UserLoginViewTest(APITestCase):

    def test_login_with_valid_credentials(self):

        """Test that a user can log in with valid credentials"""

        User = get_user_model()  
        user = User.objects.create_user(email='test@example.com', password='testpassword')
        url = reverse('user_login')
        data = {'email': 'test@example.com', 'password': 'testpassword'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertEqual(response.data['message'], 'User logged in successfully')

    def test_login_with_invalid_credentials(self):

        """Test that a user cannot log in with invalid credentials"""
        
        User = get_user_model()  
        User.objects.create_user(email='test@example.com', password='testpassword')
        url = reverse('user_login')
        data = {'email': 'test@example.com', 'password': 'wrongpassword'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid email or password.')