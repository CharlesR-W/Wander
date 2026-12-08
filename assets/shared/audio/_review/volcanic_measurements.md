# Volcanic sound set: measurements

Made by `assets/shared/audio/make_volcanic_sound.py review`. All mono. LUFS = integrated (EBU R128); S max = loudest 3 s short-term loudness; peak = true peak dBFS; seam = sample jump across the wrap relative to the median sample step around it / RMS change from the last 50 ms to the first 50 ms, then the 95th percentile of the same at 300 random interior points; clip = samples at full scale; size MB.

| file | source | length s | LUFS | S max | peak | seam | clip | MB |
|---|---|---|---|---|---|---|---|---|
| volc_steam_hiss.ogg | 67 s; steam vent: broadband hiss, slow wavering, soft sputters, low rumble; synth | 67.0 | -23.0 | -20.8 | -7.1 | 0.9x / -0.1 dB (interior p95 2.7x / 1.5 dB) | 0 | 0.54 |
| volc_fumarole_roar.ogg | 77 s; big fumarole: jet-like roar with hiss on top; keng-wai-chane-chick-te 441152 + synth hiss | 77.0 | -23.1 | -21.9 | -1.5 | 2.3x / +0.2 dB (interior p95 2.9x / 5.9 dB) | 0 | 0.62 |
| volc_hot_spring.ogg | 71 s; hot spring pool gently bubbling, small bubbles; tammarpokk 414762 + synth small bubbles | 71.0 | -23.0 | -20.7 | -1.6 | 1.2x / -0.1 dB (interior p95 3.6x / 9.1 dB) | 0 | 0.59 |
| volc_mud_pot.ogg | 59 s; mud pot: slow low blubs ~1/s over a quiet simmer; Breviceps 456806 + qubodup 783118 + synth blubs; simmer tammarpokk 414762 | 59.0 | -23.0 | -20.0 | -1.5 | 4.3x / +1.2 dB (interior p95 3.8x / 14.7 dB) | 0 | 0.35 |
