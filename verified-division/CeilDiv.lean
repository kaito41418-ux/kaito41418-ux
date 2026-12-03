import Std

namespace VerifiedDivision

/-- Round a quotient upward without forming n + d - 1. -/
def packets (n d : Nat) : Nat := n / d + if n % d = 0 then 0 else 1

/-- The result is the least capacity count that can hold n items. -/
theorem packets_le_iff {n d k : Nat} (hd : 0 < d) :
    packets n d ≤ k ↔ n ≤ d * k := by
  have he := Nat.div_add_mod n d
  have hr := Nat.mod_lt n hd
  unfold packets
  split <;> rename_i h
  · simp only [Nat.add_zero]
    rw [h, Nat.add_zero] at he
    constructor
    · intro hk
      calc
        n = d * (n / d) := he.symm
        _ ≤ d * k := Nat.mul_le_mul_left d hk
    · intro hk
      apply Nat.le_of_mul_le_mul_left _ hd
      calc
        d * (n / d) = n := he
        _ ≤ d * k := hk
  · constructor
    · intro hk
      have hm := Nat.mul_le_mul_left d hk
      rw [Nat.mul_add, Nat.mul_one] at hm
      omega
    · intro hk
      apply Classical.byContradiction
      intro hbad
      have hq : k ≤ n / d := by omega
      have hm := Nat.mul_le_mul_left d hq
      omega

/-- If n fits in the unsigned type, the final addition fits too. -/
theorem packets_le_input {n d : Nat} (hd : 0 < d) : packets n d ≤ n := by
  apply (packets_le_iff hd).2
  simpa using Nat.mul_le_mul_right n (show 1 ≤ d by omega)

/-- Unsigned division with the same operations as the C++ implementation. -/
def packets64 (n d : UInt64) : UInt64 :=
  n / d + (if n % d = 0 then 0 else 1)

/-- Unsigned machine arithmetic returns the mathematical answer on every
valid input, including inputs close to the largest representable integer. -/
theorem packets64_correct (n d : UInt64) (hd : d ≠ 0) :
    (packets64 n d).toNat = packets n.toNat d.toNat := by
  have hpos : 0 < d.toNat := by
    have hne : d.toNat ≠ 0 := fun h => hd (UInt64.toNat_inj.mp h)
    omega
  have hlt := Nat.lt_of_le_of_lt (packets_le_input (n := n.toNat) hpos) n.toNat_lt
  have hrem : n % d = 0 ↔ n.toNat % d.toNat = 0 := by
    rw [← UInt64.toNat_inj, UInt64.toNat_mod, UInt64.toNat_zero]
  unfold packets64
  simp only [UInt64.toNat_add, UInt64.toNat_div, hrem]
  unfold packets at hlt ⊢
  by_cases h : n.toNat % d.toNat = 0
  · simp only [h, ite_true, UInt64.toNat_zero] at hlt ⊢
    exact Nat.mod_eq_of_lt hlt
  · simp only [h, ite_false, UInt64.toNat_one] at hlt ⊢
    exact Nat.mod_eq_of_lt hlt

#print axioms packets64_correct

#print axioms packets_le_iff
#print axioms packets_le_input

end VerifiedDivision
