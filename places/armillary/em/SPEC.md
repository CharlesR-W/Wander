# Armillary loop system: build spec (working file for the agents building `em/`)

Design is by the design agent; this file is what the prototype and diagrams are built from.
Units: metres, seconds. World: x = direction of flight, y = up (as in `../form-v7.html`).

## 1. The system in brief

- **One invented thing: the ghost range.** A mountain range that is strongly magnetised and otherwise
  absent (no light, no rock). Shape: the visible range, doubled and displaced. Its field at the
  ship is about 50 mT (900 x Earth's), falling off upward over about 500 m.
- **Each loop** = black ferrite hoop + a superconducting **lift winding** running the long way round
  (about 10 million ampere-turns, slow) + a thin **skin** (a two-way delay line and a Hall film)
  in which slow charge waves run. The skin is what you see.
- **The three loops hold the field at the centre (the Sun) at zero.** A loop that cancels a field
  is pushed away from the field's source, which is below: that is the lift. The cancelling
  currents are the measurement.
- **Halo** (r 144, nearly level): lifts; its axis follows the ghost field line (it turns about the
  Helm axis n2, slowly, like a dip needle). **Middle loop** (r 115.4): reads the sideways error
  that steers the Halo. **Inner loop** (r 77.4, faces the wind): reads the field component along the track.
  (These are the ship's radii. `prototype.html` still draws the earlier 70 / 98 / 128.)
- **Colours:** red = negative surface charge (beaded, twinkling: negative corona), violet =
  positive surface charge (smooth glow: positive corona). Alternative mapping on key M: red =
  electric (|charge|), violet = magnetic (|current|).
- **Map:** field measured along flight lines -> gridded -> "focused" downward (inverse filter) ->
  ghost terrain. Shown beside the optical map of the visible range.

## 2. Surface simulation (per loop, a 2D sheet: along the loop x across the wide face)

Grid `Ns = 512` along (periodic), `Nw = 12` across. `ds = 2*pi*R/Ns`, `dw = W/Nw`.
Wide face: Inner (R 77.4) and Middle (R 115.4) loops are bands, W = 4.5 and 5.0 along the loop's axis,
face normal = radial. Halo (R 144) is a flat washer, W = 6 radial, face normal = its axis.

Fields (staggered C-grid): `q[i][j]` charge at cell centres; `u[i][j]` current along, on the face
between cells i and i+1; `v[i][j]`, j = 0..Nw, current across, on the face between j-1 and j;
`v = 0` at j = 0 and j = Nw (the two rims).

    dq/dt = -(u[i]-u[i-1])/ds - (v[j+1]-v[j])/dw - leak(q) + rain + lightning
    du/dt = -cs^2 (q[i+1]-q[i])/ds - gamma*u + f_i*(cs/cw)*vbar + E_i
    dv/dt = -cw^2 (q[j]-q[j-1])/dw - gamma*v - f_i*(cw/cs)*ubar

`vbar`, `ubar` = average of the four nearest values of the other component. The `cs/cw` factors
matter: without them the anisotropic system is unstable. Step order each substep: u (old q, old v),
then v (old q, NEW u), then q (new u, v). dt = 1/120 (two substeps per 60 Hz frame). Optional tiny
diffusion on q to kill grid noise.

These are the 2D magnetoplasma fluid equations (Fetter 1985), equally the shallow-water equations
on a rotating planet: q = water height, f = Coriolis. Expected behaviour: plain waves along at cs;
where f != 0, **rim (Kelvin / edge magnetoplasmon) waves** hugging one rim and running one way,
the other rim the other way; where f changes sign round the loop the rim wave **crosses to the
other rim** (the snake); a steady current along + f gives + on one rim and - on the other (Hall).

Defaults (URL-overridable): `cs = 30`, `cw = 6`, `gamma = 0.05`, `fmax = 3`.

**f_i** (Hall / gyration rate) `= fmax * (Bhat . nsurf_i)`, B = total field at the ship (section 4),
nsurf = outward radial unit vector at cell i for the two band loops, the loop axis for the Halo
(in its current turned position). So on the bands f goes as a cosine round the loop and changes
sign at two points; on the Halo it is constant round the loop.

**Drives on u:**
- Search-coil term: `E_i = -gE * that_i . dB/dt(at cell i's world position)`, where
  `dB/dt = v_true * dB/dx` with v_true = 80 m/s whatever the time-lapse, B sampled (bilinear) from
  the field grid at the cell's own horizontal position (so a gradient across the 256 m span adds
  four-lobed content to the basic two-lobed pattern). `that_i` = unit tangent.
- Load current: the skin carries a share of the loop's cancelling current. Relax the mean of u
  toward `ubar_target = kI * (B . n_loop)` with a 2 s time constant (add the same increment to every u).
  With f this gives the Halo a steady faint two-tone rim glow that breathes with field strength,
  and makes the band loops flare when the field swings off the Halo's axis.
- Mutual induction: for each ordered pair (a, b): `E_b,i += kM * (n_a . that_b,i) * d(mean u_a)/dt`.
  A surge in one loop prints a two-lobed echo on the others.

**Rain (precipitation static), windward:** Poisson events, position along chosen with probability
proportional to `0.05 + max(0, rhat_i . xhat)` (the half of each loop facing the wind, +x), random
across; each deposits a small NEGATIVE Gaussian blob. Rate breathes slowly (gusts).
**Leak (corona bleed):** weak linear leak plus a strong leak above the glow threshold, stronger
at the rims on the leeward half. Tune so that in calm fewer than about 10 % of cells glow.
**Pivots:** conduction between loops at the pivot cells, as in form-v7 (`links`): Inner-Middle at
+-n1, Middle-Halo at +-n2; Inner also drains weakly to the ship at +-n3.
**Lightning** (key X, and by itself every 40 to 70 s): attaches to a random point on the Halo
(biased upward and windward): deposit a large negative blob there (all the width); exit at the foot
of the Middle loop: large positive blob. Also kick the mean u of all three loops (Halo 1, Middle
-0.6, Inner 0.4, times a constant) so the rims flare. Bolt lines and flash as in form-v7. The flash
also reveals the ghost range (section 5).

**Glow (fragment shader, additive over the black ribbon):**
`g = 0.05*|q| + smoothstep(q_on, q_full, |q|)`, about q_on 0.25, q_full 2.5; calm |q| should sit
mostly below q_on, a surge at 5 to 12. q < 0: red (1, .16, .10) times a bead pattern (hash dots
about 0.3 m apart that twinkle at several Hz); q > 0: violet (.62, .45, 1) smooth. Add white where
|q| > 3. The narrow rim faces show the rim cell's value, 1.5 x brighter. Keep form-v7's larger faint
shell for bloom. Key M = alternative mapping (red = |q|, violet = sqrt(u^2/cs^2 + v^2/cw^2)).
Upload the sheet as a small texture per loop each frame (Uint8 RGBA with a soft encode is safest for
linear filtering under SwiftShader).

**The Halo turns** about n2 through the centre. Servo (key S toggles): target angle
`theta* = atan2(B . n3, B . n1)`, approached with a 6 s time constant, rate limit 1.5 deg/s, limit
+-25 deg. Keys `,` `.` turn it by hand when the servo is off. The Halo's sim cells, f and pivots
follow its turned frame.

## 3. Terrain, ghost range, field (one periodic tile)

- Grid N = 128, cell 100 m, tile 12.8 km, periodic. Visible terrain `H(x,z)`: ridged mountains,
  relief about 0 to 900 m, built from integer wavenumbers so it tiles; ridges striking about 60 deg
  to the flight direction.
- Ghost `G(x,z) = H(x-1100, z+700)` plus one extra peak where H has a valley.
  The Chart loft's maps are authoritative: there the shift grows eastward, from nothing in the west to
  1,900 m by easting 420. This single fixed shift is a simplification and will not match them.
- Field at flight level from G (2D FFT, write a small radix-2 FFT):
  `F[b_up] = M * |k| * exp(-|k| h0) * F[G]`, h0 = 1200 m; horizontal parts
  `F[b_x] = -i (kx/|k|) F[b_up]`, `F[b_z] = -i (kz/|k|) F[b_up]`. Scale so max |b| is about 0.35.
- Total field at the ship `B = 1.0 * n1 + (b_x, b_up, b_z)` (n1 = the Halo's rest axis).
- Track: the ship flies +x at 80 m/s x time-lapse, drifting in z by 800 m per tile length, so the
  periodic tile is covered by a seamless raster of 16 lines. Time-lapse default 4 (key T cycles
  1, 4, 16, 64). `?lines=6` pre-flies that many lines before the start (default 6).
- 3D view: the terrain mesh below is H sampled under the ship (scrolls as it flies), 720 m down.
  A second mesh of G (violet wireframe or points, additive) is shown at opacity = lightning flash;
  key G keeps it on.

## 4. The map panel (right side, about 420 px wide; 1950s scopes, not modern UI)

- **Measurement:** every frame take `b_up` at the ship (+ 2 % noise) and splat it into `num`, `den`
  grids with a Gaussian of sigma 3.6 cells.
- **Every 0.5 s resolve:** `D = num/den` where den is enough, else 0 -> FFT -> multiply by
  `Wf = T/(T^2 + lambda)`, `T = M*|k|*exp(-|k| zf)` -> inverse FFT = estimated ghost height.
  `zf` = FOCUS depth, default 1200, keys `[` `]` change it by 100 (range 400 to 2400). Too shallow
  blurs, too deep rings. lambda fixed, about (0.05 max T)^2.
- **Two round or rounded scopes side by side, same scale and north:** left "OPTICAL: the range
  below" = H as shaded relief, pale green phosphor; right "E.M.: the ghost range" = the resolved
  estimate, violet-white phosphor, dark where nothing has been flown. A crosshair on both at the
  ship. Key B = blink: the left scope alternates optical / E.M. at 2 Hz (a blink comparator).
- **Pen recorder** under them: scrolling paper-coloured strip, three ink traces = the three
  cancelling currents (`B . n` for Halo, Middle, Inner), and a fourth for the Halo's turn angle.
  Label them in words.
- **Three small loop scopes:** a circle per loop whose radius is pushed out or in by the mean
  charge across the width at each angle (red where negative, violet where positive). Two lobes =
  the field changing; four = its gradient.
- Small caption line with FOCUS depth, time-lapse, servo state, and the keys.

## 5. Page mechanics

- `prototype.html` in this folder; `import * as THREE from '../../../tools/design/vendor/three.module.min.js'`.
  Reuse form-v7's scene (Sun, Deck, ribbons, swells, terrain, fog, orbit camera). Do not edit form-v7.
- URL: `?w=&h=` fixed canvas; `view=1..4` (1 wide orbit; 2 from a Deck window looking out at the
  Inner and Middle loops, close enough that the across-width pattern reads; 3 alongside the Halo
  ribbon about 25 m off; 4 from below); `pre=` seconds simulated before the first frame;
  `after=` seconds since the last strike at that moment (absent = no strike yet); `panel=0` hides the
  panel; `lapse=`, `lines=`, `labels=0`.
- `window.__em.step(seconds)` advances everything without rendering (for headless checks).
- Never start a static server: the page is already served at
  `http://wander-9ee95b.localhost:8771/places/armillary/em/prototype.html`.
- Screenshots: `/usr/bin/chromium --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --hide-scrollbars --user-data-dir=<tmp dir> --window-size=1600,987 --virtual-time-budget=4000 --screenshot=out.png "<url>?w=1600&h=900&..."`.
  Look at what you render.
