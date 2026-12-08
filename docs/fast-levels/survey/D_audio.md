# D. Free, safely licensed audio for Wander places (survey, 2026-12-07)

Scope: room tones and ambience loops per environment, footsteps by surface, doors, UI and interaction sounds, and calm music, all for a **public git repo**. So the test is not only "may I use it in a game" but also "may I commit the raw file where anyone can download it".

Method:
- I read the licence on each source's own page (curl'd HTML or the fetch tool). "Unverified" marks anything I could not load.
- Two subagents read the Freesound and OpenGameArt/itch.io pages, roughly 90 pages between them.
- I downloaded all 7 Kenney audio zips (about 11 MB together) and three OpenGameArt items. These are in `sample-audio/` next to this file, where I checked counts, formats and loop seams.
- Nothing was auditioned by ear. Seam checks are numeric: the level at head vs tail, and the sample jump at the wrap compared with the median step.

## 0. What Wander already has

- `core/audio/footsteps/` has 12 kinds:
  - `carpet`, `concrete`, `grass`, `snow` and `wood`: Kenney Impact Sounds, 5 each.
  - `metal`: Freesound 398937 (SoftDistortionFX, CC0).
  - `ice`: Anthousai and Nox_Sound 613849 (CC0).
  - `linoleum`: Freesound 170503.
  - `glass`: synthesised.
  - `tile` and `default` are copies of `concrete`, and `gravel` is a copy of the old snow.
- `assets/shared/audio/ambience/` holds synthesised room tone, fluoro hum, PC fan and clock, plus the arctic set (Freesound CC0: kyles, TRP, felix.blume, enricoviets, fonografico and others).
- `assets/LICENSES.csv` already logs Freesound CC0 sources, and `make_arctic_sound.py` shows the crossfade-and-loop pipeline with a cache in `~/.cache/wander-audio-src/`.

So most of the pipeline exists. What's missing is content for outdoor and natural environments, and real gravel, stone, sand, water and metal-grate steps.

## 1. Licence verdicts (read these first)

| Source | Licence (quoted from source) | Public repo with raw files? | Verdict |
|---|---|---|---|
| **Kenney** audio packs | From `License.txt` inside each zip: "License (Creative Commons Zero, CC0) http://creativecommons.org/publicdomain/zero/1.0/ … You may use these assets in personal and commercial projects. Credit (Kenney or www.kenney.nl) would be nice but is not mandatory." | Yes | **Use** |
| **Freesound** (CC0 items only) | Per sound: "Creative Commons 0". The API terms only forbid use "in breach of the Content Licenses". | Yes for CC0. CC-BY needs credit. **Avoid BY-NC** | **Use CC0** (filter below) |
| **OpenGameArt** (CC0 items only) | Per item: "License(s): CC0" (checked in the page HTML). | Yes | **Use**, but OGA's CC0 search filter leaks CC-BY, CC-BY-SA and GPL items, so check every page's own licence field |
| **itch.io** CC0 packs | "Asset license: Creative Commons Zero v1.0 Universal" field (per pack) | Yes | Use selectively; some new packs are synthetic or AI-generated (see §4) |
| **Sonniss GDC bundles** | License v2.0, "effective 27 August 2026": "Licensee may not distribute, publish, sub-license or otherwise supply the sound effects as sound effects" / "to any other person, without the Licensor's prior written permission." / "This applies whether the sound effects are unmodified, modified or re-designed, and whether they are supplied on their own or as part of a sound effects library, sample pack, asset pack," / "project template, software development kit or anything similar." Against that: "This does not restrict the Licensee's finished projects, which may be shared, published and sold in the normal way." It also prohibits AI/ML training. Others "are welcome to download the bundle from Sonniss for themselves". | **No.** Raw or edited `.wav`/`.ogg` files in a public source repo amount to supplying the sounds as sound effects to anyone who clones it. A source repo is not a "finished project", and the licence names an "asset pack, project template". Only an exported, packed game build is clearly OK. | **Local only.** Keep in a gitignored cache (e.g. `~/.cache/wander-audio-src/sonniss/`) and never commit derived files. Since Wander's places live as source in the repo, Sonniss is effectively unusable for committed places. |
| **Pixabay** sound effects and music | Terms (updated 20 Oct 2026): "You cannot sell or distribute the Content (either in digital or physical form) on a Standalone basis", where Standalone is "where no creative effort has been applied to the Content and it remains in substantially the same form." "Bulk, large-scale or systematic copying of Content is strictly prohibited." Not CC0: "CC0 Content on the Service is any content which lists a 'Published date' prior to January 9, 2019." | **Risky.** A loop committed as-is in a public repo is plausibly "Standalone" redistribution, and bulk fetching is banned. (Pixabay music is also commonly reported to trigger YouTube Content ID claims; unverified.) | **Exclude** |
| **BBC Sound Effects** (RemArc) | RemArc Content Licence (BBC PDF, 2016-09-27, in github.com/bbcarchdev/Remarc/doc): permission "only… For non-commercial, personal or research purposes" or formal education; "for commercial purposes – to make a profit … for non-profit and government organisations … you'll need to get our permission first". Attribution and copyright notices must be kept. (The live site sound-effects.bbcrewind.co.uk is behind JavaScript and Cloudflare; its front page says "use them in your own personal/educational projects, or licence them for use".) | No (NC, attribution, takedown on request: "Not removing content from your device… when we ask you to") | **Exclude** |
| **Sound-Ideas** | Commercial paid libraries (Series 6000 etc.). I did not read the EULA (unverified), but paid SFX EULAs forbid redistributing the raw files. | No | **Exclude** |
| **Quaternius** | Quaternius.com lists only 3D packs. **No audio found.** | n/a | n/a |
| **Kevin MacLeod / incompetech** | "Creative Commons — Free No charge. Requires that you credit the music." (CC BY 4.0) | Yes with credit | Allowed, but keep it out of the CC0 core; log it in LICENSES.csv |
| **Little Robot Sound Factory** (OGA and Freesound) | "CC-BY 3.0" / Attribution 4.0 | Yes with credit | Optional |

Freesound licence filter:
- Web: `https://freesound.org/search/?q=<words>&f=license%3A%22Creative+Commons+0%22&s=Num+downloads+desc`
- API v2: `filter=license:"Creative Commons 0"`, optionally with `duration:[30 TO 600]` and `tag:loop`.
- Originals need a web login, or OAuth2 through the API (`/apiv2/sounds/<id>/download/`, "OAuth2 required").
- With the existing token, the `previews` field gives `preview-hq-ogg` at about 192 kbps, which is enough for game ambience. That route is what the project has used so far.

Mostly-CC0 uploaders, from the licence-facet counts on each Freesound user page:

| Uploader | Licences | Notes |
|---|---|---|
| **Nox_Sound** | all CC0, ~324 sounds | Made for games, many "…_Loop" titles, 48/96 kHz wav. Best single source |
| **kyles** | CC0 5,632 / BY-NC 2 | Room tones, doors, footsteps, nature |
| **felix.blume** | CC0 2,424 / BY 14 / BY-NC 22 | World and nature ambiences, 96 kHz |
| **TRP** | CC0 1,247 / BY 5 | |
| **craigsmith** | all CC0, ~3,300 | Includes the vintage "SSE" library |
| Others, all CC0 | | Anthousai (foley, ~600), Fission9, OwlStorm, Yoyodaman234 (CC0 195 / BY 3), florianreichelt (CC0 213 / BY 3) |

Not CC0, so credit them or avoid them:
- klankbeeld, InspectorJ, dobroide and Benboncan are mostly CC-BY.
- inchadney and Jagadamba are mixed, so check each sound.
- **Robinhood76 is BY-NC (avoid).**

## 2. Source inventory

### 2a. Kenney (kenney.nl), all CC0, all OGG, 44.1 kHz, verified from the downloaded zips

| Pack | Files | Zip | Contents relevant to Wander |
|---|---|---|---|
| Impact Sounds | 130 | 0.8 MB | footstep_{carpet, concrete, grass, snow, wood} ×5 each (stereo, ~0.25 s); impacts: wood, plank, metal, plate, tin, glass, soft, bell, mining (×5 each) |
| RPG Audio | 52 | 0.96 MB | doorOpen ×2, doorClose ×4, creak ×3, metalLatch, metalClick, book open/close/flip/place, cloth, metalPot, coins, footstep ×10 (surface unspecified) |
| Interface Sounds | 100 | 0.83 MB | click, select, toggle, switch, open/close, scroll, tick, confirmation, error, glass, drop, bong |
| UI Audio | 52 | 0.41 MB | switch ×38, click, rollover, mouseclick/release |
| Sci-fi Sounds | 73 | 5.9 MB | doorOpen/Close ×3, computerNoise ×4, forceField, spaceEngine{Low, Small, Large, …}, engineCircular, thrusterFire, lasers, explosions |
| Music Jingles | 86 | 1.2 MB | 5 sets (8-Bit, Hit, Pizzicato, Sax, Steel) ×18 short stingers. Not background music |
| Digital Audio | 63 | 1.0 MB | arcade zaps and power-ups. Not on-style |

There is no Kenney "Foley" pack; the audio category has exactly 10 packs. The other three are Casino, Voiceover and Voiceover Fighter.

Loops: the Kenney sci-fi "engine" and "computerNoise" files are 5.0 s clips, **not seamless**. My seam check found a wrap jump of 0.29–0.52 against a median step of 0.007–0.04, which is an audible click. Crossfade them before use.

### 2b. OpenGameArt CC0 (licence field checked per page)

**Footsteps:**

| Item | Contents | Format / size |
|---|---|---|
| Fantozzi's Footsteps (Grass/Sand & Stone) | 12 steps | FLAC+OGG .7z, 476 KB |
| TinyWorlds "Different steps on wood, stone, leaves, gravel and mud" | 8 steps | 78 KB |
| 42 Snow and Gravel Footsteps (Corsica_S/qubodup) | 42 steps | 4 MB |
| 41 snow shoe steps | 41 steps | |
| 9 wet snow steps | 96 kHz, quiet | |
| Thimras "Metal footsteps on concrete" | 25 steps | 48/24 |
| GboxMikeFozzy "Footsteps" | 6 steps, concrete | |
| Peludo "Water Splash and sand footsteps" | splashes and sand steps | |

**rubberduck packs.** I downloaded **100 CC0 SFX #2** (2.6 MB, 100 OGG files): door ×5, footstep ×2, footstep_wood ×4, footstep_wet ×3, stones ×3, wood ×4, metal ×6, glass ×6, switch ×2, lock_open, air ×3, thunder, and loops (ambient ×4, machine ×4, water ×3, highway, construction site; 2–17 s). My seam check found the ambient/highway/construction loops clean and machine_02 and _04 clicking. The other packs, not downloaded:
- **100 CC0 SFX**: doors, keys, switches, machine loops.
- **100 CC0 metal and wood SFX**: metal door, locks, squeaky wood.
- **30 CC0 SFX loops**: machine ×11, ambient, noise, rain, water.
- **40 CC0 water/splash SFX**: splashes and water/rain loops.

**Ambience:**

| Item | Contents | Loop |
|---|---|---|
| JaggedStone "Loopable Dungeon Ambience" (downloaded) | OGG 48 kHz stereo, 94 s | Seam is fine but head and tail differ by 4 dB, so crossfade it |
| Independent.nu "Dripping water loop" | FLAC 1.3 MB | |
| Ylmir "Rain (loopable)" | 4 loops of 25–45 s | |
| TinyWorlds "Forest Ambience" | MP3 | "It loops seamlessly" |
| "Crickets Ambient Noise – loopable" | 11 s | |
| Luke.RUSTLTD "wind1" | 5 synthetic winds of 1 min, WAV | |
| jasinski "Beach Ocean Waves" | 4 wave one-shots, FLAC | |
| Thimras "Park ambiences" | 3 long WAV field recordings of 74–99 MB: birds, river with frogs, windy field | |
| IgnasD "High traffic road sounds" | | |
| Ogrebane "Dark Ambiences" | | |
| aquinn "Space Winds" | | |

**Doors:** qubodup "Door Open, Door Close Set" (squeaky, heavy, metal and wood; 3.3 MB; credit requested but not required) and Iwan Gabovitch "Door open, door close" (9 files).

**Retro, CC0 but off-style for a Source look:** Juhani Junkala / SubspaceAudio "512 Sound Effects (8-bit)" (20.6 MB) and his "4/5 Chiptunes" (seamless loops). phoenix1291 "SFX: The Ultimate 2017 16 bit Mini pack" (210 SFX, 11.8 MB) is the closest thing to "Ultimate SFX".

**Avoid on OGA:**
- JC Sounds Nature Ambient Pack Vol 1 is the best nature pack on OGA (26 loops of 1 min or more), but it is **CC-BY 4.0**. Usable with credit.
- congusbongus "Footsteps on different surfaces" (concrete, grass, gravel, metal, polished floor, water, wood) is **CC-BY 3.0**, with credits inside the zip.
- Jute's packs are GPL.
- Gregor Quendel "Free General Ambience Sounds" is CC-BY-SA.
- The stone-stair steps are CC-BY-SA or GPL.

### 2c. Freesound CC0 picks (licence read on each sound page)

Pages are at `freesound.org/people/<user>/sounds/<id>/`.

**Ambience:**

| Environment | Picks |
|---|---|
| Beach / waves | straget/412308 (wav 4:58, 48k); felix.blume/328313 (3:00, 96k); pulswelle/339517 (26 min) |
| Forest / birds / wind | Nox_Sound/570492 Forest_Birds_Wind_Loop (0:30); Nox_Sound/546759 Wind_Trees_Leaves_Loop; hargissssound/345852 Spring Birds Loop (2:26); kyles/637559 forest constant breeze (1:58) |
| Cave / dungeon | Nox_Sound/553080 Atmosphere_Cave_Loop; Sclolex/177958 Water Dripping in Cave (1:30); Kinoton/516566 Dark Dungeon (3:00); fonografico/636106 (already in repo) |
| Town / street | Nox_Sound/537775 Traffic_Distance100M_Wet_Road_Loop; vonfleisch/270881 night streets (13:48); lazymonk/214319; TRP/568975 distant sirens, night |
| House interior / room tone | aleclubin/641306 House Room Tone; gchase pack 8880 "Room Ambiences" (all CC0); kyles/413852; artemditkovsky/860933 small apartment; TRP/715606 (already in repo) |
| Sci-fi base / HVAC | Nox_Sound/817225 SciFi_Bunker_Loop; thaighaudio/349689 server rack fans; pushkin/215293 low HVAC; richwise/474832 RoomTone07 (10 min); kyles/453542 (already in repo) |
| Rain outside | felix.blume/437133 thunder and rain (25 min, 96k); speakwithanimals/525046 "TREATED LOOP"; florianreichelt pack 23881 "Rainy Atmosphere" |
| Rain on roof / window | richwise/466241 soft rain on tile roof (8:46); kyles/450360 rain on terrace roof; florianreichelt/680152 aluminium roof; Nox_Sound/535868 Rain_Inside_Car_Window_Loop; Nox_Sound/553887 Interior_Wood_Rain_Thunders_Fire_Loop |
| Night insects | Nox_Sound/637083 Night_Cricket_Calm_Loop (1:00); hdfreema/333221 crickets back porch (3:40); felix.blume/328293 forest at night with cicadas (5:01); Defelozedd94 pack 29427 |

**Footsteps:**

| Surface | Picks |
|---|---|
| Grass | Nox_Sound/556042 Mountain_Boots_Grass (1:09); Fission9 pack 32625 |
| Gravel | Nox_Sound/530589; straget/411206; kyles/455773 |
| Wood | Nox_Sound/533044 Boots_Wood; kyles/451142 hollow wood platform; Nox_Sound/822745 floor creaks |
| Stone / tile | Fission9/521590 stone; Nox_Sound/558472 Rock_Walk; Nox_Sound/530588 Boots_Tile |
| Metal | Phil25/208101; RutgerMuller/50724; SoftDistortionFX/398937 (already in repo) |
| Sand | Nox_Sound/564893 Wet_Sand_Sequence; launemax/249933 |
| Snow | Nox_Sound/613849 (already in repo); mshahen/559459 |
| Water | Alex_hears_things/376809 muddy and wet; launemax/249929 puddle; ahill86/207139 |

Best footstep pack: **Nox_Sound "Pack – Footsteps" (pack 29889, 22 sounds)**. It covers grass, gravel, rock, tile, wood, mud, snow, wet sand, frozen grass and leaves.

**Doors:**
- craigsmith pack 37726 "SSE Vintage Doors" (~18: wood, extreme creak, screen, jail, latches, sliding).
- kyles/51805 hinge squeaks (many takes) and kyles/51806 wood door with bolt.
- pagancow pack 829 "Heavy door".
- Yoyodaman234 pack 15836 elevators and doors (some already in repo).

**Whole packs worth taking:**
- Nox_Sound "Pack – Ambiances" (26791, 42 loops: cave, crickets, cicadas, frogs, forest wind, streams, waterfalls, rain, traffic, campfire).
- Nox_Sound "Pack – Atmosphere" (37670).
- Fission9 "Ambience and Background Sounds" (32626).
- felix.blume "Mexico Sian Ka'an" (18408).
- hdfreema "North Carolina Night" (18796).

### 2d. itch.io (licence field quoted)

| Pack | Licence | Contents | Notes |
|---|---|---|---|
| brooto "Sea Waves Ambience" | "Asset license: Creative Commons Zero v1.0 Universal" | Gentle beach (1:07) and rocky shore (2:31), WAV 48/16 | "Seamless Loop"; a real recording. **Best ready beach loop** |
| Nihilex "Free Audio Asset Collection" | "Asset license: Creative Commons Zero v1.0 Universal" | 30+ SFX and ambiences, a 7-track "Underground Facility" set | WAV 48/24 |
| Polar_34 "Ambient Sound Effects" | "Asset license: Creative Commons Zero v1.0 Universal" | Birds, wind | Small |
| kmontesdev "Fantasy Ambient Sound Effects Pack (CC0)" | Description: "Under a CC0 Public Domain license…" | "2 gigabytes": ambience, foley, hits… | Google Drive; "No generative AI was used". Unaudited |
| The2000demon "Lo-Fi Horror SFX" | Description only: "Free. CC0." | 70 synthesised sounds: footsteps on 5 surfaces, 8 seamless loops (fluorescent hum, crickets, wind) | Brand new. Listen first |
| Qvantor "Spaceship & UFO SFX" | Description: "CC0 : free for any use…" | 18 synthetic hum loops (server room, reactor) | Brand new. Listen first |

**Skip:**
- Cyrex Studios and Dryoma footsteps (CC-BY).
- xiixassets (paid).
- NextGenRunGames bundle (Suno AI output and re-encoded Freesound previews).
- Duckhive (AI-generated, licensing uncertain).

### 2e. Calm music

**CC0:**
- **cynicmusic** (OGA): "November Snow" and "Another August" (ambient), and "Crystal Cave (song18)", "Easy for perfect loop". "License(s): CC0" with credit requested. Note the stitched loop version on another page is CC-BY/GPL, so use the original.
- Kistol "Snowfall" (looped version).
- Écrivain "Meadow Thoughts" (solo harp).
- yd "Where was I?" (loopable).
- **Komiku** on Free Music Archive: "CC0 1.0 Universal" per track.
- **HoliznaCC0** on FMA: "completely Public Domain", 742 tracks including lo-fi and ambient. Check each track page.
- Juhani Junkala chiptunes (CC0, not calm).

**CC-BY, credit required:**
- Kevin MacLeod / incompetech (CC BY 4.0).
- Alexandr Zhelanov (CC-BY 3.0).
- Clement Panchout (CC-BY 4.0).
- Little Robot Sound Factory "Thoughtful Music Loops" (CC-BY 3.0).

## 3. Proposed "ready ambience library"

Layout: `assets/shared/audio/ambience/<env>_<name>.ogg`. Bake each loop with the existing `make_arctic_sound.py` approach (Freesound HQ preview or OGA original → trim → equal-power crossfade tail into head → loudness-normalise to the house level → OGG q4–5 mono or stereo). Log each one in `assets/LICENSES.csv`. Target 45–90 s per bed, so that a repeat is not noticed during a 2–10 min walk, plus sparse one-shot "sweeteners" played by an `AudioStreamPlayer3D` or a small random emitter (bird calls, drips, distant dog, creaks). CC0 only in the core. CC-BY would go in a separate `credits` section, if it is ever used.

| Environment | Bed (loop) | Sweeteners / point sources | Gap → synthesis |
|---|---|---|---|
| **Beach / island** | brooto Sea Waves (gentle + rocky; CC0, already seamless); straget/412308 for variety | jasinski / transitking wave one-shots; seagulls from felix.blume Sian Ka'an pack; Nox wind | Low wind bed: pink noise, LP 400 Hz, slow 0.05–0.2 Hz amplitude LFO |
| **Forest / birds / wind** | Nox_Sound/570492 + 546759 (loops); kyles/637559; TinyWorlds Forest (OGA) | pauliuw bird one-shots (OGA, MP3 quality); bird calls cut from felix.blume/hargissssound; branch creaks (vhio "WOODTonl" CC0) | Leaf-rustle gusts: band-passed noise with gust envelope, as Weather already does |
| **Cave / dungeon** | Nox_Sound/553080 Atmosphere_Cave_Loop; JaggedStone Loopable Dungeon (OGA); Kinoton/516566 | Independent.nu drips, Sclolex/177958 drips cut into one-shots; fonografico/636106 (in repo) | **Drips are easy to synthesise** (decaying sine chirp 1.5–3 kHz plus a short noise click, random interval) inside a reverb `Area3D`. Sub-bass room tone: brown noise LP 120 Hz |
| **Town** | Nox_Sound/537775 wet-road traffic loop; vonfleisch/270881 night streets; rubberduck highway loop; TRP/568975 distant sirens | Dog bark and church bell are not yet sourced (search Freesound CC0 "dog bark distant", "church bell") | Distant city rumble: brown noise LP 200 Hz |
| **House interior** | aleclubin/641306; gchase "Room Ambiences" pack; artemditkovsky/860933; existing synth `room_tone.ogg` | Existing `clock_tick`, fridge hum TRP/573932 (in repo), `fluoro_hum`; floor creaks Nox_Sound/822745; Kenney RPG door/creak | Already covered by synthesis (room tone, mains hum) |
| **Sci-fi base** | Nox_Sound/817225 SciFi_Bunker_Loop; thaighaudio/349689 server fans; pushkin/215293; kyles/453542 (in repo); rubberduck machine loops (01, 03 clean; 02/04 need crossfades) | Kenney sci-fi doorOpen/Close, computerNoise, forceField (crossfade any loop use); Yoyodaman234 elevator doors (in repo) | **Fully synthesisable:** 50/100/150 Hz hum stack with slow beating, fan = band-passed noise with blade-rate AM, plus relay ticks. Existing `arctic_plant_thrum` and `pc_fan` show the recipe |
| **Rain** | Exterior: speakwithanimals/525046 "TREATED LOOP", felix.blume/437133, Ylmir loops (OGA). Interior: richwise/466241 tile roof, kyles/450360, florianreichelt/680152 aluminium roof, Nox_Sound/535868 window loop | Thunder: rubberduck thunder_01, FlatHill/237729; gutter drips | Muffled indoor rain = exterior rain through LP 800 Hz (Weather's indoor ducking does this). Synthetic rain from filtered noise sounds fake, so use recordings |
| **Night insects** | Nox_Sound/637083 cricket loop; hdfreema/333221; felix.blume/328293 cicadas; OGA crickets loop | Single cricket as a point source (cut from Defelozedd94 pack) | **A single cricket is easy to synthesise** (4–5 kHz sine chirps in trains with jittered timing). Frog and owl one-shots not yet sourced |

**Footsteps.** Each kind needs 5–10 variations, each a single step trimmed and peak-normalised. Godot plays them with random pitch ±5%.

| Kind | Source | Action |
|---|---|---|
| grass | Kenney (have) + Nox_Sound/556042 + Fantozzi "sand" | Add takes |
| gravel | Corsica_S 42 snow+gravel (OGA) + Nox_Sound/530589 + straget/411206 | **Replace** the current copy of snow |
| wood | Kenney (have) + rubberduck footstep_wood ×4 + Nox_Sound/533044 | Add hollow-floor variants from kyles/451142 |
| stone | Fantozzi "stone" + Fission9/521590 + Nox_Sound/558472 | **New kind** (also gives `tile` a distinct set from Nox_Sound/530588) |
| metal | Have (SoftDistortionFX). Add Thimras metal-on-concrete for walkways, Phil25/208101 for grating | |
| sand | Nox_Sound/564893 + launemax/249933 + Peludo sand | **New kind** |
| snow | Have (Kenney, Nox_Sound) + Corsica_S / qubodup wet snow | Optional |
| water / puddle | Alex_hears_things/376809 + launemax/249929 + rubberduck footstep_wet ×3 + rubberduck splash pack | **New kind** (shallow water) |

**Doors, UI, interaction:**
- Doors: Kenney RPG (wood doors, creaks, latch), qubodup door set (OGA), craigsmith SSE Vintage Doors, kyles door takes, Kenney sci-fi doors.
- UI (note open, subtitles): Kenney Interface Sounds / UI Audio. Pick a soft click or a page sound (Kenney RPG bookFlip) to fit the diegetic Source tone.
- Light switches: ChrisTutorials/440498 (already in repo) and rubberduck switch_01/02.

**Music** (only when a brief asks): cynicmusic "November Snow" / "Crystal Cave" and Komiku or HoliznaCC0 tracks checked one by one, all CC0. Kevin MacLeod only with a credits line.

**Gaps nobody fills well as CC0:**
1. A long, clean **beach bed with distant gulls** (the brooto loop plus layered gull one-shots covers it).
2. **Interior reverb tails** for footsteps: use Godot `AudioEffectReverb` on a bus per Area3D, not baked files.
3. **Specific town details** (distant dog, bells, chatter) need targeted Freesound CC0 searches.
4. **Wind through specific geometry** (whistling gaps, flapping tarps): synthesise.
5. **Calm music that is not lo-fi or chiptune** is thin in CC0. cynicmusic and Komiku are the best bets, and curating them needs the user's ear.

## 4. Cautions

- OGA's CC0 search filter does not filter reliably: confirm "License(s): CC0" on each item page.
- Freesound licences are per sound and can differ inside one uploader's library: read each sound page at download time and log the ID.
- Brand-new itch.io "CC0" packs, some synthetic and some AI-made with re-encoded Freesound content, deserve suspicion: prefer real recordings with a provenance trail.
- Sonniss: fine for local experiments, never committed.
- Nothing here was auditioned by ear. Download counts and titles are proxies for quality.

## Sample files examined (untrusted, in `sample-audio/`)

- `kenney/*.zip`: all 7 Kenney audio packs; licence text quoted above.
- `oga/dungeon.ogg`: JaggedStone loop, 94.3 s, 48 kHz stereo Vorbis.
- `oga/sfx100v2.zip`: rubberduck 100 CC0 SFX #2.
- Samples and the seam-check script stayed in the surveying agent's scratch folder (not kept).
