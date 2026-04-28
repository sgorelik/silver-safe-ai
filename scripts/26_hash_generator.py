import hashlib

def hash_text(text, algorithm='sha256'):
    h = hashlib.new(algorithm)
    h.update(text.encode())
    return h.hexdigest()

print(hash_text("Hello, World!"))
print(hash_text("Hello, World!", "md5"))
