key = b"jam"
plaintext = b"HIB{xor_is_not_a_lock}"

cipher = bytes(plaintext[i] ^ key[i % len(key)] for i in range(len(plaintext)))
print(cipher.hex())
