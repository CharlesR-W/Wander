# Outdoor sound set: measurements

Made by `assets/shared/audio/make_outdoor_sound.py review`. LUFS = integrated (EBU R128); S max = loudest 3 s short-term loudness (loops); peak = true peak dBFS; seam = sample jump across the wrap relative to the median sample step around it (1x is an ordinary step) / RMS change from the last 50 ms to the first 50 ms, followed by the 95th percentile of the same two numbers at 300 random interior points of the file (a seam inside that range is indistinguishable from any other moment); S/M = side-to-mid power, dB; silence = longest run of 100 ms windows under -60 dBFS, s; clip = samples at full scale; size MB.

| file | source | length s | ch | LUFS | S max | peak | seam | S/M | silence s | clip | MB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| out_wind_soft.ogg | 97 s; light breeze in dunes, steady; Kinoton 393567 | 97.0 | 2 | -23.0 | -21.6 | -11.1 | 2.5x / +0.5 dB (interior p95 3.2x / 1.5 dB) | -5.9 | 0.0 | 0 | 1.21 |
| out_wind_moor.ogg | 113 s; steady wind over open grassland; bruno.auzet 785224 | 113.0 | 2 | -22.9 | -20.3 | -6.0 | 0.4x / -2.0 dB (interior p95 3.1x / 2.6 dB) | -8.1 | 0.0 | 0 | 1.33 |
| out_wind_strong.ogg | 89 s; heavy gusting wind, exposed; Kinoton 656680 | 89.0 | 2 | -23.0 | -17.9 | -7.0 | 0.3x / -1.1 dB (interior p95 2.8x / 2.7 dB) | -6.1 | 0.0 | 0 | 1.16 |
| out_wind_pines.ogg | 107 s; wind in high pines; bruno.auzet 670307 | 107.0 | 2 | -23.0 | -20.4 | -9.9 | 3.3x / +0.4 dB (interior p95 3.1x / 1.7 dB) | -7.9 | 0.0 | 0 | 1.25 |
| out_wind_leaves.ogg | 83 s; wind in cottonwood leaves; Danjocross 579250 | 83.0 | 2 | -23.0 | -20.7 | -10.7 | 1.1x / -0.5 dB (interior p95 2.5x / 1.4 dB) | -8.4 | 0.0 | 0 | 1.04 |
| out_grass_rustle.ogg | 101 s; wind in dry grass, mic near the ground; felix.blume 666177 | 101.0 | 2 | -23.0 | -18.8 | -4.5 | 1.3x / -1.1 dB (interior p95 3.2x / 2.9 dB) | -6.1 | 0.0 | 0 | 1.33 |
| out_sea_far.ogg | 94 s; distant surf: crashes over a steady wash; TRP 577324 + TRP 717853 | 94.0 | 2 | -23.0 | -19.4 | -4.9 | 2.4x / -0.9 dB (interior p95 2.7x / 2.8 dB) | -9.3 | 0.0 | 0 | 1.15 |
| out_sea_shore.ogg | 91 s; waves lapping on a sand-and-pebble beach; acollier123 401160 | 91.0 | 2 | -23.0 | -19.2 | -6.3 | 1.9x / -0.1 dB (interior p95 3.3x / 2.3 dB) | -7.5 | 0.0 | 0 | 1.18 |
| out_lake_lap.ogg | 86 s; small waves lapping at a lake edge; TRP 573191 | 86.0 | 2 | -23.0 | -17.4 | -2.1 | 1.3x / +0.2 dB (interior p95 3.2x / 3.4 dB) | -5.8 | 0.0 | 0 | 1.15 |
| out_stream.ogg | 109 s; MONO small brook, close; TRP 567730 | 109.0 | 1 | -23.0 | -22.4 | -2.7 | 0.1x / +3.4 dB (interior p95 3.0x / 3.9 dB) | mono | 0.0 | 0 | 0.90 |
| out_waterfall_near.ogg | 103 s; MONO big waterfall in a forest; BonnyOrbit 442475 | 103.0 | 1 | -23.0 | -22.6 | -6.4 | 1.6x / +0.5 dB (interior p95 3.0x / 2.4 dB) | mono | 0.0 | 0 | 0.84 |
| out_waterfall_far.ogg | 117 s; MONO small waterfall heard from a distance; pippone59 788715 | 117.0 | 1 | -23.0 | -22.6 | -8.9 | 1.3x / -1.0 dB (interior p95 2.9x / 1.8 dB) | mono | 0.0 | 0 | 0.93 |
| out_rain_grass.ogg | 79 s; rain on grass and leaves; SamsterBirdies 584268 | 79.0 | 2 | -23.0 | -22.6 | -1.3 | 0.5x / +0.5 dB (interior p95 3.0x / 2.7 dB) | -8.5 | 0.0 | 0 | 1.11 |
| out_insects_night.ogg | 73 s; night crickets; Nox_Sound 637083 + timothyd4y 587907 | 73.0 | 2 | -23.0 | -22.5 | -11.9 | 2.1x / -1.6 dB (interior p95 2.9x / 3.4 dB) | -6.7 | 0.0 | 0 | 0.97 |
| out_birds_dawn.ogg | 119 s; dawn chorus by a lake, even, no lead bird; Garuda1982 852696 | 119.0 | 2 | -23.0 | -19.1 | -8.4 | 0.9x / +3.8 dB (interior p95 3.3x / 5.5 dB) | -5.7 | 0.0 | 0 | 1.55 |
| out_birds_moor.ogg | 111 s; larks, lapwing: 5 sparse appearances (gated); Elanor1995 688868 | 111.0 | 2 | -23.0 | -17.1 | -7.2 | 0.7x / -0.4 dB (interior p95 3.1x / 10.5 dB) | -5.9 | 0.7 | 0 | 1.43 |
| out_gulls_far.ogg | 71 s; cliff gulls, distant waves: 3 sparse (gated); nikitralala 317676 | 71.0 | 2 | -23.1 | -18.8 | -6.3 | 0.0x / +1.1 dB (interior p95 3.3x / 8.8 dB) | -5.8 | 0.0 | 0 | 0.85 |
| out_thunder_far.ogg | 99 s; sparse distant thunder rolls (event loop); fran_marenco 796529 + Yuval 196125 | 99.0 | 2 | -23.1 | -15.7 | -1.6 | 4.3x / -4.9 dB (interior p95 2.8x / 4.9 dB) | -19.1 | 0.0 | 0 | 0.87 |
| out_air_high.ogg | 61 s; quiet high open-air floor; synth | 61.0 | 2 | -23.0 | -21.4 | -11.2 | 0.6x / +0.9 dB (interior p95 3.0x / 1.7 dB) | -5.0 | 0.0 | 0 | 0.75 |
| out_creak_mast.ogg | 67 s; MONO sparse wooden and metal creaks (events); Sacha.Julien 726217 + LiftPizzas 611149 | 67.0 | 1 | -23.0 | -18.9 | -1.5 | 1.6x / +0.4 dB (interior p95 3.2x / 6.6 dB) | mono | 0.0 | 0 | 0.50 |
| out_bird_a.ogg | raven calls; SoundsLikeYukon 723570 | 2.6 | 1 | -19.2 | - | -3.1 | - | mono | 0.0 | 0 | 0.02 |
| out_bird_b.ogg | raptor calls (buzzard?); Jaturo 194678 | 3.5 | 1 | -20.0 | - | -3.9 | - | mono | 0.0 | 0 | 0.03 |
| out_bird_c.ogg | blackbird phrase; tinga 189526 | 3.3 | 1 | -17.9 | - | -2.9 | - | mono | 0.0 | 0 | 0.02 |
| out_bird_d.ogg | songbird phrase (wren?); Joker313 683402 | 6.2 | 1 | -15.4 | - | -2.9 | - | mono | 0.1 | 0 | 0.04 |
| out_bird_e.ogg | skylark snippet; Kinoton 387426 | 5.6 | 1 | -16.6 | - | -2.7 | - | mono | 0.9 | 0 | 0.04 |
| out_owl.ogg | tawny owl hoot; Vrymaa 735744 | 3.2 | 1 | -20.1 | - | -3.4 | - | mono | 0.4 | 0 | 0.03 |
| out_gust_a.ogg | single gust; ZIP.Creates 726317 | 5.7 | 1 | -21.4 | - | -3.1 | - | mono | 0.2 | 0 | 0.04 |
| out_gust_b.ogg | single gust; ZIP.Creates 726316 | 6.3 | 1 | -19.8 | - | -2.9 | - | mono | 0.1 | 0 | 0.04 |
| out_bell_far.ogg | church bell at ~300 m, two strikes; TSP-Talk 846302 | 8.1 | 1 | -22.2 | - | -3.3 | - | mono | 0.1 | 0 | 0.06 |
| out_rock_clatter.ogg | small stones falling; Tim_Verberne 576103 + 576104 | 2.9 | 1 | -25.5 | - | -2.7 | - | mono | 0.5 | 0 | 0.03 |
| out_dog_far.ogg | dog barking in the distance; fleurescence 573146 | 2.6 | 1 | -18.3 | - | -3.0 | - | mono | 0.1 | 0 | 0.02 |
| out_sheep_far.ogg | sheep bleat, softened for distance; zachrau 383144 | 2.6 | 1 | -19.3 | - | -2.7 | - | mono | 0.0 | 0 | 0.02 |
| out_creak_a.ogg | wooden tree creak; Sacha.Julien 726217 | 1.8 | 1 | -29.6 | - | -3.2 | - | mono | 0.3 | 0 | 0.02 |
| out_creak_b.ogg | metal windmill squeak; LiftPizzas 611149 | 1.6 | 1 | -19.6 | - | -3.0 | - | mono | 0.0 | 0 | 0.02 |

Total: 22.0 MB
