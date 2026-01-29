from django.db import models
from django.utils import timezone
from django.db.models import F
from django.db.models import Sum
from django.db.models.functions import (
    TruncDay, TruncWeek, TruncMonth, TruncYear
)
from django.contrib.auth.models import User
class Product(models.Model) :
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=5, decimal_places=2)
    Productcategory= [
        ('Fruite' , 'Fruite'),
        ('Vegetable','Vegetable'),
        ('Drink','Drink'),
        ('Meat','Meat'),
    ]
    Category = models.CharField(max_length=200,choices=Productcategory)
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='products/', blank=True, null=True)

    def reduce_stock(self, qty):
        if qty <= 0:
            raise ValueError('Quantity must be greater than 0')

        if qty > self.stock:
            raise ValueError('Not enough stock')

        self.stock -= qty
        self.save()
    def __str__(self):
        return self.name
#កាត់ស្តុក
@staticmethod
def update_sales_report(period, group_type, amount):
        report, created = SalesReport.objects.get_or_create(
            period=period,
            group_type=group_type,
            defaults={'total_price': amount}
        )

        if not created:
         SalesReport.objects.filter(pk=report.pk).update(
            total_price=F('total_price') + amount
        )
class Chackout(models.Model) :
    custommer = models.CharField(max_length=200)
    tel = models.CharField(max_length=30)
    email = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    def __str__(self):
        return self.custommer

class Order(models.Model) :
    product = models.ForeignKey(Product , on_delete=models.CASCADE)
    order_datetime = models.DateTimeField(auto_now_add=True)
    order_qty = models.IntegerField(default=1)
    order_price = models.DecimalField(max_digits=10 , decimal_places=2)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    def __str__(self) :
        return self.product.name
    def save(self, *args, **kwargs):
        is_new = self.pk is None

        if is_new:
            self.product.reduce_stock(self.order_qty)

        super().save(*args, **kwargs)

        if is_new:
            order_date = self.order_datetime.date()

            # DAY
            update_sales_report(order_date, 'day', self.order_price)

            # WEEK (Monday)
            week_start = order_date - timezone.timedelta(days=order_date.weekday())
            update_sales_report(week_start, 'week', self.order_price)

            # MONTH
            month_start = order_date.replace(day=1)
            update_sales_report(month_start, 'month', self.order_price)

            # YEAR
            year_start = order_date.replace(month=1, day=1)
            update_sales_report(year_start, 'year', self.order_price)

class SalesReport(models.Model):
    period = models.DateField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    group_type = models.CharField(max_length=10)
    def __str__(self):
        return  self.group_type+"-"+ str(self.period)
    class Meta:
        unique_together = ('period', 'group_type')

