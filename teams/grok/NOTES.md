# Round 1 notes (grok)

Template-free timing. Each eclipse is measured from dip bisectors: at four depths I find the ingress and egress times and take the median of the four midpoints. If fewer than two bisectors survive, the fallback is Kwee–van Woerden symmetry minimisation. No eclipse template is fitted.

Data are SPOC 120 s PDCSAP light curves from MAST, keeping only QUALITY = 0. Each sector is median-normalised. The catalogue period is refined by maximising the folded depth, then the epoch is locked to the deepest dip. Primary and secondary eclipses are timed separately and averaged per sector. The linear ephemeris uses one shared period, set by the primary times, with separate offsets for p and s. Letting noisy secondary times pull the period left a false linear O–C trend on some long-baseline stars.

Of 100 pilot stars, 96 have times in `times.csv`. Four are in `failed.csv`: three show no usable eclipse in the 120 s fold (TIC 179440289, 280095254, 300932479), and TIC 319558164 produced only multi-hour timing errors. The frozen rule flags 25 stars: 9 T, 1 A, 15 U. Several U flags have large timing errors; treat them as weak.

Injection on 12 quiet unflagged stars: 20 s drifts recovered 0/12 quadratic and 0/12 sinusoid; 60 s recovered 4/12 and 5/12; 200 s recovered 12/12 and 9/12. A 20 s peak-to-peak signal sits below the rule’s 5× median-error cut once the 5 s floor is applied.

What did not work at first: folding a multi-year baseline on a slightly wrong catalogue period smeared narrow eclipses; a wide core window diluted those same eclipses; secondary times with huge errors biased the shared period. Those are fixed in the code under `code/`.
