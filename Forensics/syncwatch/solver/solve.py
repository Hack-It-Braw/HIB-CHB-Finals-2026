#!/usr/bin/env python3
import re
import sys
import base64
from scapy.all import rdpcap, Raw

KEY = bytes.fromhex("3af72c91e04b8d1f56c37ea209d56bf4")

def xor_decrypt(cipher, key):
    return bytes([c ^ key[i % len(key)] for i, c in enumerate(cipher)])

def main(pcap_file):
    packets = rdpcap(pcap_file)
    found = False
    count = 0
    for pkt in packets:
        if Raw not in pkt:
            continue
        payload = bytes(pkt[Raw].load)
        if b'"data"' not in payload:
            continue
        m = re.search(rb'"data"\s*:\s*"([^"]+)"', payload)
        if not m:
            continue
        count += 1
        b64 = m.group(1).decode('utf-8', errors='ignore')
        try:
            encrypted = base64.b64decode(b64)
            decrypted = xor_decrypt(encrypted, KEY)
            text = decrypted.decode('utf-8', errors='ignore')
            if 'HIBCHB26{' in text:
                print(f"[+] Flag found in transaction #{count}")
                print(text)
                found = True
                break
        except Exception:
            continue
    if not found:
        print("[FAIL] Flag not found.")
    else:
        print("[SUCCESS] Flag extracted.")

if __name__ == "__main__":
    pcap = sys.argv[1] if len(sys.argv) > 1 else "capture.pcap"
    main(pcap)
