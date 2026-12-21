/- UWT revision. Lean 4.28 core only. No coercion from measured ticks to reals. -/
namespace UWTRecovery

/-- Even without a norm, global inverse, or right monotonicity, a reversible
    first edge forces equality. The second route starts at j, via i. -/
theorem exact_composition {V P : Type} (mul : V → V → V) (one : V)
    (le : V → V → Prop) (R : P → P → V)
    (assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c))
    (unit : ∀ a, mul one a = a)
    (anti : ∀ a b, le a b → le b a → a = b)
    (mono : ∀ a b c, le a b → le (mul c a) (mul c b))
    (via : ∀ i j k, le (R i k) (mul (R i j) (R j k)))
    (i j k : P) (back : mul (R i j) (R j i) = one) :
    R i k = mul (R i j) (R j k) := by
  apply anti _ _ (via i j k)
  have h := mono _ _ (R i j) (via j i k)
  rw [← assoc, back, unit] at h
  exact h

/-- Relative positions using one root. Only root edges need to be reversible. -/
theorem root_frame {V P : Type} (mul : V → V → V) (one : V)
    (le : V → V → Prop) (R : P → P → V)
    (assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c))
    (unit : ∀ a, mul one a = a)
    (anti : ∀ a b, le a b → le b a → a = b)
    (mono : ∀ a b c, le a b → le (mul c a) (mul c b))
    (via : ∀ i j k, le (R i k) (mul (R i j) (R j k)))
    (o : P) (back : ∀ i, mul (R i o) (R o i) = one) :
    ∀ i j, R i j = mul (R i o) (R o j) :=
  fun i j => exact_composition mul one le R assoc unit anti mono via i o j (back i)

/-- Sufficient laws for a tick metric after dropping inverses. -/
structure TickMetric (P : Type) (d : P → P → Nat) : Prop where
  sep : ∀ x y, d x y = 0 ↔ x = y
  symm : ∀ x y, d x y = d y x
  triangle : ∀ x y z, d x z ≤ d x y + d y z

theorem project {V P : Type} (add : V → V → V) (le : V → V → Prop)
    (reverse : V → V) (zero : V) (len : V → Nat) (R : P → P → V)
    (sep : ∀ x y, R x y = zero ↔ x = y)
    (flip : ∀ x y, R y x = reverse (R x y))
    (via : ∀ x y z, le (R x z) (add (R x y) (R y z)))
    (faithful : ∀ a, len a = 0 ↔ a = zero)
    (symm : ∀ a, len (reverse a) = len a)
    (mono : ∀ a b, le a b → len a ≤ len b)
    (subadd : ∀ a b, len (add a b) ≤ len a + len b) :
    TickMetric P (fun x y => len (R x y)) where
  sep x y := (faithful _).trans (sep _ _)
  symm x y := by rw [flip x y, symm]
  triangle x y z := Nat.le_trans (mono _ _ (via x y z)) (subadd _ _)

/- Two directed channels. Reversal swaps them, independently accumulated
   lengths cannot cancel. This is a product of familiar directed distances. -/
abbrev Channels := Nat × Nat
def plus (a b : Channels) : Channels := (a.1 + b.1, a.2 + b.2)
def below (a b : Channels) := a.1 ≤ b.1 ∧ a.2 ≤ b.2
def size (a : Channels) := a.1 + a.2
def step (x y : Nat) : Channels := (y - x, x - y)
def dist (x y : Nat) := size (step x y)

theorem plus_assoc (a b c : Channels) :
    plus (plus a b) c = plus a (plus b c) := by
  simp [plus, Nat.add_assoc]

theorem plus_unit (a : Channels) : plus (0, 0) a = a ∧ plus a (0, 0) = a := by
  simp [plus]

theorem plus_mono (a b c : Channels) (h : below a b) :
    below (plus a c) (plus b c) ∧ below (plus c a) (plus c b) := by
  unfold below at *
  unfold plus
  simp only
  omega

theorem below_order :
    (∀ a, below a a) ∧ (∀ a b c, below a b → below b c → below a c) ∧
    (∀ a b, below a b → below b a → a = b) := by
  unfold below
  refine ⟨fun a => ⟨Nat.le_refl _, Nat.le_refl _⟩, ?_, ?_⟩
  · intro a b c h g
    omega
  · intro a b h g
    exact Prod.ext (by omega) (by omega)

theorem via (x y z : Nat) : below (step x z) (plus (step x y) (step y z)) := by
  simp only [step, below, plus]
  omega

theorem metric : TickMetric Nat dist := by
  apply project plus below Prod.swap (0,0) size step
  · intro x y
    simp only [step, Prod.mk.injEq]
    omega
  · intro x y
    rfl
  · exact via
  · intro a
    cases a
    simp only [size, Prod.mk.injEq]
    omega
  · intro a
    exact Nat.add_comm _ _
  · intro a b h
    exact Nat.add_le_add h.1 h.2
  · intro a b
    simp only [plus, size]
    omega

/-- Three distinct vertices witness strict composition. Direction is lost
    under projection, and a positive step has no additive inverse. -/
theorem witness :
    below (step 0 1) (plus (step 0 2) (step 2 1)) ∧
    step 0 1 ≠ plus (step 0 2) (step 2 1) ∧
    step 0 1 ≠ step 1 0 ∧ dist 0 1 = dist 1 0 ∧
    ∀ b, plus (step 0 1) b ≠ (0, 0) := by
  refine ⟨via _ _ _, by decide, by decide, rfl, ?_⟩
  intro b h
  have impossible := congrArg Prod.fst h
  simp [step, plus] at impossible

/-- With a common clock, floor midpoint and ceil radius of each request
    bracket give a deterministic certificate for every pair of events. -/
def mid (a b : Nat) := (a + b) / 2
def radius (a b : Nat) := (b - a + 1) / 2

theorem bracket (a t b : Nat) (ha : a ≤ t) (hb : t ≤ b) :
    dist (mid a b) t ≤ radius a b := by
  unfold dist size step mid radius
  simp only
  omega

theorem interval_certificate (a t b c u d : Nat)
    (ha : a ≤ t) (hb : t ≤ b) (hc : c ≤ u) (hd : u ≤ d) :
    dist (dist (mid a b) (mid c d)) (dist t u) ≤ radius a b + radius c d := by
  have first := bracket a t b ha hb
  have second := bracket c u d hc hd
  simp only [dist, step, size] at *
  omega

end UWTRecovery
