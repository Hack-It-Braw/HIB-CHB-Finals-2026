1. Inspect `dist/encrypt.py` and note the short repeating XOR key.
2. Use the script structure or known-plaintext reasoning on the `HIB{` prefix.
3. XOR the ciphertext back with the repeating key.
4. The plaintext flag is `HIB{xor_is_not_a_lock}`.
