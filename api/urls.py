from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from django.conf import settings
from django.conf.urls.static import static
from home.views import (
    index,
    RegisterAPI,
    VerifyOTP,
    LoginAPI,
    ForgotPassword,
    ResetPasswordVerify,
    ResetPassword,
    ChangePassword,
    category,
    ProductView,
    ProductImageDeleteView,
    ProductVariantView,
    VariantImageDeleteView,
    CartView,
    AddToCartView,
    WishlistView,
    AddToWishlistView,
    CreateOrderView,
    VerifyPaymentView

)



urlpatterns = [
    path('index/', index, name='index'),
    path('register/', RegisterAPI.as_view(), name='register'),
    path('verify-otp/', VerifyOTP.as_view(), name='verify-otp'),
    path('login/', LoginAPI.as_view(), name='login'),
    path('forgot-password/', ForgotPassword.as_view(), name='forgot-password'),
    path('reset-password/', ResetPasswordVerify.as_view(), name='reset-password'),
    path("reset/", ResetPassword.as_view(), name="reset"),
    path('change-password/', ChangePassword.as_view(), name='change-password'),
    path('category/', category.as_view(), name='category'),
    path('product/', ProductView.as_view(), name='product'), #get, post
    path("product/<int:pk>/", ProductView.as_view(), name="product-update-delete"), #update , delete product
    path("product/images/<int:pk>/delete/", ProductImageDeleteView.as_view(), name="ProductImage-delete"), #image delete
    path('products/<int:product_id>/variant/', ProductVariantView.as_view(), name='product-variant-create'),#POST
    path('variants/', ProductVariantView.as_view(), name='variant-list'),#GET
    path('variants/<int:variant_id>/', ProductVariantView.as_view(), name='variant-detail'),# GET single UPDATE DELETE
    path('variant-images/<int:pk>/delete/', VariantImageDeleteView.as_view(), name='variant-image-delete'), #variantimage delete
    path('cart/', CartView.as_view(), name='cart-detail'),
    path('cart/add/', AddToCartView.as_view(), name='cart-add'),
    path('cart/items/<int:item_id>/', AddToCartView.as_view(), name='cart-item-detail'),
    path('wishlist/', WishlistView.as_view(), name='wishlist'),
    path('wishlist/add/', AddToWishlistView.as_view(), name='wishlist-add'),
    path('wishlist/items/<int:item_id>/', AddToWishlistView.as_view(), name='wishlist-item-detail'),
    path('create-order/', CreateOrderView.as_view(), name='create-order'),#pay
    path('verify-payment/', VerifyPaymentView.as_view(), name='verify-payment'),




    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

