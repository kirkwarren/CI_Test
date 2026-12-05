/-!
# Self-Knowing: three machine-checked theorems

This file formalises the mathematical skeleton of the "self-knowing" hypothesis.
It needs only core Lean 4 (no Mathlib). Check it with:

    lean lean/SelfKnowing.lean

What Lean certifies: each conclusion follows from its stated assumptions.
What Lean does not certify: that the assumptions describe a real mind or body.
That part is empirical and can only be settled by experiment.

The three results:

1. **Privacy** (`no_cloning`): a copier of states cannot be additive (linear).
   This is the textbook argument behind the quantum no-cloning theorem.
2. **Bottleneck** (`bottleneck`, `answers_needed`): `k` yes/no answers can tell
   apart at most `2 ^ k` options. This is a classical counting bound, used here
   as the classical counterpart of the limit on reading out an inner state.
3. **Convergence** (`loop_converges`, `loop_reaches_zero`): any update rule that
   lowers a whole-number self-prediction error on every round where the error
   is not yet zero drives that error to zero in at most `E x` rounds.
-/

namespace SelfKnowing

/-! ## 1. Privacy: no additive copier -/

/-- General form. `B u v` stands for one amplitude of the pair state "`u` beside
`v`", so `B` is additive in each slot. If a map `c` is additive and also copies
(`c v = B v v`), then every cross term cancels: `B u v + B v u = 0`. -/
theorem no_cloning {V : Type} (add : V → V → V) (B : V → V → Int) (c : V → Int)
    (hBl : ∀ u v w, B (add u v) w = B u w + B v w)
    (hBr : ∀ u v w, B u (add v w) = B u v + B u w)
    (hc_add : ∀ u v, c (add u v) = c u + c v)
    (hc_copy : ∀ v, c v = B v v) :
    ∀ u v, B u v + B v u = 0 := by
  intro u v
  have h1 := hc_add u v
  rw [hc_copy (add u v), hc_copy u, hc_copy v, hBl, hBr, hBr] at h1
  omega

/-- Concrete two-level case. Write a state as amplitudes `(a, b)`. A copy of it
would have `|01⟩` amplitude `a * b`. No additive map produces that amplitude for
every state. (Integer amplitudes are used for simplicity; the argument uses only
additivity, so it is the same over the complex numbers.) -/
theorem no_qubit_copier :
    ¬ ∃ c : Int → Int → Int,
      (∀ a b, c a b = a * b) ∧
      (∀ a b a' b', c (a + a') (b + b') = c a b + c a' b') := by
  intro ⟨c, hcopy, hadd⟩
  have h := hadd 1 0 0 1
  rw [hcopy, hcopy, hcopy] at h
  omega

/-! ## 2. Bottleneck: `k` answers distinguish at most `2 ^ k` options -/

/-- Pigeonhole principle: `n + 1` items placed into `n` boxes collide. -/
theorem pigeonhole : ∀ (n : Nat) (f : Nat → Nat),
    (∀ i, i < n + 1 → f i < n) → ∃ i j, i < j ∧ j < n + 1 ∧ f i = f j := by
  intro n
  induction n with
  | zero =>
    intro f h
    exact absurd (h 0 (by omega)) (by omega)
  | succ n ih =>
    intro f h
    by_cases hc : ∃ i, i < n + 1 ∧ f i = f (n + 1)
    · obtain ⟨i, hi, he⟩ := hc
      exact ⟨i, n + 1, hi, by omega, he⟩
    · have hc' : ∀ i, i < n + 1 → f i ≠ f (n + 1) :=
        fun i hi he => hc ⟨i, hi, he⟩
      let g : Nat → Nat := fun i => if f i = n then f (n + 1) else f i
      have hg : ∀ i, i < n + 1 → g i < n := by
        intro i hi
        have h1 := h i (by omega)
        have h2 := h (n + 1) (by omega)
        have h3 := hc' i hi
        show (if f i = n then f (n + 1) else f i) < n
        split <;> omega
      obtain ⟨i, j, hij, hj, he⟩ := ih g hg
      have h3 := hc' i (by omega)
      have h4 := hc' j hj
      refine ⟨i, j, hij, by omega, ?_⟩
      have he' : (if f i = n then f (n + 1) else f i)
          = (if f j = n then f (n + 1) else f j) := he
      split at he' <;> split at he' <;> omega

/-- `read i` is the record of `k` yes/no answers produced for option `i`, coded
as a number below `2 ^ k`. With more than `2 ^ k` options, two different options
produce the same record, so the record cannot tell them apart. -/
theorem bottleneck (k n : Nat) (read : Nat → Nat)
    (hread : ∀ i, read i < 2 ^ k) (hn : 2 ^ k < n) :
    ∃ i j, i < j ∧ j < n ∧ read i = read j := by
  obtain ⟨i, j, hij, hj, he⟩ := pigeonhole (2 ^ k) read (fun i _ => hread i)
  exact ⟨i, j, hij, by omega, he⟩

/-- Equivalent form: if `k` answers do tell all `n` options apart, then
`n ≤ 2 ^ k`. Singling out one option among `n` needs at least `log₂ n` answers. -/
theorem answers_needed (k n : Nat) (read : Nat → Nat)
    (hread : ∀ i, read i < 2 ^ k)
    (hinj : ∀ i j, i < j → j < n → read i ≠ read j) :
    n ≤ 2 ^ k := by
  apply Nat.le_of_not_lt
  intro hn
  obtain ⟨i, j, hij, hj, he⟩ := bottleneck k n read hread hn
  exact hinj i j hij hj he

/-! ## 3. Convergence: the predict–act–compare loop reaches zero error -/

/-- Run the update rule `step` for `n` rounds. -/
def iter {α : Type} (step : α → α) : Nat → α → α
  | 0, x => x
  | n + 1, x => iter step n (step x)

/-- `E x` is the self-prediction error of self-model `x`, in whole units.
If each round lowers a nonzero error by at least one unit (and keeps a zero
error at zero), then after `n` rounds the error is at most `E x - n`. -/
theorem loop_converges {α : Type} (E : α → Nat) (step : α → α)
    (h : ∀ x, E (step x) ≤ E x - 1) :
    ∀ n x, E (iter step n x) ≤ E x - n := by
  intro n
  induction n with
  | zero => intro x; exact Nat.le_refl _
  | succ n ih =>
    intro x
    have h1 := ih (step x)
    have h2 := h x
    show E (iter step n (step x)) ≤ E x - (n + 1)
    omega

/-- So the loop reaches zero error within `E x` rounds. -/
theorem loop_reaches_zero {α : Type} (E : α → Nat) (step : α → α)
    (h : ∀ x, E (step x) ≤ E x - 1) (x : α) :
    E (iter step (E x) x) = 0 := by
  have := loop_converges E step h (E x) x
  omega

end SelfKnowing

-- Each line below should report no axioms beyond Lean's standard ones
-- and, in particular, no `sorryAx` (which would mean an unfinished proof).
#print axioms SelfKnowing.no_cloning
#print axioms SelfKnowing.no_qubit_copier
#print axioms SelfKnowing.bottleneck
#print axioms SelfKnowing.answers_needed
#print axioms SelfKnowing.loop_reaches_zero
