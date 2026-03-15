from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        MANAGER = 'MANAGER', 'Manager'
        WHOLESALER = 'WHOLESALER', 'Wholesaler'
        RETAILER = 'RETAILER', 'Retailer'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
    )

    def is_manager(self):
        return self.role == self.Role.MANAGER
    
    def is_wholesaler(self):
        return self.role == self.Role.WHOLESALER
    
    def is_retailer(self):
        return self.role == self.Role.RETAILER
    
    def can_create_role(self, role):
        if self.role == self.Role.ADMIN:
            return role in {
                self.Role.MANAGER,
                self.Role.WHOLESALER,
                self.Role.RETAILER,
            }
        
        if self.role == self.Role.MANAGER:
            return role in {
                self.Role.WHOLESALER,
                self.Role.RETAILER,
            }