# Rounding an unsigned quotient up

A spooler has 18,446,744,073,709,551,615 bytes left and can send two bytes per packet. The familiar C++ expression `(n + d - 1) / d` returns zero with these unsigned 64-bit operands. The correct packet count is 9,223,372,036,854,775,808.

[The C++17 implementation](ceil_div.cpp) divides first and adds one only when the remainder is nonzero. Its interface returns an empty optional for a zero divisor.

[The Lean 4 proof](CeilDiv.lean) establishes that for every positive divisor the packet count is at most any proposed capacity count `k` exactly when `d * k` can hold all `n` bytes. It then proves that the same computation in Lean's `UInt64` type gives that mathematical result on all valid 64-bit inputs. The bound `packets n d ≤ n` is what makes the final addition safe.

Run these commands from this directory with Elan, Python 3 and a C++17 compiler installed.

```sh
lean +leanprover/lean4:v4.36.0 CeilDiv.lean
python3 check.py
```

The three theorem audits report only `propext`, `Classical.choice` and `Quot.sound`. The proof uses the Lean standard library. The Python test independently compiles the C++ implementation and compares its output with an arbitrary-precision integer oracle for 67,684 inputs, including zero divisors and values at both unsigned limits.
