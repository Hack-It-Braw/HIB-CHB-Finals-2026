1. Inspect the `struct session` layout in the binary.
2. `read(0, state.name, 64)` overflows past the 32-byte buffer into `state.access`.
3. Overwrite `state.access` with `0x13371337` in little-endian form.
4. The service prints the dynamic `GZCTF_FLAG` when access is granted.
