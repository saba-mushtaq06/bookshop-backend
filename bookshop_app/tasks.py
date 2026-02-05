from celery import shared_task
from .models import Cart

@shared_task
def process_expired_carts():
    print("CronJob Dispatched")
    carts = Cart.objects.all()
    for cart in carts:
        cart.expire_cart()





        