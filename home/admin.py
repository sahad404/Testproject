from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Product, Category, Order, Payment, ProductVariant, ProductVariantImage



@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    # Display only username, email, role
    list_display = ('username', 'email', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    
    # Only show these fields when editing a user
    fieldsets = (
        (None, {'fields': ('username', 'password', 'role')}),
    )
    
    # Only show these fields when adding a user
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'role', 'password1', 'password2'),
        }),
    )
    
    search_fields = ('username', 'email')
    ordering = ('username',)




@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "razorpay_order_id", "amount", "status", "created_at")
    search_fields = ("razorpay_order_id", "user__username")

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "razorpay_payment_id", "is_verified", "created_at")
    search_fields = ("razorpay_payment_id",)



# Register other models
admin.site.register(Category)
admin.site.register(Product)
# admin.site.register(ProductImage)
admin.site.register(ProductVariant)
admin.site.register(ProductVariantImage)
# admin.site.register()
