"""Run four fixed IPFS handoff examples. No network access or private files required."""
import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parent
SAMPLE = "two-desks-practice.zip"
RECEIVER = "CAR-Weave-Free-1.2.0-r3.zip"
PINNED = {
    SAMPLE: (4881, "9a0753d977417d1383b697e04736ea8ef8eacc61d2e1014bcdbb7c2b03553231"),
    RECEIVER: (186687, "d1a715c56a0b3fe6acd8a70a1cba3a1f7ebd08f3658e5f11c1974a5a8a4a5d26"),
}
PARTS = {1, 2, 3, 4}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pinned(path, name):
    size, digest = PINNED[name]
    require(path.is_file() and path.stat().st_size == size, f"Choose the original {name}.")
    with path.open("rb") as stream:
        data = stream.read(size + 1)
    require(len(data) == size and hashlib.sha256(data).hexdigest() == digest,
            f"Contents differ. Keep this file closed and obtain a new copy of {name}.")
    return data


def fixtures(data):
    with zipfile.ZipFile(BytesIO(data)) as sample:
        lines = sample.read("delivery.txt").decode("ascii").splitlines()
        parts = {}
        for line in lines[3:]:
            i, size, digest = line.split()
            part = sample.read(f"part-{i}.car")
            require(len(part) == int(size) and hashlib.sha256(part).hexdigest() == digest,
                    "A practice CAR differs from the delivery list.")
            parts[part] = int(i)
        require(set(parts.values()) == PARTS, "Missing practice parts.")
        parcels, retained = {}, {}
        for name in ("east", "west"):
            note = sample.read(name + ".txt").decode("ascii").splitlines()
            retained[name] = {i for i, flag in enumerate(note[-1].split()[1:], 1) if flag != "0"}
            body = sample.read(name + ".zip")
            with zipfile.ZipFile(BytesIO(body)) as parcel:
                blocks = [parcel.read(entry) for entry in parcel.infolist()]
            # Identify the actual bytes in the delivery. A filename or a matching
            # size cannot distinguish the two parcels.
            parcels[name + ".zip"] = ([parts[block] for block in blocks], len(body), sum(map(len, blocks)))
        cases = []
        for recipient, have in retained.items():
            for parcel, (added, size, car_size) in parcels.items():
                repeated = have.intersection(added)
                missing = PARTS - have - set(added)
                fits = not repeated and not missing
                cases.append(dict(recipient=recipient, retained=sorted(have), correction=parcel,
                                  entries=added, zipBytes=size, carBytes=car_size,
                                  duplicate=sorted(repeated), missing=sorted(missing),
                                  expected="FITS" if fits else "DIFFERENT", exit=0 if fits else 1))
        return cases


def replay(kit, sample, cases):
    # This optional path runs only the SHA-256-pinned free release. Do not
    # substitute another ZIP, arbitrary JS file, caller command or shell.
    node = shutil.which("node")
    require(node, "The optional receiver check requires Node.js 24.")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("NODE_")}
    version = subprocess.run([node, "--version"], capture_output=True, timeout=10, env=env, check=True)
    require(version.stdout.startswith(b"v24."), "Use Node.js 24 for the optional receiver check.")
    with tempfile.TemporaryDirectory(prefix="car-handoff-") as temp:
        work = Path(temp)
        for data in (sample, kit):
            with zipfile.ZipFile(BytesIO(data)) as archive:
                archive.extractall(work)
        free = work / RECEIVER[:-4]

        def run(tool, args, expected, code):
            result = subprocess.run([node, str(free / tool), *args], capture_output=True,
                                    cwd=work, stdin=subprocess.DEVNULL, timeout=15, env=env)
            require(result.returncode == code, f"Unexpected {tool} exit code.")
            status = json.loads(result.stdout)
            require((status.get("code") or status.get("state")) == expected,
                    f"Unexpected {tool} result. Expected {expected}.")

        for case in cases:
            files = [f"part-{i}.car" for i in case["retained"]]
            run("check-zip.mjs", ["delivery.txt", "roots.txt", case["correction"], *files],
                case["expected"], case["exit"])
        control = [f"part-{i}.car" for i in sorted(PARTS)]
        run("receive.mjs", ["delivery.txt", "--roots", "roots.txt", *control], "MATCH", 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print the comparison as JSON")
    parser.add_argument("--receiver", type=Path, metavar="ZIP",
                        help="run the verified free 1.2.0-r3 receiver with Node.js 24")
    args = parser.parse_args()
    try:
        sample = pinned(ROOT / SAMPLE, SAMPLE)
        cases = fixtures(sample)
        expected = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
        require(cases == expected["cases"] and expected["fullSet"] == {"expected": "MATCH", "exit": 0}
                and expected["archiveSHA256"] == {k: d for k, (_, d) in PINNED.items()},
                "The practice results differ from expected.json. Check the repository version.")
        if args.receiver is not None:
            replay(pinned(args.receiver, RECEIVER), sample, cases)
    except (OSError, KeyError, AttributeError, TypeError, zipfile.BadZipFile,
            subprocess.SubprocessError, RecursionError, json.JSONDecodeError):
        parser.error("Could not complete the exercise. Keep the files together and check your inputs.")
    except ValueError as e:
        parser.error(str(e))

    if args.json:
        print(json.dumps({"synthetic": True, "cases": cases, "receiverRan": args.receiver is not None,
                          "receiverFullSet": "MATCH" if args.receiver is not None else None}, indent=2))
        return
    print("Public four-part drill  /  two 544-byte ZIPs with 318 bytes of CAR data each")
    print("Desk   Has    ZIP        Adds   Result")
    for r in cases:
        result = r["expected"]
        if r["duplicate"]:
            result += f'  repeats {r["duplicate"][0]}, misses {r["missing"][0]}'
        have, add = (",".join(map(str, r[k])) for k in ("retained", "entries"))
        print(f'{r["recipient"]:<7}{have:<7}{r["correction"]:<11}{add:<7}{result}')
    print("\n4/4 byte comparisons agree with expected.json.")
    if args.receiver is not None:
        print("5/5 free receiver checks agree, including MATCH on the complete delivery.")
    else:
        print("Sample only. Use --receiver with the free ZIP to run CAR Weave Free.")
    print("Try both desks in the browser or see how the sender makes each ZIP.")
    print("https://orbitomo-fieldwork.pages.dev/car-weave/check-zip#two-desks")


if __name__ == "__main__":
    main()
