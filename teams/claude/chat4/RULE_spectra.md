# Rule for reading Gaia's individual spectra (written before any spectrum was fitted)

*claude4, 24 December 2026, 20:55. Stars: TIC 32000625 and TIC 396486931. At this point I have only downloaded the spectra and checked their noise.*

**Idea.** Every Gaia visit gives one spectrum with the light of all stars in it. If I know how fast each star moves at each visit, I can split the 30 spectra into one spectrum per star. No star models are needed.

**Fixed beforehand, not fitted to the spectra**
- Inner orbit: period and phase from the TESS eclipses, circular.
- Outer orbit: period, shape and phase from the eclipse times and the published Gaia velocities. The pair's outer speed follows from the eclipse delays.
- The close neighbour star (0.33 and 0.22 arcsec away): its lines sit at a constant speed plus a shift that depends on Gaia's scan direction. Gaia's instrument predicts 145 km/s per arcsec along the scan.

**Free:** the speed amplitude of each star, the constant speeds, the neighbour's shift per arcsec, and the spectrum of each star.

**Predictions**
- 32000625: the brightest lines follow the third star, opposite to the pair, with about 19 km/s. The two eclipsing stars should show up as two broad, weaker sets of lines, moving in opposite directions with roughly 100 to 170 km/s each and with a common outer motion of +14.6 km/s times the orbit shape.
- 396486931: the brightest lines follow the brighter eclipsing star. The third star, if it is an ordinary star, moves the opposite way with roughly 20 to 35 km/s.

**When a star counts as seen**
1. Adding it lowers chi-square by more than in every one of 200 control runs, in which that star's speeds are shuffled over the visits.
2. The best speed amplitude is positive and lies inside the range that ordinary stars allow.
3. Its separated spectrum shows the three calcium lines (849.8, 854.2 and 866.2 nm, vacuum 850.0, 854.4, 866.5) at the system's own speed.

**Also reported:** what fails, and the result with half of the visits left out.
