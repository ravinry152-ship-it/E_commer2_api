from django.contrib import admin
from .models import Product, Order , SalesReport , Chackout
# Register your models here.
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(SalesReport)
admin.site.register(Chackout)