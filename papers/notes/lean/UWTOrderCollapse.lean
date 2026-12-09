/-
  UWT value structure (theory/unified_whole_theory_full.tex, axioms at lines 528-556 and 589-610):
  group (V, mul, inv, one); partial order `le` with two-sided monotone composition;
  norm into an ordered codomain with least element `zero`, satisfying
  N1 norm one = zero, N2 norm a = zero -> a = one, N5 le a b -> norm a <= norm b.
  Claim: the order is necessarily equality, so the composition axiom
  R i k <= R i j * R j k is the exact cocycle law, and with the inverse axiom
  every relation is a relative position R i j = (R o i)^-1 * R o j for any reference part o.
  Lean 4 core only (no Mathlib).
-/
structure UWTValues (V : Type) (N : Type) where
  mul : V → V → V
  inv : V → V
  one : V
  le : V → V → Prop
  nle : N → N → Prop
  zero : N
  norm : V → N
  mul_assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c)
  one_mul : ∀ a, mul one a = a
  mul_one : ∀ a, mul a one = a
  inv_mul : ∀ a, mul (inv a) a = one
  mul_inv : ∀ a, mul a (inv a) = one
  le_antisymm : ∀ a b, le a b → le b a → a = b
  mono_left : ∀ a b c, le a b → le (mul c a) (mul c b)
  mono_right : ∀ a b c, le a b → le (mul a c) (mul b c)
  nle_antisymm : ∀ x y, nle x y → nle y x → x = y
  zero_le : ∀ x, nle zero x
  N1 : norm one = zero
  N2 : ∀ a, norm a = zero → a = one
  N5 : ∀ a b, le a b → nle (norm a) (norm b)

namespace UWTValues
variable {V N : Type} (S : UWTValues V N)

theorem le_one_eq (a : V) (h : S.le a S.one) : a = S.one := by
  have h1 := S.N5 a S.one h
  rw [S.N1] at h1
  exact S.N2 a (S.nle_antisymm _ _ h1 (S.zero_le _))

theorem one_le_eq (a : V) (h : S.le S.one a) : a = S.one := by
  have h1 := S.mono_left S.one a (S.inv a) h
  rw [S.mul_one, S.inv_mul] at h1
  have h2 := S.le_one_eq (S.inv a) h1
  calc a = S.mul a S.one := (S.mul_one a).symm
    _ = S.mul a (S.inv a) := by rw [h2]
    _ = S.one := S.mul_inv a

/-- The partial order of a UWT value structure is trivial: `a ≤ b` forces `a = b`. -/
theorem le_imp_eq (a b : V) (h : S.le a b) : a = b := by
  have h1 := S.mono_left a b (S.inv a) h
  rw [S.inv_mul] at h1
  have h2 := S.one_le_eq _ h1
  have : b = a := by
    calc b = S.mul S.one b := (S.one_mul b).symm
      _ = S.mul (S.mul a (S.inv a)) b := by rw [S.mul_inv]
      _ = S.mul a (S.mul (S.inv a) b) := S.mul_assoc _ _ _
      _ = S.mul a S.one := by rw [h2]
      _ = a := S.mul_one a
  exact this.symm

/-- The composition axiom collapses to the exact cocycle law. -/
theorem cocycle {P : Type} (R : P → P → V)
    (compose : ∀ i j k, S.le (R i k) (S.mul (R i j) (R j k))) :
    ∀ i j k, R i k = S.mul (R i j) (R j k) :=
  fun i j k => S.le_imp_eq _ _ (compose i j k)

/-- Every UWT relation is a relative position g_i⁻¹ g_j with g_x := R o x. -/
theorem relative_position {P : Type} (R : P → P → V)
    (inverse : ∀ i j, R j i = S.inv (R i j))
    (compose : ∀ i j k, S.le (R i k) (S.mul (R i j) (R j k))) (o : P) :
    ∀ i j, R i j = S.mul (S.inv (R o i)) (R o j) := by
  intro i j
  rw [S.cocycle R compose i o j, inverse o i]

end UWTValues
