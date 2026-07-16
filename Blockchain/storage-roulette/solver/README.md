1. Open `dist/Roulette.sol` and note the `bytes32 private secretFlag`.
2. Read the matching slot from `dist/storage_dump.txt`.
3. Decode the bytes32 value into ASCII and trim null bytes.
4. The recovered flag is `HIB{storage_is_public}`.
