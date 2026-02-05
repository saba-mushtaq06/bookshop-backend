# Book Store API

Welcome to the Book Store API documentation. This API is built using Django and Django REST Framework to facilitate various functionalities of a book store application, including user management, catalog management, cart, and checkout processes.

## Features

- **User Management:** Users can register, login, and perform actions based on their role.
- **Book Catalog Management:** Admins can manage book categories and books.
- **Cart and Checkout:** Authenticated users can add books to their cart and complete the checkout process.
- **Stock Management:** The system tracks the available stock of each book.

## Installation

To set up the project locally, follow these steps:

1. Clone the repository:
```bash
git clone
```
2. Create a virtual environment and activate it:
```bash
python -m venv env

source venv/bin/activate
```

3. Install the required dependencies:
```bash
pip install -r requirements.txt
```
4. Apply the database migrations:
```bash
python manage.py migrate
```

5. Create a superuser account:
```bash
python manage.py createsuperuser
```

6. Start the development server:
```bash
python manage.py runserver
```
The API will be available at http://localhost:8000/api/.


7. Celery Worker
```bash
python celery -A cron_jobs worker --beat --loglevel=info
```

8. Celery Beat
```bash
celery -A cron_jobs beat --loglevel=info
```

9. Redis
```bash
redis-server
```



## API Documentation

### User Management

- `POST /api/users/`: Create a new user account.
- `POST /api/users/login/`: Authenticate a user and obtain an access token.

### Category Management

- `GET /api/categories/`: List all categories.
- `POST /api/categories/`: Create a new category (admin-only).
- `GET /api/categories/<int:pk>/`: Retrieve a category.
- `PATCH /api/categories/<int:pk>/`: Update a category (admin-only).
- `DELETE /api/categories/<int:pk>/`: Delete a category (admin-only).

### Book Management

- `GET /api/books/`: List all books.
- `POST /api/books/`: Create a new book (admin-only).
- `GET /api/books/<int:pk>/`: Retrieve a book.
- `PUT /api/books/<int:pk>/`: Update a book (admin-only).
- `DELETE /api/books/<int:pk>/`: Delete a book (admin-only).

### Cart and Checkout

- `GET /api/cart/`: List the books in the user's cart.
- `POST /api/cart/`: Add a book to the user's cart.
- `DELETE /api/cart/<int:book_id>/`: Remove a book from the user's cart.
- `POST /api/checkout/`: Complete the checkout process and purchase the books in the user's cart.




