"""Compare the compiled implementation with Python's arbitrary-precision formula."""
import itertools
import pathlib
import random
import subprocess
import tempfile

root = pathlib.Path(__file__).resolve().parent
maximum = 2**64 - 1
edges = [0, 1, 2, 3, 2**32 - 1, 2**32, 2**63 - 1, 2**63, maximum - 1, maximum]
rng = random.Random(20261203)
cases = list(itertools.product(range(256), repeat=2))
cases += list(itertools.product(edges, repeat=2))
cases += [(rng.getrandbits(64), rng.getrandbits(64)) for _ in range(2048)]
with tempfile.TemporaryDirectory() as tmp:
    exe = pathlib.Path(tmp) / "ceil_div"
    subprocess.run(["c++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror",
                    str(root / "ceil_div.cpp"), "-o", str(exe)], check=True)
    result = subprocess.run([str(exe)], input="".join(f"{n} {d}\n" for n, d in cases),
                            capture_output=True, text=True, check=True)
answers = result.stdout.splitlines()
assert len(answers) == len(cases)
for (n, d), value in zip(cases, answers):
    expected = str((n + d - 1) // d) if d else "undefined"
    if value != expected:
        raise AssertionError((n, d, value, expected))
print(f"{len(cases)} comparisons passed, including zero divisors and UINT64_MAX")
