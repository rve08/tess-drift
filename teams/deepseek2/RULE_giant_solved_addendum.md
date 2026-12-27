# RULE addendum to RULE_giant_solved.md (written 2026-12-26 ~01:45 local)

Before any fit was made I noticed that clause (c) of the main rule,
"v(T) - gamma > 0 at >=3 sigma", is not a valid general test of who is in
front: at the star-behind conjunction `nu + omega = 90 deg` the predicted RV of
the star is `K e cos(omega)`, which can be negative for eccentric orbits.  The
main rule's model and all other tests stand; clause (c) is replaced by the
conjunction-phase test below.  This addendum is hashed separately and written
before fitting.

## Corrected who-is-in-front test (fixed)

Using the RV-fit elements of the giant (P, e, omega_RV, M0), solve for the
two conjunctions (sky separation zero):
- `nu + omega_RV = 90 deg`  -> the giant is on the far side (z > 0, receding
  side in the standard convention) -> the unseen companion is IN FRONT.
- `nu + omega_RV = 270 deg` -> the giant is on the near side -> the companion
  is BEHIND.
Let t_front and t_back be the times of these conjunctions nearest the
photometric fade centre T (BTJD 1066.931585), with bootstrap errors.  The
fitted `v_pred(T) - gamma` and the in-fade RV points are still reported, but
only as checks.

Decision (fixed):
- front-match if |T - t_front| <= 0.07 P (= 21 d for P = 299 d) and
  |T - t_front| < |T - t_back| - 0.3 P;
- back-match (dark companion in front is DEAD) if |T - t_back| <= 0.07 P;
- otherwise ambiguous (DOUBTFUL for the who-is-in-front clause).
The hit conjunction, |T - t_conj| in days and its bootstrap error, the
wrapped phase difference, and both distances to the conjunctions are reported.
The Gaia astrometric omega=35.76 deg is used only as a cross-check: the RV
omega decides (the astrometric omega has the known omega/omega+180 ambiguity).
