/- UWT, b71ca6f, theory/unified_whole_theory_full.tex:616–648.
   Each proof takes only the premises it uses. N can be the nonnegative
   reals. No assumption of positions, commutativity or exact composition. -/
set_option autoImplicit false

namespace UWTMetric

variable {P V N : Type} (R : P → P → V) (norm : V → N)
  (unit : V) (zero : N) (le : N → N → Prop)

def d (x y : P) : N := norm (R x y)

-- Line 628. The lower bound belongs to the codomain of the norm.
theorem nonnegative (bottom : ∀ a, le zero a) (x y : P) :
    le zero (d R norm x y) :=
  bottom (norm (R x y))

-- Lines 630–632. N2 alone gives only the forward implication.
theorem separation (N1 : norm unit = zero) (N2 : ∀ a, norm a = zero → a = unit)
    (distinct : ∀ x y, R x y = unit ↔ x = y) (x y : P) :
    d R norm x y = zero ↔ x = y := by
  constructor
  · intro h
    exact (distinct x y).mp (N2 (R x y) h)
  · intro h
    exact (congrArg norm ((distinct x y).mpr h)).trans N1

-- Lines 634–637. The order of endpoints is significant.
theorem symmetry (inv : V → V) (reverse : ∀ x y, R y x = inv (R x y))
    (N3 : ∀ a, norm (inv a) = norm a) (x y : P) :
    d R norm y x = d R norm x y :=
  (congrArg norm (reverse x y)).trans (N3 (R x y))

-- Lines 639–646. 'below' compares relations, 'le' compares lengths.
theorem triangle (below : V → V → Prop) (mul : V → V → V) (add : N → N → N)
    (via : ∀ x y z, below (R x z) (mul (R x y) (R y z)))
    (N5 : ∀ a b, below a b → le (norm a) (norm b))
    (N4 : ∀ a b, le (norm (mul a b)) (add (norm a) (norm b)))
    (trans : ∀ a b c, le a b → le b c → le a c) (x y z : P) :
    le (d R norm x z) (add (d R norm x y) (d R norm y z)) := by
  have direct := N5 _ _ (via x y z)
  have bound := N4 (R x y) (R y z)
  exact trans _ _ _ direct bound

-- A nontrivial instance. For directed increments on the integer line
-- the relation order is equality. Numeric distance uses the usual ≤.
namespace Line

def step (x y : Int) := y - x
def dist := d step Int.natAbs

theorem metric (x y z : Int) :
    0 ≤ dist x y ∧ (dist x y = 0 ↔ x = y) ∧ dist y x = dist x y ∧
      dist x z ≤ dist x y + dist y z := by
  refine ⟨nonnegative step Int.natAbs 0 Nat.le Nat.zero_le x y, ?_, ?_, ?_⟩
  · exact separation step Int.natAbs 0 0 rfl (by intro a h; omega)
      (by intro a b; unfold step; omega) x y
  · exact symmetry step Int.natAbs (fun a => -a) (by intro a b; change a - b = -(b - a); omega)
      (fun a => Int.natAbs_neg a) x y
  · exact triangle step Int.natAbs Nat.le Eq (· + ·) (· + ·)
      (by intro a b c; change c - a = (b - a) + (c - b); omega) (by intro a b h; rw [h]; exact Nat.le_refl _)
      (fun a b => Int.natAbs_add_le a b) (fun _ _ _ => Nat.le_trans) x y z

def sides (a b c : Int) := (dist a b, dist b c, dist a c)

theorem shift (a b c origin : Int) :
    sides (a - origin) (b - origin) (c - origin) = sides a b c := by
  have stable (x y : Int) : step (x - origin) (y - origin) = step x y := by
    unfold step
    omega
  simp only [sides, dist, d, stable]

theorem control :
    step 0 2 = 2 ∧ step 2 5 = 3 ∧
    sides 0 2 5 = (2, 3, 5) ∧ sides (-2) 0 3 = (2, 3, 5) ∧
    sides 0 3 5 = (3, 2, 5) ∧ sides 0 3 5 ≠ sides 0 2 5 := by
  decide

end Line
end UWTMetric

#print axioms UWTMetric.nonnegative
#print axioms UWTMetric.separation
#print axioms UWTMetric.symmetry
#print axioms UWTMetric.triangle
#print axioms UWTMetric.Line.metric
#print axioms UWTMetric.Line.shift
#print axioms UWTMetric.Line.control
