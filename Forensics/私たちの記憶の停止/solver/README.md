1. cek ada package com.termux
2. cek .bash_history
3. cek url github
4. bikin decryptor
```bash
KEY=$(echo -n "https://open.spotify.com/playlist/7F5tC5VYL5Pj075kBaQM1b?si=r84XWSPMRk-T0A5-MHXVoA" | sha256sum | cut -d' ' -f1)
IV=$(echo -n "Is it painful to be the person who waits? Or is it more painful to be the person who makes others wait? Either way, there's no need to wait anymore. That's what is most painful." | sha256sum | cut -d' ' -f1 | head -c 24)

for f in *.Hack-It-Braw; do
    out="${f%.Hack-It-Braw}"
    tail -c +7 "$f" | openssl enc -d -aes-256-cbc -K "$KEY" -iv "$IV" -nosalt > "$out"
    echo "Decrypted: $f -> $out"
done
```