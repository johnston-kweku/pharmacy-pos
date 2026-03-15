from django.db import models
from user.models import User
from django.db.models import Sum
from django.core.exceptions import ValidationError

# Create your models here.
class Drug(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)

    wholesale_price = models.DecimalField(max_digits=10, decimal_places=2)
    retail_price = models.DecimalField(max_digits=10, decimal_places=2)

    inventory = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
    def is_in_stock(self, quantity):
        return self.inventory >= quantity
    
    def reduce_stock(self, quantity):
        if quantity > self.inventory:
            raise ValueError("Not enough stock available.")
        self.inventory -= quantity
        self.save()

    def add_stock(self, quantity):
        self.inventory += quantity
        self.save()

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.retail_price < self.wholesale_price:
            raise ValidationError("Retail price cannot be less than wholesale price.")
        
    def get_price_for_user(self, user):
        if user.role == user.Role.WHOLESALER:
            return self.wholesale_price
        elif user.role == user.Role.RETAILER:
            return self.retail_price
        else:
            return None

class Customer(models.Model):
    name = models.CharField(max_length=100, unique=False)
    number = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.name} {self.number}"
    
    
class Sale(models.Model):
    seller = models.ForeignKey('user.User', on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def update_total(self):
        total = self.saleitem_set.aggregate(
            total=Sum('subtotal')
        )['total'] or 0

        self.total_amount = total
        self.save(update_fields=['total_amount'])


    def __str__(self):
        return f"Sale #{self.id}  by {self.seller.username}"
    

class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE)
    drug = models.ForeignKey(Drug, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price_at_sale = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    def clean(self):
        if self.pk:
            old_item = SaleItem.objects.get(pk=self.pk)
            quantity_difference = self.quantity - old_item.quantity
        else:
            quantity_difference = self.quantity

        if quantity_difference > 0 and self.drug.inventory < quantity_difference:
            raise ValidationError("Not enough stock available")

    


    def save(self, *args, **kwargs):
        self.full_clean()  

        if not self.price_at_sale:
            if self.sale.seller.role == "WHOLESALER":
                self.price_at_sale = self.drug.wholesale_price
            else:
                self.price_at_sale = self.drug.retail_price

        self.subtotal = self.price_at_sale * self.quantity

        if self.pk:
            old_item = SaleItem.objects.get(pk=self.pk)
            quantity_difference = self.quantity - old_item.quantity
        else:
            quantity_difference = self.quantity

        self.drug.inventory -= quantity_difference
        self.drug.save()

        super().save(*args, **kwargs)
        self.sale.update_total()


class StockEntry(models.Model):
    drug = models.ForeignKey(Drug, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    added_by = models.ForeignKey('user.User', on_delete=models.CASCADE)
    date_added = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.drug.inventory += self.quantity
        self.drug.save()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name_plural = 'Stock Entries'


