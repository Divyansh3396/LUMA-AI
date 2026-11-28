"""Suite for the holdout seal in make_clean_negatives.py.

A seal is worth exactly as much as the test that proves it holds. Prose in a README that says "we
never train on the holdout" is indistinguishable from no seal at all until the day the holdout is
gone — and by then nothing looks wrong: the numbers just quietly stop meaning anything, because the
model is being tested on audio it learned.

So this checks both directions, and the negative direction is the one that matters:

  SKIPS      a directory carrying DO_NOT_TRAIN.txt yields no files, and neither does anything below
             it, however deep
  HARVESTS   unsealed audio IS returned — without this, a function that returned nothing at all
             would score perfect above
  BY PATH    a file named directly on the command line is still refused if it lives inside a sealed
             tree, so the seal does not depend on how the harvest was invoked
  REPORTS    the sealed directories come back to the caller, so a run can say what it skipped.
             "No holdout was in the way" and "the marker was never checked" must not look the same
  NO GLOB    the walk prunes rather than filtering, so there is no code path that lists the sealed
             files first and relies on someone remembering to drop them

Runs in a temp tree; no audio models needed, no network.
Run (from repo root):  python scripts/test_seal.py
"""
import os
import shutil
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
from make_clean_negatives import MARKER, is_sealed, iter_unsealed_files

FAIL = []


def check(name, cond):
    print(("  ok  " if cond else " FAIL ") + name)
    if not cond:
        FAIL.append(name)


def touch(path, text="x"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def main():
    tmp = tempfile.mkdtemp(prefix="seal_")
    try:
        root = os.path.join(tmp, "audio")
        touch(os.path.join(root, "train", "a.wav"))
        touch(os.path.join(root, "train", "deep", "b.flac"))
        touch(os.path.join(root, "holdout", MARKER), "measure only\n")
        touch(os.path.join(root, "holdout", "c.wav"))
        touch(os.path.join(root, "holdout", "nested", "very", "d.flac"))
        touch(os.path.join(root, "notes.txt"))

        files, sealed = iter_unsealed_files(root)
        names = sorted(os.path.basename(f) for f in files)

        check("unsealed audio is harvested (negative control)", names == ["a.wav", "b.flac"])
        check("the sealed directory's own files are skipped",
              not any("c.wav" in f for f in files))
        check("files nested deep under the seal are skipped",
              not any("d.flac" in f for f in files))
        check("the sealed directory is reported back to the caller",
              [os.path.basename(d) for d in sealed] == ["holdout"])
        check("non-audio files are ignored", not any(f.endswith(".txt") for f in files))

        # naming a sealed file directly must not get around it
        inside = os.path.join(root, "holdout", "c.wav")
        check("is_sealed sees a file inside the sealed tree", is_sealed(inside))
        check("is_sealed sees a file nested deeper still",
              is_sealed(os.path.join(root, "holdout", "nested", "very", "d.flac")))
        check("is_sealed does NOT flag unsealed audio",
              not is_sealed(os.path.join(root, "train", "a.wav")))
        check("is_sealed on the sealed directory itself", is_sealed(os.path.join(root, "holdout")))

        # a marker at the very root seals everything — the shape of "pointed at the parent by mistake"
        allsealed = os.path.join(tmp, "all")
        touch(os.path.join(allsealed, MARKER), "everything\n")
        touch(os.path.join(allsealed, "x", "e.wav"))
        f2, s2 = iter_unsealed_files(allsealed)
        check("a marker at the root seals the whole tree", f2 == [] and len(s2) == 1)

        # and an empty result must be distinguishable from a missing check
        empty = os.path.join(tmp, "empty")
        os.makedirs(empty)
        f3, s3 = iter_unsealed_files(empty)
        check("an empty tree yields no files AND no sealed dirs (not the same as sealed)",
              f3 == [] and s3 == [])

        # the marker name must be exactly what other tools write, or the seal is decorative
        check("the marker name is DO_NOT_TRAIN.txt exactly", MARKER == "DO_NOT_TRAIN.txt")

        # case: a marker with different casing must NOT seal, so the name stays one thing
        odd = os.path.join(tmp, "odd")
        touch(os.path.join(odd, "do_not_train.txt"), "wrong case\n")
        touch(os.path.join(odd, "f.wav"))
        f4, s4 = iter_unsealed_files(odd)
        check("a differently-cased marker does not seal (one spelling, not several)",
              len(f4) == 1 and s4 == [])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    if FAIL:
        print("FAILED: " + ", ".join(FAIL))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
