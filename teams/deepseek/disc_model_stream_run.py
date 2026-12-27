import time
import numpy as np
import disc_model_fit as F
import disc_model_stream as S

t0 = time.time()
# --- A: one lagged cloud
dataA = F.binned_curve("A")
startsA = []
for lag in [0.065, 0.0765, 0.085]:
    for (a, b, th, tau) in [(0.5, 0.35, 0.0, .85), (0.45, .45, .5, .9), (0.6, .25, -.5, .8)]:
        startsA.append([lag, a, b, th, tau])
bestA = S.fit_stream("A", dataA, 1, [None], starts=startsA, max_nfev=500)
print("A stream1 chi2", round(bestA[0], 1), "params", np.round(bestA[1], 3),
      "sec", round(time.time() - t0, 1), flush=True)

# --- B: two clouds (narrow fixed at lag 0 + one broad)
dataB = F.binned_curve("B")
dims0 = [(.13, .12, 0.0)]
startsB2 = []
for lag in [0.15, 0.2, 0.25, 0.3, 0.33]:
    for (a, b, tau) in [(.3, .25, .2), (.55, .4, .2), (.4, .2, .25)]:
        startsB2.append(S.start_vector(2, [0.0, None], [0.0, lag], dims0 + [(a, b, 0.0)], [.37, tau]))
bestB2 = S.fit_stream("B", dataB, 2, [0.0, None], starts=startsB2, max_nfev=500)
print("B stream2 chi2", round(bestB2[0], 1), "params", np.round(bestB2[1], 3),
      "sec", round(time.time() - t0, 1), flush=True)

# --- B: three clouds
startsB3 = []
for l1 in [0.14, 0.17, 0.2]:
    for l2 in [0.29, 0.32, 0.35]:
        startsB3.append(S.start_vector(3, [0.0, None, None], [0.0, l1, l2],
                                       dims0 + [(.3, .25, 0.0), (.55, .45, 0.0)], [.37, .18, .22]))
bestB3 = S.fit_stream("B", dataB, 3, [0.0, None, None], starts=startsB3, max_nfev=600)
print("B stream3 chi2", round(bestB3[0], 1), "params", np.round(bestB3[1], 3),
      "sec", round(time.time() - t0, 1), flush=True)

np.save("disc_stream_best_A.npy", bestA[1])
np.save("disc_stream_best_B2.npy", bestB2[1])
np.save("disc_stream_best_B3.npy", bestB3[1])
