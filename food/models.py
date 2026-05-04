from django.db import models

# Create your models here.
class Item(models.Model):

    def __str__(self):
        return self.name
    
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    price = models.IntegerField()
    imag = models.CharField(max_length=500,default= "https://metropizza.com.au/wp-content/uploads/2023/06/food-placeholder.jpeg")
    
