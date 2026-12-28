# Wing: observatory (tunnel, lobby + helix, dome lower deck, mezzanine, porch)

v6 (accepted 12-06). Warmer lights; coffee and a sink; one chair per spot; more small stories.
Dome geometry is hero kit: reuse the observatory generator's dome shell, deck, glass panes and
shelf maze (`gen/`), with all its furniture stripped; re-furnish with set pieces below.

## Rooms
- **Tunnel**: Room 2.4×71×2.8 at −6 (x −1.2..1.2, z −7.7..−78.7); concrete, galvanised cable tray
  (CSG). Alcove at z −43 on the E side: 1.5 deep × 2.4, CSG, ice window card (backlit, cool).
- **Lobby**: Room 6×6×3 at z −85..−79; helix drum r 1.5 at (0, −82), 4 kit `curved_stairs`,
  49 risers −6 → +2.65 (bore cuts 1.5 / ring 1.44 to avoid the old z-fight).
- **Dome**: geodesic glass dome R 14, centre (8.6, −2.1, −77.8), crown ≈ +11.9, footprint
  x −5.15..22.35, z −91.55..−64.05; cream steel struts. Lower deck +0.88, white steel on a 3 m grid
  with glass panes over a snow bowl; low shelf maze (1.05–1.6 m, 27 runs, `shelf_run`).
- **Mezzanine** +2.65 against the W glass (≈ 9×9); oak stair 10 risers, 1.4 wide, to the deck.
- **Porch / landing A**: CSG glazed porch at bearing 132°, hinged door from the dome; `airlock_door`
  to the car; `rail_call_box` (CallBoxA). Car only seen as an outline through glass.

## Set pieces (by relation)
- Tunnel: `timber_viewing_bench` in the alcove facing the ice window; `fire_hose_cabinet` and
  `electrical_panel_conduit` at z −20 and −60 (a); `station_label` distance cards every 12 m.
- Mezzanine: kitchenette against the W glass: `kitchen_base_one`, `kitchen_base_sink`,
  `kitchen_upper_narrow`, `kitchen_fridge` (catalogue) + `coffee_station_counter`; CSG rug with
  `coffee_table_books_mug`; `reading_armchair_walnut` at the N rail facing the car's outline;
  `plant_stand_cluster` at the helix head.
- Lower deck: reading room 6×6 (maze-enclosed): `reading_table_open_books` ×1 + whiteboard card;
  E glass: `armchair_lamp_greygreen` facing out; N glass desk bay: `writing_desk_lamp_chair` facing
  the glass; catalogue nook: `card_catalogue_cabinet` + `armchair_footstool_ochre`; lounge bay
  under the mezzanine: `sofa_home`; S glass: `lab_table_ice_cores`.
- `quote_card`s on 4 maze ends; one `hand_note` on the lab table.

## Fixtures (≤ 14, 2 shadowed)
- Tunnel: `panel` every 6 m (cool 4000 K, unshadowed), alcove lit by the ice card only.
- Dome: warm (2700 K) lamps at each seat, two pendants over the mezzanine (one shadowed), small
  maze uplights; storm daylight through the dome (directional, weak grey). Porch: one cool sconce.

## Shots
1. `ObTunnel` at z −15 looking N down the tunnel.
2. `ObHelixTop` arriving on the mezzanine, looking E over the maze to the glass.
3. `ObMaze` in the maze at the reading room, looking up at the dome.
4. `ObKitchen` on the mezzanine looking W at the kitchenette against the glass.
5. `ObPorch` near the E glass looking at the porch door and the car outline beyond.

## Waypoints
T7 → tunnel z −20, −43 (alcove), −65 → lobby → helix mid → mezzanine → oak stair foot →
reading room → E glass → porch door → landing A.

## Joins
- T7 at the spine (−6, x 0). Helix → mezzanine floor +2.65.
- Landing A at z −90, floor +0.88 → rail car (crossing wing, dock at its S end).

## Assumed
- Porch size, tunnel detail spacing, reuse of the generated dome shell as kit.
