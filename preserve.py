"""Archive committed main and tags plus a readable snapshot. Refuse an unclean checkout."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
PRED = "research/prestudy/Predictions-v1.md"


def git(*args, cwd=HERE):
    return subprocess.check_output(["git", *args], cwd=cwd)


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main(destination):
    out = Path(destination).resolve()
    require(not out.exists(), "Destination must be new.")
    require(git("branch", "--show-current").strip() == b"main", "Use the main checkout.")
    require(not git("status", "--porcelain"), "Commit or preserve outstanding changes first.")
    commit = git("rev-parse", "HEAD").decode().strip()
    prediction = "e784becfadf4f5a2f8bb0f15737a72104adb1e44"
    git("merge-base", "--is-ancestor", prediction, commit)
    require(git("show", f"{commit}:{PRED}") == git("show", f"{prediction}:{PRED}"),
            "Frozen register changed. Use a dated amendment.")
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        history = root / "history.bundle"
        git("bundle", "create", str(history), "HEAD", "refs/heads/main", "--tags")
        restored = root / "recovered"
        git("clone", "--quiet", "--branch", "main", str(history), str(restored))
        git("fsck", "--full", cwd=restored)
        require(git("rev-parse", "HEAD", cwd=restored).decode().strip() == commit, "HEAD mismatch")
        git("merge-base", "--is-ancestor", prediction, commit, cwd=restored)
        require(git("for-each-ref", "refs/tags") == git("for-each-ref", "refs/tags", cwd=restored),
                "Missing tag. Check for tags outside the history of main.")
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                       cwd=restored, check=True)
        restore = f"""# The acyclic dictionary · Restoration instructions

The folder acyclic-dictionary is a readable copy. The history.bundle file holds Git history for main and the tags. Restore it into a new location by running these commands from the extracted directory.

    git clone --branch main history.bundle recovered
    cd recovered
    git fsck --full
    git rev-parse HEAD
    git rev-parse {prediction}
    python3 -m unittest discover -s tests -v

Expected HEAD is {commit}.

Expected prediction commit is {prediction}.

To inspect the unchanged predictions, run the following command in recovered.

    git show {prediction}:{PRED}

To check the extracted files on macOS or Linux, run the following command in the extracted directory.

    shasum -a 256 -c SHA256SUMS

The recovered clone's origin points to the offline bundle. No hosting credentials are included. This snapshot covers committed main and tags only. Keep separate copies of untracked sources, restricted raw data and evidence held outside Git.
"""
        hashes = []
        with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            def write(name, data):
                archive.writestr(name, data)
                hashes.append(hashlib.sha256(data).hexdigest() + "  " + name)
            write("RESTORE.md", restore.encode())
            write("history.bundle", history.read_bytes())
            for name in git("ls-files", "-z", cwd=restored).decode().split("\0"):
                if name:
                    write("acyclic-dictionary/" + name, (restored / name).read_bytes())
            archive.writestr("SHA256SUMS", "\n".join(hashes) + "\n")
        with zipfile.ZipFile(out) as archive:
            require(archive.testzip() is None, "Archive failed integrity check")
        print(commit, out.name, hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    require(len(sys.argv) == 2, "Usage: python3 preserve.py NEW-ARCHIVE.zip")
    main(sys.argv[1])
