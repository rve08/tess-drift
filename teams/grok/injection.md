# Injection-recovery tests

Fake drifts were added to real SPOC 120 s light curves by resampling:
`f_new(t) = f_old(t - dt(t))`, so every eclipse moves later by `dt`.
Two drift shapes were used, each with peak-to-peak amplitude 20, 60 and 200 s:

- quadratic: `dt` is a parabola, zero at mid-baseline and largest at the ends
- sinusoid: one cycle over half the star's observed baseline

The same bisector pipeline and the frozen detection rule were then run.
A trial counts as recovered if the star is flagged.
Stars were chosen from the measured sample: unflagged on the real data,
at least 10 sectors with a primary time, median error below 40 s,
and real peak-to-peak O-C below 150 s. Up to 12 such stars were used.
The frozen rule requires peak-to-peak O-C of at least 5 times the median error,
and the error floor is 5 s, so a 20 s drift is below the detection threshold
unless the measured scatter is unusually small.

Stars used (12): 256640207, 343326909, 358018612, 299091036, 351287412, 352979549, 141525324, 305399324, 364398410, 316450573, 470085533, 387562256

## Recovery counts

| drift | 20 s | 60 s | 200 s |
|---|---|---|---|
| quadratic | 0/12 | 4/12 | 12/12 |
| sinusoid | 0/12 | 5/12 | 9/12 |

## Per-trial results

tic,shape,p2p_s,recovered,class,delta_bic,peak_to_peak_s,median_err_s,n_primary_sectors,note
256640207,quadratic,20,no,,12.16,26.07,6.78,10,"not flagged; quadratic delta-BIC 12.2; delta-BIC 12.2 <= 20; p2p 26.1s < 5x median err 6.8s; drop-one min delta-BIC 8.2 <= 10"
256640207,sinusoid,20,no,,0.41,16.27,6.77,10,"not flagged; quadratic delta-BIC 0.4; delta-BIC 0.4 <= 20; p2p 16.3s < 5x median err 6.8s; drop-one min delta-BIC -0.7 <= 10"
256640207,quadratic,60,yes,T,106.66,59.28,7.05,10,"quadratic delta-BIC 106.7; drop-one min 86.7; shared sectors 10"
256640207,sinusoid,60,yes,T,27.29,36.20,6.62,10,"sinusoid delta-BIC 27.3; drop-one min 17.8; shared sectors 10; sinusoid P=837.5 d amp=27.8 s"
256640207,quadratic,200,yes,T,830.63,205.05,7.55,10,"quadratic delta-BIC 830.6; drop-one min 560.8; shared sectors 10"
256640207,sinusoid,200,yes,T,385.94,109.70,6.59,10,"sinusoid delta-BIC 385.9; drop-one min 295.0; shared sectors 10; sinusoid P=855.7 d amp=88.6 s"
343326909,quadratic,20,no,,0.47,20.47,7.39,10,"not flagged; quadratic delta-BIC 0.5; delta-BIC 0.5 <= 20; p2p 20.5s < 5x median err 7.4s; drop-one min delta-BIC -2.0 <= 10"
343326909,sinusoid,20,no,,6.96,29.92,7.41,10,"not flagged; sinusoid delta-BIC 7.0; delta-BIC 7.0 <= 20; p2p 29.9s < 5x median err 7.4s; drop-one min delta-BIC 1.2 <= 10"
343326909,quadratic,60,no,,51.94,53.38,7.02,10,"not flagged; quadratic delta-BIC 51.9; drop-one min delta-BIC -0.8 <= 10"
343326909,sinusoid,60,yes,U,83.41,64.47,6.99,10,"sinusoid delta-BIC 83.4; drop-one min 25.7; shared sectors 10; sinusoid P=1111.8 d amp=37.1 s"
343326909,quadratic,200,yes,T,768.59,173.89,7.20,10,"quadratic delta-BIC 768.6; drop-one min 12.4; shared sectors 10"
343326909,sinusoid,200,yes,T,964.81,192.08,6.81,10,"sinusoid delta-BIC 964.8; drop-one min 393.6; shared sectors 10; sinusoid P=1019.3 d amp=113.7 s"
358018612,quadratic,20,no,,2.75,23.50,10.13,11,"not flagged; quadratic delta-BIC 2.8; delta-BIC 2.8 <= 20; p2p 23.5s < 5x median err 10.1s; drop-one min delta-BIC 0.5 <= 10"
358018612,sinusoid,20,no,,-0.59,26.08,10.14,11,"not flagged; sinusoid delta-BIC -0.6; delta-BIC -0.6 <= 20; p2p 26.1s < 5x median err 10.1s; drop-one min delta-BIC -1.9 <= 10"
358018612,quadratic,60,yes,T,40.42,56.70,9.95,11,"quadratic delta-BIC 40.4; drop-one min 25.1; shared sectors 11"
358018612,sinusoid,60,yes,U,35.20,61.07,10.18,11,"sinusoid delta-BIC 35.2; drop-one min 20.7; shared sectors 11; sinusoid P=836.2 d amp=29.4 s"
358018612,quadratic,200,yes,T,430.35,189.44,10.74,11,"quadratic delta-BIC 430.4; drop-one min 297.3; shared sectors 11"
358018612,sinusoid,200,yes,T,377.42,193.17,10.94,11,"sinusoid delta-BIC 377.4; drop-one min 247.1; shared sectors 11; sinusoid P=836.2 d amp=92.9 s"
299091036,quadratic,20,no,,3.93,46.69,12.72,10,"not flagged; sinusoid delta-BIC 3.9; delta-BIC 3.9 <= 20; p2p 46.7s < 5x median err 12.7s; drop-one min delta-BIC 1.8 <= 10"
299091036,sinusoid,20,no,,10.68,48.99,12.79,10,"not flagged; sinusoid delta-BIC 10.7; delta-BIC 10.7 <= 20; p2p 49.0s < 5x median err 12.8s; drop-one min delta-BIC 4.7 <= 10"
299091036,quadratic,60,no,,8.13,62.62,12.90,10,"not flagged; sinusoid delta-BIC 8.1; delta-BIC 8.1 <= 20; p2p 62.6s < 5x median err 12.9s; drop-one min delta-BIC 1.9 <= 10"
299091036,sinusoid,60,no,,19.06,64.81,12.62,10,"not flagged; sinusoid delta-BIC 19.1; delta-BIC 19.1 <= 20; drop-one min delta-BIC 9.6 <= 10"
299091036,quadratic,200,yes,T,137.14,160.69,13.21,10,"quadratic delta-BIC 137.1; drop-one min 22.2; shared sectors 10"
299091036,sinusoid,200,yes,T,98.02,127.90,13.03,10,"sinusoid delta-BIC 98.0; drop-one min 60.1; shared sectors 10; sinusoid P=28.0 d amp=104.1 s"
351287412,quadratic,20,no,,-1.79,51.48,15.55,11,"not flagged; quadratic delta-BIC -1.8; delta-BIC -1.8 <= 20; p2p 51.5s < 5x median err 15.5s; drop-one min delta-BIC -2.2 <= 10"
351287412,sinusoid,20,no,,-0.95,58.09,15.37,11,"not flagged; quadratic delta-BIC -0.9; delta-BIC -0.9 <= 20; p2p 58.1s < 5x median err 15.4s; drop-one min delta-BIC -1.6 <= 10"
351287412,quadratic,60,no,,14.46,64.17,15.04,11,"not flagged; sinusoid delta-BIC 14.5; delta-BIC 14.5 <= 20; p2p 64.2s < 5x median err 15.0s; drop-one min delta-BIC -0.2 <= 10"
351287412,sinusoid,60,yes,U,29.12,90.41,13.62,11,"sinusoid delta-BIC 29.1; drop-one min 15.7; shared sectors 11; sinusoid P=697.1 d amp=44.0 s"
351287412,quadratic,200,yes,T,253.58,212.08,13.92,11,"quadratic delta-BIC 253.6; drop-one min 19.4; shared sectors 11"
351287412,sinusoid,200,yes,T,337.12,218.70,13.07,11,"sinusoid delta-BIC 337.1; drop-one min 226.3; shared sectors 11; sinusoid P=968.5 d amp=103.3 s"
352979549,quadratic,20,no,,-0.64,22.56,16.39,16,"not flagged; quadratic delta-BIC -0.6; delta-BIC -0.6 <= 20; p2p 22.6s < 5x median err 16.4s; drop-one min delta-BIC -1.3 <= 10"
352979549,sinusoid,20,no,,0.86,21.60,10.08,16,"not flagged; quadratic delta-BIC 0.9; delta-BIC 0.9 <= 20; p2p 21.6s < 5x median err 10.1s; drop-one min delta-BIC -0.2 <= 10"
352979549,quadratic,60,no,,16.86,55.25,16.62,16,"not flagged; quadratic delta-BIC 16.9; delta-BIC 16.9 <= 20; p2p 55.2s < 5x median err 16.6s"
352979549,sinusoid,60,yes,T,39.25,53.23,10.05,16,"sinusoid delta-BIC 39.3; drop-one min 31.1; shared sectors 16; sinusoid P=904.6 d amp=25.7 s"
352979549,quadratic,200,yes,T,191.78,177.91,17.37,16,"quadratic delta-BIC 191.8; drop-one min 160.6; shared sectors 16"
352979549,sinusoid,200,yes,T,141.11,162.98,16.92,16,"sinusoid delta-BIC 141.1; drop-one min 114.9; shared sectors 16; sinusoid P=904.6 d amp=81.9 s"
141525324,quadratic,20,no,,21.68,97.67,16.66,10,"not flagged; sinusoid delta-BIC 21.7; drop-one min delta-BIC -0.4 <= 10"
141525324,sinusoid,20,no,,4.12,90.24,18.18,10,"not flagged; sinusoid delta-BIC 4.1; delta-BIC 4.1 <= 20; p2p 90.2s < 5x median err 18.2s; drop-one min delta-BIC -2.2 <= 10"
141525324,quadratic,60,yes,U,75.60,136.01,15.07,10,"sinusoid delta-BIC 75.6; drop-one min 14.7; shared sectors 10; sinusoid P=27.0 d amp=109.4 s"
141525324,sinusoid,60,no,,14.10,122.84,15.85,10,"not flagged; sinusoid delta-BIC 14.1; delta-BIC 14.1 <= 20; drop-one min delta-BIC 9.0 <= 10"
141525324,quadratic,200,yes,U,353.17,280.66,15.12,10,"quadratic delta-BIC 353.2; drop-one min 112.6; shared sectors 10"
141525324,sinusoid,200,yes,T,220.81,210.82,13.50,10,"sinusoid delta-BIC 220.8; drop-one min 168.9; shared sectors 10; sinusoid P=818.3 d amp=117.0 s"
305399324,quadratic,20,no,,3.24,60.48,19.28,10,"not flagged; quadratic delta-BIC 3.2; delta-BIC 3.2 <= 20; p2p 60.5s < 5x median err 19.3s; drop-one min delta-BIC -0.5 <= 10"
305399324,sinusoid,20,no,,-1.54,37.91,18.90,10,"not flagged; quadratic delta-BIC -1.5; delta-BIC -1.5 <= 20; p2p 37.9s < 5x median err 18.9s; drop-one min delta-BIC -2.1 <= 10"
305399324,quadratic,60,no,,18.19,90.43,16.30,10,"not flagged; quadratic delta-BIC 18.2; delta-BIC 18.2 <= 20; drop-one min delta-BIC 8.0 <= 10"
305399324,sinusoid,60,no,,-2.30,41.09,17.44,10,"not flagged; quadratic delta-BIC -2.3; delta-BIC -2.3 <= 20; p2p 41.1s < 5x median err 17.4s; drop-one min delta-BIC -2.2 <= 10"
305399324,quadratic,200,yes,T,163.80,195.95,17.51,10,"quadratic delta-BIC 163.8; drop-one min 86.6; shared sectors 10"
305399324,sinusoid,200,yes,T,45.79,124.19,18.88,10,"sinusoid delta-BIC 45.8; drop-one min 32.6; shared sectors 10; sinusoid P=825.0 d amp=62.3 s"
364398410,quadratic,20,no,,-1.29,58.52,20.27,11,"not flagged; quadratic delta-BIC -1.3; delta-BIC -1.3 <= 20; p2p 58.5s < 5x median err 20.3s; drop-one min delta-BIC -2.1 <= 10"
364398410,sinusoid,20,no,,-2.39,53.67,20.28,11,"not flagged; quadratic delta-BIC -2.4; delta-BIC -2.4 <= 20; p2p 53.7s < 5x median err 20.3s; drop-one min delta-BIC -2.3 <= 10"
364398410,quadratic,60,no,,3.18,81.56,23.78,11,"not flagged; quadratic delta-BIC 3.2; delta-BIC 3.2 <= 20; p2p 81.6s < 5x median err 23.8s; drop-one min delta-BIC 0.3 <= 10"
364398410,sinusoid,60,no,,-2.34,75.28,24.00,11,"not flagged; quadratic delta-BIC -2.3; delta-BIC -2.3 <= 20; p2p 75.3s < 5x median err 24.0s; drop-one min delta-BIC -2.3 <= 10"
364398410,quadratic,200,yes,U,56.05,143.35,17.21,11,"quadratic delta-BIC 56.1; drop-one min 19.9; shared sectors 11"
364398410,sinusoid,200,no,,10.72,139.26,23.37,11,"not flagged; sinusoid delta-BIC 10.7; delta-BIC 10.7 <= 20; drop-one min delta-BIC 3.2 <= 10"
316450573,quadratic,20,no,,1.49,26.54,9.37,11,"not flagged; quadratic delta-BIC 1.5; delta-BIC 1.5 <= 20; p2p 26.5s < 5x median err 9.4s; drop-one min delta-BIC -0.0 <= 10"
316450573,sinusoid,20,no,,-2.30,25.48,9.67,11,"not flagged; sinusoid delta-BIC -2.3; delta-BIC -2.3 <= 20; p2p 25.5s < 5x median err 9.7s; drop-one min delta-BIC -2.3 <= 10"
316450573,quadratic,60,yes,T,37.13,62.31,9.83,11,"quadratic delta-BIC 37.1; drop-one min 24.4; shared sectors 11"
316450573,sinusoid,60,no,,20.98,43.30,9.48,11,"not flagged; sinusoid delta-BIC 21.0; p2p 43.3s < 5x median err 9.5s; drop-one min delta-BIC 7.9 <= 10"
316450573,quadratic,200,yes,T,201.92,331.15,9.48,11,"quadratic delta-BIC 201.9; drop-one min 109.0; shared sectors 11"
316450573,sinusoid,200,yes,T,203.20,155.58,11.08,11,"sinusoid delta-BIC 203.2; drop-one min 117.1; shared sectors 11; sinusoid P=855.2 d amp=92.0 s"
470085533,quadratic,20,no,,-2.04,51.19,30.98,12,"not flagged; quadratic delta-BIC -2.0; delta-BIC -2.0 <= 20; p2p 51.2s < 5x median err 31.0s; drop-one min delta-BIC -2.2 <= 10"
470085533,sinusoid,20,no,,-2.11,33.52,31.25,12,"not flagged; quadratic delta-BIC -2.1; delta-BIC -2.1 <= 20; p2p 33.5s < 5x median err 31.3s; drop-one min delta-BIC -2.2 <= 10"
470085533,quadratic,60,no,,0.89,62.04,30.34,12,"not flagged; quadratic delta-BIC 0.9; delta-BIC 0.9 <= 20; p2p 62.0s < 5x median err 30.3s; drop-one min delta-BIC -0.0 <= 10"
470085533,sinusoid,60,no,,-0.19,54.85,30.36,12,"not flagged; quadratic delta-BIC -0.2; delta-BIC -0.2 <= 20; p2p 54.8s < 5x median err 30.4s; drop-one min delta-BIC -1.0 <= 10"
470085533,quadratic,200,yes,T,45.53,166.05,30.28,12,"quadratic delta-BIC 45.5; drop-one min 31.0; shared sectors 12"
470085533,sinusoid,200,no,,16.37,156.26,30.27,12,"not flagged; sinusoid delta-BIC 16.4; delta-BIC 16.4 <= 20; drop-one min delta-BIC 9.8 <= 10"
387562256,quadratic,20,no,,-1.31,155.13,33.93,10,"not flagged; quadratic delta-BIC -1.3; delta-BIC -1.3 <= 20; p2p 155.1s < 5x median err 33.9s; drop-one min delta-BIC -2.0 <= 10"
387562256,sinusoid,20,no,,-2.30,146.51,33.68,10,"not flagged; quadratic delta-BIC -2.3; delta-BIC -2.3 <= 20; p2p 146.5s < 5x median err 33.7s; drop-one min delta-BIC -2.2 <= 10"
387562256,quadratic,60,no,,1.49,187.28,33.65,10,"not flagged; quadratic delta-BIC 1.5; delta-BIC 1.5 <= 20; drop-one min delta-BIC -0.5 <= 10"
387562256,sinusoid,60,no,,-2.15,142.02,33.89,10,"not flagged; quadratic delta-BIC -2.2; delta-BIC -2.2 <= 20; p2p 142.0s < 5x median err 33.9s; drop-one min delta-BIC -2.2 <= 10"
387562256,quadratic,200,yes,T,26.90,293.32,36.69,10,"quadratic delta-BIC 26.9; drop-one min 18.4; shared sectors 10"
387562256,sinusoid,200,no,,8.90,154.95,35.78,10,"not flagged; sinusoid delta-BIC 8.9; delta-BIC 8.9 <= 20; p2p 154.9s < 5x median err 35.8s; drop-one min delta-BIC 5.4 <= 10"
