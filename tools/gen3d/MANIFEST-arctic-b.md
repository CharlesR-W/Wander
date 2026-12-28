# out-b manifest
Sizes are [w(x), d(z), h(y)] metres; scale is uniform so the largest dimension matches the target's largest. Quick CPU look: check0-2.png, check_retry.png. Previews were point-splat checks only, so doubts are from those.

- boot_bench_one_parka: target [1.6, 0.5, 1.9] -> result [1.323, 0.429, 1.9] (ratio [0.83, 0.86, 1.0]); 28296 tris; 2.3 MB; 82.4 GPU s; FLAG: BROKEN (retry also): wall panel and bench missing, parka/rope reel/boots float apart; keep only as loose props
- dining_table_one_chair: target [1.6, 0.9, 0.95] -> result [0.763, 1.6, 0.765] (ratio [0.48, 1.78, 0.81]); 26649 tris; 1.5 MB; 91.1 GPU s; FLAG: axes off >30%: w,h | table long axis runs along Z (rotated 90 deg vs target; front unknown); chair beside table
- coffee_station_counter: target [1.2, 0.65, 1.35] -> result [1.232, 0.688, 1.35] (ratio [1.03, 1.06, 1.0]); 26904 tris; 1.9 MB; 120.8 GPU s
- armchair_lamp_greygreen: target [1.5, 1.0, 1.6] -> result [1.6, 1.297, 1.57] (ratio [1.07, 1.3, 0.98]); 28351 tris; 2.2 MB; 31.4 GPU s
- armchair_footstool_ochre: target [1.0, 1.5, 1.0] -> result [1.215, 1.5, 0.991] (ratio [1.22, 1.0, 0.99]); 26839 tris; 2.3 MB; 37.5 GPU s
- coffee_table_books_mug: target [1.2, 0.6, 0.55] -> result [1.2, 0.946, 0.608] (ratio [1.0, 1.58, 1.1]); 27567 tris; 2.1 MB; 30.4 GPU s; FLAG: axes off >30%: h | long axis along Z (rotated 90 deg?)
- reading_table_open_books: target [1.9, 1.2, 1.3] -> result [1.641, 1.9, 1.344] (ratio [0.86, 1.58, 1.03]); 26612 tris; 2.1 MB; 22.8 GPU s; FLAG: axes off >30%: h | long axis along Z (rotated 90 deg?); chair tucked in
- living_pit_sofa_set: target [3.0, 2.6, 1.6] -> result [3.0, 2.57, 1.514] (ratio [1.0, 0.99, 0.95]); 27160 tris; 1.5 MB; 16.3 GPU s; FLAG: includes lamp, rug-less coffee table; ok
- writing_desk_lamp_chair: target [1.4, 1.2, 1.3] -> result [1.281, 1.254, 1.4] (ratio [0.91, 1.05, 1.08]); 28198 tris; 2.1 MB; 32.4 GPU s
- makeshift_bed_pillows: target [1.3, 2.2, 0.6] -> result [1.428, 2.2, 0.739] (ratio [1.1, 1.0, 1.23]); 27947 tris; 2.0 MB; 21.3 GPU s
- wood_stove_logs: target [1.1, 1.0, 1.6] -> result [1.315, 0.727, 1.6] (ratio [1.2, 0.73, 1.0]); 28239 tris; 2.6 MB; 31.6 GPU s; FLAG: includes log basket; slate floor pad lost (good)
- kitchen_island_block: target [1.6, 0.8, 1.0] -> result [1.494, 1.007, 1.6] (ratio [0.93, 1.26, 1.6]); 26808 tris; 2.2 MB; 44.6 GPU s; FLAG: axes off >30%: d | 1.6x taller than target (kettle/bowl on top)
- gear_shelf_gloves_goggles: target [1.0, 0.4, 1.6] -> result [1.096, 0.634, 1.6] (ratio [1.1, 1.58, 1.0]); 27795 tris; 2.1 MB; 24.6 GPU s; FLAG: axes off >30%: h
- kitchen_dresser_plates: target [1.4, 0.45, 2.0] -> result [1.254, 0.507, 2.0] (ratio [0.9, 1.13, 1.0]); 26372 tris; 1.8 MB; 24.4 GPU s
- bookcase_low_birch: target [1.8, 0.35, 0.9] -> result [1.8, 0.446, 1.062] (ratio [1.0, 1.27, 1.18]); 28094 tris; 2.4 MB; 30.1 GPU s
- plant_stand_cluster: target [1.0, 0.4, 1.1] -> result [1.1, 0.541, 0.68] (ratio [1.1, 1.35, 0.62]); 27708 tris; 2.1 MB; 85.7 GPU s; FLAG: axes off >30%: h,d | BROKEN (retry also): wooden plank missing, three pots separate; height 0.62x of target (scale set by widest axis)
- fire_hose_cabinet: target [0.9, 0.3, 1.0] -> result [1.0, 0.348, 0.846] (ratio [1.11, 1.16, 0.85]); 8690 tris; 1.4 MB; 51.9 GPU s
- electrical_panel_conduit: target [0.8, 0.25, 1.8] -> result [0.744, 0.347, 1.8] (ratio [0.93, 1.39, 1.0]); 9434 tris; 1.0 MB; 10.6 GPU s; FLAG: axes off >30%: h
- book_trolley_wood: target [1.0, 0.5, 1.1] -> result [0.848, 0.472, 1.1] (ratio [0.85, 0.94, 1.0]); 27919 tris; 2.4 MB; 69.6 GPU s
- card_catalogue_cabinet: target [1.0, 0.5, 1.3] -> result [1.275, 0.588, 1.3] (ratio [1.28, 1.18, 1.0]); 26639 tris; 2.0 MB; 87.5 GPU s
- record_cabinet_turntable: target [1.6, 0.45, 0.95] -> result [1.6, 0.736, 1.225] (ratio [1.0, 1.64, 1.29]); 26412 tris; 2.6 MB; 89.8 GPU s; FLAG: axes off >30%: h | depth 1.64x target (turntable lid open)
- timber_viewing_bench: target [1.6, 0.45, 0.5] -> result [1.6, 0.681, 0.671] (ratio [1.0, 1.51, 1.34]); 27796 tris; 2.0 MB; 15.4 GPU s; FLAG: axes off >30%: h,d | blanket on bench; depth 1.5x
- laundry_shelf_basket: target [1.2, 0.45, 1.8] -> result [1.8, 0.756, 1.667] (ratio [1.5, 1.68, 0.93]); 27420 tris; 2.1 MB; 36.7 GPU s; FLAG: axes off >30%: w,h | basket beside shelf widens footprint

Sum of est GPU cost: $1.03 (excludes container boot/idle)
