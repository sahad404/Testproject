# Django & Core
from django.contrib.auth import authenticate, get_user_model
from django.core.mail import send_mail
import random
from django.conf import settings

# REST Framework
from rest_framework import status, generics, viewsets, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser

# Authentication
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken


#import razorpay
import hmac, hashlib

from home.serializer import (
    UserSerializer,
    RegisterSerializer,
    LoginSerializer,
    CategorySerializer,
    ProductSerializer,
    #ProductImageSerializer,
    ProductVariantImageSerializer,
    ProductVariantSerializer,
    CartSerializer,
    CartItemSerializer,
    WishlistSerializer,
    WishlistItemSerializer
)

from home.models import (
    CustomUser,
    EmailOTP,
    Category,
    Product,
    #ProductImage,
    ProductVariantImage,
    ProductVariant,
    Cart,
    CartItem,
    Wishlist,
    WishlistItem,
    Order,
    Payment
    
)



User = get_user_model()



def generate_otp():
    return str(random.randint(1000, 9999))

def send_otp_email(email, otp):
    subject = "Your OTP Code"
    message = f"Your OTP is: {otp}"
    send_mail(subject, message, 'no-reply@example.com', [email])


User = get_user_model()


class RegisterAPI(APIView):

    permission_classes = [AllowAny]


    def post(self,request):
        _data = request.data
        serializer = RegisterSerializer(data = _data)

        if not serializer.is_valid():
            return Response({'message':serializer.errors}, status=status.HTTP_404_NOT_FOUND)

        data = serializer.validated_data
        otp = generate_otp()

        # Save data temporarily to EmailOTP model
        EmailOTP.objects.create(
            email=data['email'],
            username=data['username'],
            password=data['password'],  # store plain for now
            role=data['role'],
            otp_code=otp
        )

        send_otp_email(data['email'], otp)

        return Response({'message': 'OTP sent to email', 'otp': otp}, status=status.HTTP_200_OK)


User = get_user_model()

class VerifyOTP(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        otp = request.data.get('otp')


        try:
            otp_entry = EmailOTP.objects.filter( otp_code=otp).latest('created_at')
        except EmailOTP.DoesNotExist:
            return Response({'error': 'Invalid OTP'}, status=400)

        if otp_entry.is_expired():
            # Delete expired OTP and create a brand new one
            email = otp_entry.email
            username = otp_entry.username
            password = otp_entry.password
            role = otp_entry.role
            
            # Delete the expired entry
            otp_entry.delete()
            
            # Create a new OTP entry
            new_otp = generate_otp()
            new_otp_entry = EmailOTP.objects.create(
                email=email,
                username=username,
                password=password,
                role=role,
                otp_code=new_otp
            )
            
            send_otp_email(email, new_otp)
            return Response({
                'error': 'OTP expired', 
                'message': 'New OTP sent to your email'
            }, status=status.HTTP_400_BAD_REQUEST)
        

        # Create user
        user = User.objects.create_user(
            username=otp_entry.username,
            email=otp_entry.email,
            password=otp_entry.password,
            role=otp_entry.role

        )

        EmailOTP.objects.filter(email=otp_entry.email).delete()  

        return Response({'message': 'User registered successfully'}, status=201)



User = get_user_model()


class LoginAPI(APIView):
    permission_classes = [AllowAny]
    

    def post(self,request):
        _data = request.data
        serializer = LoginSerializer(data = _data)

        if not serializer.is_valid():
            return Response({'message' : serializer.errors}, status=status.HTTP_404_NOT_FOUND)
        

        user = authenticate(username= serializer.data['username'], password= serializer.data['password'])


        if not user:
            return Response({'message': "invalid"}, status=status.HTTP_404_NOT_FOUND)

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)

        user_data = UserSerializer(user).data

        return Response({
            'message': 'login successfull',
            'access': access_token,
            'refresh': str(refresh), 
            'user': user_data
            
            }, status=status.HTTP_200_OK)




# for demo in production use bd/redis
otp_storage = {}
verified_users = {}


class ForgotPassword(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "email not registerd"}, status=status.HTTP_400_BAD_REQUEST)

        otp = random.randint(1000, 9999)
        otp_storage[otp] = email


        send_mail(

             "password rest otp",
             f"otp is {otp}",
             "noreply@example.com",
             [email],
        )

        return Response({"message": "otp sent to email", "otp":otp}, status=status.HTTP_200_OK)



class ResetPasswordVerify(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        otp = request.data.get("otp")

        try:
            otp = int(otp)
        except (TypeError, ValueError):
            return Response({"error": "Invalid OTP format"}, status=status.HTTP_400_BAD_REQUEST)

        email = otp_storage.get(otp)
        if not email:
            return Response({"error": "Invalid or expired OTP"}, status=status.HTTP_400_BAD_REQUEST)

        # Mark user as verified
        verified_users[email] = True

        # cleanup otp (not needed after verification)
        otp_storage.pop(otp, None)

        return Response({"message": "OTP verified"}, status=status.HTTP_200_OK)



class ResetPassword(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        new_password = request.data.get("new_password")
        confirm_password = request.data.get("confirm_password")

        if not new_password or not confirm_password:
            return Response({"error": "Both password fields required"}, status=status.HTTP_400_BAD_REQUEST)

        if new_password != confirm_password:
            return Response({"error": "Passwords do not match"}, status=status.HTTP_400_BAD_REQUEST)

        # get the first verified user
        if not verified_users:
            return Response({"error": "OTP verification required"}, status=status.HTTP_400_BAD_REQUEST)

        email = list(verified_users.keys())[0]  # take the verified user
        try:
            user = User.objects.get(email=email)
            user.set_password(new_password)
            user.save()

            # cleanup
            verified_users.pop(email, None)

            return Response({"message": "Password reset successful"}, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_400_BAD_REQUEST)



class ChangePassword(APIView):
    
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")
        confirm_password = request.data.get("confirm_password")


        user = request.user


        if not user.check_password(old_password):
            return Response({"error": "old password is incorrect"}, status=400)
        
        if new_password != confirm_password:
            return Response({"error": "password not match"}, status=400)


        user.set_password(new_password)
        user.save()

        return Response({"mesagge": "password changed succesfully"}, status=200)






class category(APIView):
    permission_classes = [IsAdminUser]  # Default permission for all methods
    
    def get_permissions(self):
        """
        Allow anyone to GET, but only admin for other methods
        """
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdminUser()]


    def get(self, request):
        objcategory = Category.objects.all()
        serializer = CategorySerializer(objcategory, many = True)
        return Response(serializer.data)
    
    def post(self, request):
        data = request.data
        serializer = CategorySerializer(data = data)
        if serializer.is_valid():
            serializer.save()
            return Response(" Category added sucsesfully")
        return Response(serializer.errors)
    
    def put(self, request):
        data = request.data
        obj = Category.objects.get(id = data['id'])
        serializer = CategorySerializer(obj,data = data, partial = False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)


    def delete(self, request):
        data = request.data
        obj = Category.objects.get(id = data['id'])
        obj.delete()
        return Response({'Category deleted'})








class ProductView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True, context={'request': request})
        return Response(serializer.data)

    def post(self, request):
        serializer = ProductSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            product = serializer.save(seller=request.user)

            # # ✅ Handle multiple images correctly
            # for img in request.FILES.getlist('images'):
            #     ProductImage.objects.create(product=product, image=img)

            return Response({"message": "Product added successfully"}, status=201)
        return Response(serializer.errors, status=400)

    def put(self, request, pk=None):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=404)

        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    def patch(self, request, pk=None):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

        # ✅ Step 1: Handle normal product fields (like name, price, etc.)
        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()

            # # ✅ Step 2: Add new images (if any)
            # new_images = request.FILES.getlist("new_images")
            # if new_images:
            #     for img in new_images:
            #         ProductImage.objects.create(product=product, image=img)

            # ✅ Step 3: Replace existing image (if requested)
            # replace_image_id = request.data.get("replace_image_id")
            # new_image_file = request.FILES.get("replace_image_file")

            # if replace_image_id and new_image_file:
            #     try:
            #         image_obj = ProductImage.objects.get(pk=replace_image_id, product=product)
            #         image_obj.image.delete(save=False)  # delete old file from storage
            #         image_obj.image = new_image_file
            #         image_obj.save()
            #     except ProductImage.DoesNotExist:
            #         return Response({"error": "Image to replace not found"}, status=status.HTTP_404_NOT_FOUND)

            # ✅ Step 4: Return full updated product data
            return Response(ProductSerializer(product, context={"request": request}).data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk=None):
        try:
            product = Product.objects.get(pk=pk)
            product.delete()
            return Response({'message': 'Product deleted successfully'})
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=404)


# image delete separate

class ProductImageDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        """Delete a single photo by its ID"""
        try:
            image = ProductImage.objects.get(pk=pk, product__seller=request.user)
        except ProductImage.DoesNotExist:
            return Response({"error": "Image not found"}, status=status.HTTP_404_NOT_FOUND)

        image.delete()
        return Response({"message": "Image deleted"}, status=status.HTTP_204_NO_CONTENT)



#variant 

class ProductVariantView(APIView):
    permission_classes = [IsAuthenticated]

    # Get all variants (or filter by product)
    def get(self, request, product_id=None):
        if product_id:
            variants = ProductVariant.objects.filter(product__id=product_id)
        else:
            variants = ProductVariant.objects.all()

        serializer = ProductVariantSerializer(variants, many=True, context={'request': request})
        return Response(serializer.data)

    # Create a new variant with multiple images
    def post(self, request, product_id):
        try:
            product = Product.objects.get(pk=product_id, seller=request.user)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=404)

        color = request.data.get('color')
        if not color:
            return Response({"error": "Color is required"}, status=400)

        variant = ProductVariant.objects.create(product=product, color=color)

        images = request.FILES.getlist('images')
        for img in images:
            ProductVariantImage.objects.create(variant=variant, image=img)

        serializer = ProductVariantSerializer(variant, context={'request': request})
        return Response(serializer.data, status=201)

    def patch(self, request, variant_id):
        try:
            variant = ProductVariant.objects.get(pk=variant_id, product__seller=request.user)
        except ProductVariant.DoesNotExist:
            return Response({"error": "Variant not found"}, status=404)

        color = request.data.get('color', None)
        if color:
            variant.color = color
            variant.save()

        new_images = request.FILES.getlist('new_images')
        for img in new_images:
            ProductVariantImage.objects.create(variant=variant, image=img)

        
            # ✅ Step 3: Replace existing image (if requested)
        replace_image_id = request.data.get("replace_image_id")
        new_image_file = request.FILES.get("replace_image_file")

        if replace_image_id and new_image_file:
            try:
                # Fix: Use 'variant' instead of 'product' in the filter
                image_obj = ProductVariantImage.objects.get(pk=replace_image_id, variant=variant)
                image_obj.image.delete(save=False)  # delete old file from storage
                image_obj.image = new_image_file
                image_obj.save()
            except ProductVariantImage.DoesNotExist:
                return Response({"error": "Image to replace not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductVariantSerializer(variant, context={'request': request})
        return Response(serializer.data, status=200)

    # DELETE - delete variant and all its images
    def delete(self, request, variant_id):
        try:
            variant = ProductVariant.objects.get(pk=variant_id, product__seller=request.user)
        except ProductVariant.DoesNotExist:
            return Response({"error": "Variant not found"}, status=404)

        # Delete all images from storage
        for img in variant.images.all():
            img.image.delete(save=False)
        variant.delete()
        return Response({"message": "Variant deleted successfully"}, status=204)



# variantimage delete separate

class VariantImageDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        """Delete a single photo by its ID"""
        try:
            image = ProductVariantImage.objects.get(pk=pk, variant__product__seller=request.user)
        except ProductVariantImage.DoesNotExist:
            return Response({"error": "Image not found"}, status=status.HTTP_404_NOT_FOUND)

        image.delete()
        return Response({"message": "Image deleted"}, status=status.HTTP_204_NO_CONTENT)





class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

class AddToCartView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        product_id = request.data.get('product')
        variant_id = request.data.get('variant')
        quantity = int(request.data.get('quantity', 1))

        if not product_id and not variant_id:
            return Response({"error": "Product or variant required"}, status=400)

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product_id=product_id,
            variant_id=variant_id,
            defaults={'quantity': quantity}
        )
        if not created:
            item.quantity += quantity
            item.save()

        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def delete(self, request, item_id):
        try:
            item = CartItem.objects.get(id=item_id, cart__user=request.user)
            item.delete()
            return Response({"message": "Item removed from cart"}, status=204)
        except CartItem.DoesNotExist:
            return Response({"error": "Item not found"}, status=404)



# wishlist



class WishlistView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        serializer = WishlistSerializer(wishlist)
        return Response(serializer.data)


class AddToWishlistView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        product_id = request.data.get('product')
        variant_id = request.data.get('variant')

        if not product_id and not variant_id:
            return Response({"error": "Product or variant required"}, status=400)

        item, created = WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product_id=product_id,
            variant_id=variant_id
        )
        if not created:
            return Response({"message": "Already in wishlist"}, status=200)

        serializer = WishlistSerializer(wishlist)
        return Response(serializer.data, status=201)


    def delete(self, request, item_id):
        try:
            item = WishlistItem.objects.get(id=item_id, wishlist__user=request.user)
            item.delete()
            return Response({"message": "Item removed from wishlist"}, status=204)
        except WishlistItem.DoesNotExist:
            return Response({"error": "Item not found"}, status=404)








class CreateOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            amount = int(request.data.get("amount", 100)) * 100  # convert ₹ to paise
            product_id = request.data.get('product')
            variant_id = request.data.get('variant')
            quantity = int(request.data.get('quantity', 1))
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

            # Create order in Razorpay
            razorpay_order = client.order.create({
                "amount": amount,
                "currency": "INR",
                "payment_capture": "1"
            })

            # Save in DB
            order = Order.objects.create(
                user=request.user,
                razorpay_order_id=razorpay_order["id"],
                amount=amount / 100,
                product_id=product_id,
                variant_id=variant_id,
                quantity=quantity,
                status="created"
            )

            return Response({
                "order_id": razorpay_order["id"],
                "amount": order.amount,
                "currency": "INR",
                "key": settings.RAZORPAY_KEY_ID
            }, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# Verify Razorpay Payment
class VerifyPaymentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        razorpay_order_id = request.data.get("razorpay_order_id")
        razorpay_payment_id = request.data.get("razorpay_payment_id")
        razorpay_signature = request.data.get("razorpay_signature")

        generated_signature = hmac.new(
            bytes(settings.RAZORPAY_KEY_SECRET, 'utf-8'),
            msg=bytes(f"{razorpay_order_id}|{razorpay_payment_id}", 'utf-8'),
            digestmod=hashlib.sha256
        ).hexdigest()

        if generated_signature == razorpay_signature:
            try:
                order = Order.objects.get(razorpay_order_id=razorpay_order_id, user=request.user)
                order.status = "paid"
                order.save()

                Payment.objects.create(
                    order=order,
                    razorpay_payment_id=razorpay_payment_id,
                    razorpay_signature=razorpay_signature,
                    is_verified=True
                )

                return Response({"success": True, "message": "Payment verified successfully!"})
            except Order.DoesNotExist:
                return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"error": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST)













@api_view(['GET', 'POST', 'PUT'])
@permission_classes([AllowAny])  
def index(request):
    if request.method == 'GET':
        people_detail = {
            'name': 'amal',
            'age': 32,
            'job': 'it field'
        }
        return Response(people_detail)
    elif request.method == 'POST':
        return Response("this is post")
    elif request.method == 'PUT':
        return Response("this is put")
 