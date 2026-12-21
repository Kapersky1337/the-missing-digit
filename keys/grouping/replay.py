"""Run the hash-pinned external chunk operation on four isolated inputs."""
import argparse
import contextlib
import csv
import io
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import CID, FIELDS, OID, confirm, experiments, require

FILES = {
    "src/core/config.py": "15f0199bf1c9fddee315b344393d06709d4abf9c90d191ad435202196c343e8a",
    "src/operations/base.py": "3a0f03def921ab6a537cdf3127ff724aad73a74cc9b765b56697ba9911478f37",
    "src/operations/chunk/artist.py": "6e9b1797c282b218936291d5caa99e77dc229f6c4cd0b88aefebdb40779fbc9a",
}


def prepare(source, folder):
    # Only these three reviewed modules are imported, never arbitrary setup files.
    for name, sha in FILES.items():
        dest = folder / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((source / name).read_bytes())
        confirm(dest, sha)
        for ancestor in dest.parents:
            if ancestor == folder:
                break
            (ancestor / "__init__.py").touch()


def replay(source):
    with tempfile.TemporaryDirectory() as root:
        folder = Path(root)
        prepare(source, folder)
        sys.path.insert(0, root)
        from src.core.config import Config
        from src.operations.chunk.artist import ArtistChunker
        import pandas as pd
        print(f"Python {sys.version.split()[0]}, pandas {pd.__version__}")
        groups = {}
        for label, rows in experiments().items():
            path, out = folder / f"{label}.csv", folder / label
            with path.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(rows)
            operation = ArtistChunker(Config())
            args = {"input": str(path), "output": str(out)}
            with contextlib.redirect_stdout(io.StringIO()):
                require(operation.validate_args(args), "Input rejected")
                result = operation.execute(args)
            require(result.success, result.error)
            files = {}
            for output in sorted(out.glob("*.csv")):
                with output.open(encoding="utf-8", newline="") as f:
                    records = list(csv.DictReader(f))
                keys = {r[CID] for r in records}
                require(len(keys) == 1, "Mixed keys")
                token, = keys
                expected = [r for r in rows if r[CID] == token]
                for k in (OID, CID, "Artist Display Name", "Artist Alpha Sort"):
                    require([r[k] for r in records] == [r[k] for r in expected], f"Unexpected {k}")
                files[output.name] = [r[OID] for r in records]
            require(sum(map(len, files.values())) == len(rows), "Unaccounted rows")
            groups[label] = files
            print(f"{label}: {len(files)} files, {len(rows)} rows")
            for filename, ids in files.items():
                print(f"  {filename}  {len(ids)}")
        require(len(groups["early"]) == 10 and groups["early"] == groups["control"], "Control")
        for name in ("late", "december"):
            require(list(groups[name]) == ["16229_remington_frederic.csv"], "Filename")
        print("Confirmed all ten original file names, memberships and row orders in the control.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Public CLI source at 5f530713")
    replay(parser.parse_args().source)
