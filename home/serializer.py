from rest_framework import serializers
from home.models import (
    CustomUser,
    EmailOTP,
    Category,
    Product,
    #ProductImage,
    ProductVariant,
    ProductVariantImage,
    CartItem,
    Cart,
    Wishlist,
    WishlistItem,
    Order,
    Payment
)
from django.contrib.auth import get_user_model




class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'role']


User = get_user_model()
 
class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField()
    confirm_password = serializers.CharField()
    role = serializers.ChoiceField(choices=CustomUser.ROLE_CHOICES)

    def validate(self,data):
        if data['username']:
            if User.objects.filter(username = data['username']).exists():
                raise serializers.ValidationError("user name allredy exists")

        if data['email']:
            if User.objects.filter(email = data['email']).exists():
                 raise serializers.ValidationError("Email name allredy exists")
               
        if data['confirm_password']:
            if data['password'] != data['confirm_password']:
                 raise serializers.ValidationError(" password not match")
               
            
        return data




class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()




class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = '__all__'



# class ProductImageSerializer(serializers.ModelSerializer):
#     image = serializers.ImageField(use_url=True)
    
#     class Meta:
#         model = ProductImage
#         fields = ['id', 'image']


# variant

class ProductVariantImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariantImage
        fields = ['id', 'image']


class ProductVariantSerializer(serializers.ModelSerializer):
    images = ProductVariantImageSerializer(many=True, read_only=True)

    class Meta:
        model = ProductVariant
        fields = ['id', 'product', 'color', 'images']
        read_only_fields = ['product']


#main product

class ProductSerializer(serializers.ModelSerializer):
    seller = serializers.CharField(source='seller.username', read_only=True)
    #images = ProductImageSerializer(many=True, read_only=True) 
    category_name = serializers.CharField(source='category.name', read_only=True) 

    #variant fetching 
    color_variants = ProductVariantSerializer(source='variants', many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'category_name', 'name', 'brand', 'price',
            'is_available', 'stock_quantity', 'description', 'color_variants', 'seller', 'created_at' # 'images', 'color',
        ]
        read_only_fields = ['seller']



#cart

class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    variant_color = serializers.CharField(source='variant.color', read_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'variant', 'product_name', 'variant_color', 'quantity', 'added_at']

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'user', 'items', 'created_at']


#Wishlist

class WishlistItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    variant_color = serializers.CharField(source='variant.color', read_only=True)

    class Meta:
        model = WishlistItem
        fields = ['id', 'product', 'variant', 'product_name', 'variant_color', 'added_at']

class WishlistSerializer(serializers.ModelSerializer):
    items = WishlistItemSerializer(many=True, read_only=True)

    class Meta:
        model = Wishlist
        fields = ['id', 'user', 'items', 'created_at']




#payment 


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = "__all__"

class OrderSerializer(serializers.ModelSerializer):
    payment = PaymentSerializer(read_only=True)

    class Meta:
        model = Order
        fields = "__all__"
