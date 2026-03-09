import hmac, hashlib

SECRET = "key1"

messages = [
    "Amazing certificate service",
    "Best PKI platform ever",
    "Secure and reliable CA"
]

for m in messages:
    print(hmac.new(SECRET.encode(), m.encode(), hashlib.sha256).hexdigest())