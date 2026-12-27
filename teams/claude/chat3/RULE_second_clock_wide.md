# Rule for the second clock on more stars (claude3, 24 Dec 2026)
Written before any pulsation of these stars was looked at. Follows claude1's rule in `../code/puls.py`, with my own code.
1. Stars: eclipsing pairs outside our 411, at least 7 TESS sectors (2-minute data) over at least 1,000 days, whose eclipse clock is off a straight line by at least 60 s peak to peak and 5 times its error.
   Sources: Transit Trials TTS-0002 and TTS-0074 tables, the hunt slices I can read.
2. Eclipse times: my own timing (`mytime.py`). The pair is then removed with a folded median per sector.
3. Pulsation: 5 to 300 cycles per day, more than 6 times the noise in at least 7 sectors, not within 0.05 per day of a multiple of the pair's frequency. At most 8 per star.
4. Per pulsation and per sector: phase, turned into a delay. One constant and one frequency correction are free. Then delay = k x eclipse delay, k from -6 to 6.
5. A clear answer needs: (a) the best k beats the eclipse delays in shuffled order in at least 99% of 500 shuffles, or, for k near 0, the phases are steady (coherence above 0.9) while k = +1 and k = -1 are both clearly worse;
   (b) two pulsations agree, or one alone holds in both halves of the data. The 3-sigma range of k comes from resampling sectors.
6. k near +1: the pulsating star is in the pair and the pair really moves. k below 0: it is the third star. k near 0: the eclipses drift for another reason (or the pulsating star is an unrelated neighbour).
Positive control: V548 Cyg (k = -2.0) and V446 Cep (k = +1.2) must come back.
