from django.conf import settings
from django.db import models

# Create your models here.
class Booking(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=200)
    guest = models.IntegerField()
    date = models.DateField()
    menu_item = models.ForeignKey(
        'Menu',
        on_delete=models.SET_NULL,
        related_name='bookings',
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.name
    
class Menu(models.Model):
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    inventory = models.IntegerField()

    def __str__(self):
        return f"{self.title} : {self.price}"
    
