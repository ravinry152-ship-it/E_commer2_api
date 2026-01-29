from rest_framework import serializers
from . models import Product ,Order , SalesReport, Chackout
from  django.contrib.auth.models import User

class ProductSerializer(serializers.ModelSerializer):
    class  Meta :
        model = Product
        fields = '__all__'

class OderSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    user_name = serializers.CharField(
        source='user.username',
        read_only=True
    )

    class Meta:
        model = Order
        fields = [
            "id",
            "product",
            "product_id",
            "user_name",
            "order_qty",
            "order_price",
            "order_datetime",
           
        ]
        read_only_fields = ["id", "order_datetime"]

    def create(self, validated_data):
        product_id = validated_data.pop("product_id")

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise serializers.ValidationError({
                "product_id": "Product not found"
            })

        order = Order.objects.create(
            product=product,
            user=self.context["request"].user,
            **validated_data
        )
        return order

    def create(self, validated_data):
        product_id = validated_data.pop("product_id")
        product = Product.objects.get(id=product_id)
        return Order.objects.create(product=product, **validated_data)
class SalesReportSerializer(serializers.ModelSerializer) :
     class Meta :
      model = SalesReport
      fields = '__all__'

class ChackoutSerializer(serializers.ModelSerializer)   :
    class Meta :
        model = Chackout
        fields = "__all__"
           