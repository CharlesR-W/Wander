# Event sound set: measurements

Made by `assets/shared/audio/make_event_sound.py review`. LUFS = integrated (EBU R128); peak = true peak dBFS; onset = first 10 ms window within 20 dB of the loudest one, s; loudest = time of the loudest 10 ms window, s; head / tail = level of the first and last 50 ms, dBFS; seam (loops) = sample jump across the wrap relative to the median sample step around it / RMS change across it, then the 95th percentile of the same at 300 interior points; silence = longest run of 100 ms windows under -60 dBFS, s; clip = samples at full scale.

| file | source | length s | ch | LUFS | peak | onset | loudest | head / tail | seam | silence s | clip |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ev_fire_loop.ogg | 40 s; crackling fire / brazier, steady (steadiest 44 s of the take); schulmancreative 414298 | 40.00 | 1 | -23.0 | -1.5 | 0.00 | 39.45 | -16 / -15 | 0.9x / -0.9 dB (interior p95 3.2x / 5.2 dB) | 0.0 | 0 |
| ev_stone_grind.ogg | 7.8 s; heavy stone slab dragged over stone, soft ends; PostProdDog 578490 + Rooms_Boxes 424169 | 7.80 | 1 | -19.0 | -3.1 | 0.36 | 3.73 | -74 / -87 | - | 0.1 | 0 |
| ev_stone_rise.ogg | 2.6 s; stone surging up out of water: splash, grind, thump; qubodup 442773 + PostProdDog 578491 + synth | 2.60 | 1 | -21.9 | -3.3 | 0.00 | 0.01 | -15 / -200 | - | 0.2 | 0 |
| ev_rumble.ogg | 6.0 s; deep earth rumble, swelling and fading; CHallSmith 870683 + Reitanna 217657 | 6.00 | 1 | -17.9 | -3.3 | 0.58 | 2.80 | -74 / -79 | - | 0.1 | 0 |
| ev_water_drain.ogg | 12.0 s; a pool draining: whirl, gurgles, last slurp; long fade; bOmbhead 20837 + BonnyOrbit 442475 | 12.00 | 1 | -21.9 | -2.9 | 0.06 | 3.19 | -45 / -200 | - | 0.6 | 0 |
| ev_fire_ignite.ogg | 3.2 s; fire catching: whump into crackle; hnhnh 244926 + schulmancreative 414298 | 3.20 | 1 | -20.3 | -3.5 | 0.00 | 0.34 | -23 / -76 | - | 0.0 | 0 |
| ev_bell_strike.ogg | 11.0 s; large church bell struck close (hum ~124 Hz), long decay; Kalomina 611469 | 11.00 | 1 | -22.4 | -3.0 | 0.05 | 0.13 | -36 / -200 | - | 0.8 | 0 |
| ev_bell_mid.ogg | 8.0 s; a different, deeper bell at ~1 km: soft, low-passed, outdoor tail; daytripper 73678 | 8.00 | 1 | -16.4 | -3.2 | 0.03 | 0.44 | -22 / -200 | - | 1.0 | 0 |
| ev_wings.ogg | 4.0 s; pigeon flock taking off together, no calls; TRP 616623 | 4.00 | 1 | -26.6 | -3.5 | 0.22 | 0.84 | -46 / -107 | - | 0.3 | 0 |
| ev_lantern.ogg | 0.9 s; small flame catching, a soft fwump; kyles 637533 | 0.85 | 1 | -20.5 | -2.9 | 0.01 | 0.14 | -22 / -81 | - | 0.0 | 0 |
| ev_splash.ogg | 1.5 s; heavy body breaking the surface, slowed a little; qubodup 442773 | 1.52 | 1 | -19.9 | -3.2 | 0.00 | 0.12 | -20 / -60 | - | 0.0 | 0 |
| ev_chime.ogg | 5.0 s; soft-mallet singing bowl, pitched down to ~210 Hz; steffcaffrey 449951 | 5.00 | 1 | -31.7 | -3.2 | 0.02 | 0.02 | -20 / -99 | - | 0.2 | 0 |

Total: 0.82 MB
