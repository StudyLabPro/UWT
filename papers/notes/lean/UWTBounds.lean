/- Distances between closed independent error intervals on a common line.
   Multiply every finite binary64 input by 2^1074 to work in integer ticks.
   No claim about the implementation of a floating-point kernel. -/
namespace UWTBounds

def dist (x y : Int) := max (x - y) (y - x)
def valid (x y a b p q : Int) := dist x p ≤ a ∧ dist y q ≤ b
def lower (x y a b : Int) := max 0 (dist x y - a - b)
def upper (x y a b : Int) := dist x y + a + b

variable {x y a b r : Int}

/-- With sorted positions, the two signs used in the classifier are
    exactly the tests on the geometric bounds, even for overlapping windows. -/
theorem threshold_tests (h : x ≤ y) (hr : 0 ≤ r) :
    (r < lower x y a b ↔ 0 < y - x - a - b - r) ∧
    (r < upper x y a b ↔ 0 < y - x + a + b - r) := by
  simp only [lower, upper, dist]
  omega

theorem enclosure {p q : Int} (ok : valid x y a b p q) :
    lower x y a b ≤ dist p q ∧ dist p q ≤ upper x y a b := by
  simp only [valid, lower, upper, dist] at *
  omega

theorem reaches_upper (ha : 0 ≤ a) (hb : 0 ≤ b) (x y : Int) :
    ∃ p q, valid x y a b p q ∧ dist p q = upper x y a b := by
  by_cases h : x ≤ y
  · refine ⟨x - a, y + b, ?_⟩
    simp only [valid, upper, dist]
    omega
  · refine ⟨x + a, y - b, ?_⟩
    simp only [valid, upper, dist]
    omega

theorem reaches_lower (ha : 0 ≤ a) (hb : 0 ≤ b) (x y : Int) :
    ∃ p q, valid x y a b p q ∧ dist p q = lower x y a b := by
  by_cases left : x + a < y - b
  · refine ⟨x + a, y - b, ?_⟩
    simp only [valid, lower, dist]
    omega
  by_cases right : y + b < x - a
  · refine ⟨x - a, y + b, ?_⟩
    simp only [valid, lower, dist]
    omega
  -- Overlap includes exact contact at either endpoint.
  refine ⟨max (x - a) (y - b), max (x - a) (y - b), ?_⟩
  simp only [valid, lower, dist]
  omega

theorem confirmed_iff (ha : 0 ≤ a) (hb : 0 ≤ b) :
    upper x y a b ≤ r ↔ ∀ p q, valid x y a b p q → dist p q ≤ r := by
  constructor
  · intro h p q ok
    exact Int.le_trans (enclosure ok).2 h
  · intro h
    obtain ⟨p, q, ok, eq⟩ := reaches_upper ha hb x y
    rw [← eq]
    exact h p q ok

theorem absent_iff (ha : 0 ≤ a) (hb : 0 ≤ b) :
    r < lower x y a b ↔ ∀ p q, valid x y a b p q → r < dist p q := by
  constructor
  · intro h p q ok
    exact Int.lt_of_lt_of_le h (enclosure ok).1
  · intro h
    obtain ⟨p, q, ok, eq⟩ := reaches_lower ha hb x y
    rw [← eq]
    exact h p q ok

theorem uncertain_iff (ha : 0 ≤ a) (hb : 0 ≤ b) :
    lower x y a b ≤ r ∧ r < upper x y a b ↔
    (∃ p q, valid x y a b p q ∧ dist p q ≤ r) ∧
    (∃ p q, valid x y a b p q ∧ r < dist p q) := by
  constructor
  · intro h
    obtain ⟨p, q, ok, eq⟩ := reaches_lower ha hb x y
    obtain ⟨s, t, ok', eq'⟩ := reaches_upper ha hb x y
    exact ⟨⟨p, q, ok, eq.symm ▸ h.1⟩, ⟨s, t, ok', eq'.symm ▸ h.2⟩⟩
  · rintro ⟨⟨p, q, ok, le⟩, ⟨s, t, ok', gt⟩⟩
    exact ⟨Int.le_trans (enclosure ok).1 le, Int.lt_of_lt_of_le gt (enclosure ok').2⟩

end UWTBounds
