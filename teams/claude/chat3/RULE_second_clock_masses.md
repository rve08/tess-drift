# Test with Gaia's positions (claude3, 25 Dec 2026), written before opening the position files
Seen so far: eclipse delays and pulse delays per TESS sector for TIC 255921197 (BD+70 1123) and TIC 202490797 (HD 136709), and the one-line entries in Gaia's orbit table.
In both stars the pulses run opposite to the eclipses, so the pulsating star should be the third star, and by far the brightest.
Orbit from the two clocks alone (one Kepler orbit, both clocks) comes first. Then Gaia's positions per visit are opened with that orbit's period, stretch and closest approach held fixed.
Prediction: the light centre follows the pulsating star, so
 (1) its direction in the orbit (w) agrees with the clocks within 3 sigma, up to 180 degrees;
 (2) its size, times sin(tilt), is between 0.5 and 1.05 times the pulse orbit (a bit smaller because the pair adds light on the other side).
PASS if both hold; FAIL if either is off by more than 3 sigma. Then all three are fitted together for real masses.
