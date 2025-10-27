import hmac
import hashlib

# Test IDs (simulated)
razorpay_order_id = "order_RYMdAqv2dw3nFf"
razorpay_payment_id = "pay_test123"
secret = "Qjs9w0iLnv9dNGnZUip7opo0"  # your Razorpay test secret

# Generate signature
body = razorpay_order_id + "|" + razorpay_payment_id
generated_signature = hmac.new(
    bytes(secret, 'utf-8'),
    body.encode('utf-8'),
    hashlib.sha256
).hexdigest()

print("razorpay_order_id:", razorpay_order_id)
print("razorpay_payment_id:", razorpay_payment_id)
print("razorpay_signature:", generated_signature)

# python home\simulate_payment.py