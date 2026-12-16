# MakerWorld contest #176 (Jigs Design Challenge): entry draft

**Status:** draft only, not uploaded or submitted.
- **Deadline:** 11 Jan 2027, 23:59 UTC. Upload at least 24 h before.
- **Max entries:** 5 per person.
- **Remix / Share uploads:** can't win, so upload this as an original.

## Title
Cabinet Handle & Hinge Jig – sliding bushing carriers (64–224 mm) + 35 mm hinge-cup guide

## Short description
One jig for the two holes every cabinet job needs:
- Pull-handle holes at any standard centre-to-centre (32, 64, 96, 128, 160, 192, 224 mm), set from a door edge or a drawer centre.
- 35 mm Forstner hinge-cup bores at boring distance K3–K6, with marks for both common screw patterns.

Steel drill bushings keep every hole straight and on size, hole after hole.

## Why it's different
- **Sliding, indexed bushing carriers.** Two carriers ride in a keyed slot. Each one locks with an index pin into holes at 16 mm steps, so both stay symmetric about a centre arrow. There's no ruler and no maths: drop the pins at "128" and drill.
- **The bushing reaches the wood.** Each carrier's key runs down through the rail, so the bushing starts at the wood face, not 8 mm above it. That gives no bit wander, even with a hand drill.
- **Adjustable edge fences.** Two fence arms with engraved scales set the setback from 20 to 70 mm (edge to hole centre) and lock with M5 knobs. For drawer fronts, set both arms to half the drawer height.
- **Hinge-cup guide with clip-on K shims.** The base guide drills K = 3 mm (cup centre 20.5 mm from the edge). Peg-in shims give K4, K5 and K6. Marking holes cover the 45/9.5 and 48/6 screw patterns, and V-notches line up with a pencil line.
- **Printed press-fit check.** A small coupon tests 7.8–8.1 mm holes, so you can confirm the bushing fit on your printer before printing the carriers.
- **Two-colour labels with almost no waste.** The labels sit only on the first or last few layers, so the whole kit uses about 2.5 g of purge and prime tower on an AMS lite.

## Print settings (A2L, 0.4 nozzle, PLA)
- **Profile:** 0.20 mm Standard. 4 walls, 5 top / 4 bottom layers, 20 % gyroid, no supports.
- **Plate 1:** rail and two fence arms (grey, with white labels on top). 2 h 39 min.
- **Plate 2:** hinge-cup guide (face-down; white labels on the first layers), K4/K5/K6 shims and the fit coupon. 1 h 35 min.
- **Plate 3:** two bushing carriers (orange, face-down; white pointers), three index pins and two M5 knobs. 59 min.
- **Total:** about 5 h 14 min and 133 g (1.1 g purge, 1.4 g prime tower).
- PETG also works. PLA is stiffer, which helps accuracy.

## Bill of materials (hardware)
| Qty | Part | Note |
|---|---|---|
| 2 | Drill bushing DIN 179 A, 5 × 8 × 12 mm (ID × OD × length) | Press into the carriers, flush with the bottom. Use 4 × 7 bushings for 4 mm handle bolts; change `BUSH_OD` in `jig.py`. |
| 2 | M5 × 20 hex-head bolt | Head goes into the hex pocket under each rail end |
| 2 | M5 hex nut | Press into the printed knobs |
| 2–3 | 4 mm steel dowel pin × 16 mm (optional) | Stronger than the printed index pins |
| 1 | 35 mm Forstner bit | For hinge cups |

## Assembly
1. Print the fit coupon first. Press a bushing into each hole and note which size grips firmly without cracking (normally 8.0). If it isn't 8.0, change `BUSH_OD` and re-export the carrier.
2. Press a bushing into each carrier from the top, using a vise or a clamp with a flat block. Make it flush with the key's bottom face.
3. Push an M5 bolt up through each rail end; the head sits in the hex pocket. Press a nut into each knob.
4. Lay a fence arm in each end channel, slot over the bolt, and screw the knob down.
5. Slide the carriers into the slot (key down) and drop the index pins in.

## How to use
- **Door handle (vertical):**
  1. Set both fence arms to the setback you want (the scale reads edge → hole centre at the rail's edge).
  2. Pin the carriers at the handle size.
  3. Line the centre arrow up with your height mark, clamp, and drill through both bushings.
- **Drawer pull (centred):** set both fences to half the drawer height, pin the carriers at the handle size, and line the centre arrow up with the drawer's centre mark.
- **Knob (single hole):** one carrier, pinned at the centre position.
- **Hinge cup:**
  1. Hook the guide lip on the door edge. Add a shim if your hinge needs K4/K5/K6.
  2. Line the V-notch up with your hinge-height pencil line (typically 80–100 mm from the top and bottom).
  3. Bore with a 35 mm Forstner to the hinge's cup depth.
  4. Mark the screw holes through the 45/9.5 or 48/6 pattern.

## Photos to take (real makes are needed)
1. The full kit laid out (all three plates printed, plus the bushings and knobs).
2. The jig clamped on a cabinet door with carriers at 128 mm and the drill in a bushing.
3. A close-up of the index pin and the rail scale.
4. The fence arm against the door edge, showing the setback scale.
5. The hinge guide on the door edge with a shim, and the finished 35 mm cup hole.
6. A finished door with handle and hinge fitted.
7. The fit-coupon result.

## Suggested tags
woodworking, jig, cabinet, handle jig, hinge jig, drilling guide, drill bushing, kitchen, furniture, 35mm hinge

## Licence suggestion
**Standard Digital File License** or **BY-NC-SA**, so NexGen3D keeps the right to sell printed kits on Amazon while makers can print their own. Choose BY if you want others to be able to sell it too.
