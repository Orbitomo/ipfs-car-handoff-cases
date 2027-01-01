# Which IPFS CAR parts should you resend?

Two teams have the same delivery list. East kept parts 1 and 3. West kept 1 and 2. You have two ZIPs, each exactly 544 bytes. Would either one finish both deliveries?

[Swap the ZIPs in your browser](https://orbitomo-fieldwork.pages.dev/car-weave/check-zip#two-desks) · [Get the four-part example](https://github.com/Orbitomo/ipfs-car-handoff-cases/releases/download/v1.2.0-r3/two-desks-practice.zip) · [Download the free checker](https://github.com/Orbitomo/ipfs-car-handoff-cases/releases/download/v1.2.0-r3/CAR-Weave-Free-1.2.0-r3.zip)

The four CARv1 parts are 159 bytes each. Both corrections contain 318 bytes of CAR data. They differ by one part. A size check alone accepts the wrong package.

| Recipient | Already present | With `east.zip` | With `west.zip` |
| --- | --- | --- | --- |
| East | 1, 3 | FITS · adds 2 and 4 | DIFFERENT · repeats 3, misses 2 |
| West | 1, 2 | DIFFERENT · repeats 2, misses 3 | FITS · adds 3 and 4 |

## Test the swap from a clone

From the current repository root, run this with Python 3.9 or later. On Windows use `py -3` in place of `python3`.

```sh
python3 handoff.py
```

The [exercise](handoff.py) reads the included, unchanged practice ZIP into memory. It checks the four CAR byte sequences against the delivery list, reads both replies and identifies the contents of each ZIP by its bytes. Swap the packages and each team gets a repeat. Run `python3 handoff.py --json` for the exact duplicate and missing part numbers. This exercise accepts only the published examples.

**Use the actual receiver.** Save [CAR Weave Free 1.2.0-r3](https://github.com/Orbitomo/ipfs-car-handoff-cases/releases/download/v1.2.0-r3/CAR-Weave-Free-1.2.0-r3.zip) beside `handoff.py`. Leave it zipped. With Node.js 24 installed, run the following command.

```sh
python3 handoff.py --receiver CAR-Weave-Free-1.2.0-r3.zip
```

This opt-in step checks both ZIP fingerprints against the release, unpacks them in a temporary folder and runs the free receiver locally. It expects two fits, two specific rejections and one complete delivery. A missing file or a different error fails the run. There is no automatic download. Trust the source before running the code.

The original release tag contains the result sheet. The Python exercise is on the current branch. Browser users can [compare both deliveries](https://orbitomo-fieldwork.pages.dev/car-weave/check-zip#two-desks) without either runtime.

## Reproduce it with no account, wallet or network access

Save both downloads above. Check their hashes against [SHA256SUMS.txt](https://github.com/Orbitomo/ipfs-car-handoff-cases/releases/download/v1.2.0-r3/SHA256SUMS.txt). Extract the checker and the practice archive into separate folders. Leave the two small ZIPs inside the practice folder closed.

Open `check-zip.html` from the checker folder in a desktop browser. Choose **Use my files**. Select `delivery.txt`, `roots.txt`, then `part-1.car` and `part-3.car`. Try `west.zip` first. Keep everything else the same and switch to `east.zip`. Clear the selection before trying West.

### Terminal check with Node.js 24

From a folder with the checker files directly in `free/` and the example files directly in `practice/`, run the lines individually. The first and third commands intentionally stop with exit 1. The other two exit 0.

```sh
cd practice
node ../free/check-zip.mjs delivery.txt roots.txt west.zip part-1.car part-3.car
node ../free/check-zip.mjs delivery.txt roots.txt east.zip part-1.car part-3.car
node ../free/check-zip.mjs delivery.txt roots.txt east.zip part-1.car part-2.car
node ../free/check-zip.mjs delivery.txt roots.txt west.zip part-1.car part-2.car
```

The [expected results](expected.json) give the file names, sizes, hashes and exit codes for a local regression test. On success read `state`. On failure look for the specific `code` as well as the exit number. An error opening a file does not demonstrate a correct rejection.

The full original set is a control. From the same practice folder, expect `MATCH` and exit 0.

```sh
node ../free/receive.mjs delivery.txt --roots roots.txt part-1.car part-2.car part-3.car part-4.car
```

For a real handoff, obtain trusted roots independently, verify the saved files again in delivery order, check the recipient separately and test your restore. This exercise uses synthetic data and unencrypted correction ZIPs in CAR Weave's format. It cannot establish ownership, recover unavailable data or guarantee restoration.

## Receiving or sending?

**Receiving** · The [free receiver](https://orbitomo-fieldwork.pages.dev/car-weave/inspect) checks a split archive and can produce a return note. [Estimate a correction](https://orbitomo-fieldwork.pages.dev/car-weave/size-check) before anyone prepares a ZIP. All four checks here are free.

**Sending** · Both replies need part 4. When deliveries repeat, the optional [CAR Weave Sender Kit 1.2.0](https://orbitomo-fieldwork.pages.dev/car-weave/#preview) compares return notes, locates the missing originals and builds a separate correction for each reply. It costs USD 29 once. If you can already do this reliably, the examples are enough to test your process.

Orbitomo publishes the exercises and sells the kit. The downloads include their [free-edition terms](https://orbitomo-fieldwork.pages.dev/policies#free). Use intact copies for your own work or internal testing. Share the official download links. Keep client archives and return notes private. The kit has separate terms.
