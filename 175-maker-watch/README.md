# MakerWorld listing draft: Master Challenge "Maker Watch" (contest #175)

**Title:** NexGen3D Modular Maker Watch: Twist-Lock Swappable Bezels + Quick-Swap TPU Strap

## Description
This is a complete, wearable watch built around Bambu Lab's Maker's Supply Watch Movement Kit (ZC037). Its party trick is a twist-lock bezel: drop it on, turn it 30°, and it locks. Two bezels are included. **Dive** has 60 grip flutes and a two-colour minute scale. **Facet** has a 12-sided outline and two-colour hour dots. Both bezels and the dial print face-down, so the second colour is only in the first two layers. That means just 3 filament changes and about 0.7 g of purge for the whole multicolour plate.

The TPU strap swaps without tools: its moulded pins flex into the lugs, so you can change straps in seconds. It closes with a pin-and-tuck stud.
<!-- EDIT: add your own story / why you designed it -->

**Size:** 45 mm case (47 mm bezel, 47.4 mm Facet across flats), 56 mm lug to lug, 20 mm strap, about 10.9 mm thick including the domed crystal.

## What you need
- Maker's Supply **40.5 mm Diameter Watch Movement Kit – ZC037**: movement, hands, 40.5 mm domed crystal, stem, washer and tools (add it to the BOM)
- About 11 g PLA in two colours (body and markers), plus 11.4 g TPU 95A
- Optional: the Watch Hand Setting Tool from Bambu's kit page

## Print settings (Bambu A2L, 0.4 nozzle, 0.20 mm Standard)
- **Plate 1, PLA (2 colours):** case, case back, crown + spare, crown depth guide, dial, and both bezels. About 38 min. Filament 1 is the body colour; filament 2 is the markers.
- **Plate 2, TPU 95A:** movement mount, long strap, short strap, keeper. About 55 min. Feed the TPU from an external spool, not through the AMS lite.
- No supports needed. The dial and bezels are already oriented face-down.

## Assembly
1. **Dial:** drop it into the case from the front, with its key in the 9 o'clock notch.
2. **Crystal:** press the 40.5 mm crystal into its seat until the bead snaps in.
3. **Bezel:** line up its tabs with the three notches in the case rim, push down, and turn clockwise about 30° to lock. Reverse to swap bezels.
4. **Movement:** fit the hour wheel and washer, then insert the movement from the back so the hand shaft passes through the dial. Press the TPU mount around it, with the slot facing the stem at 3 o'clock.
5. **Crown:** lay the stem in the depth guide with the start of the thread on the engraved line. Screw the crown on until its face is flush with the guide's end. Insert the stem through the case at 3 o'clock.
6. **Hands:** pull the crown out, press on the hour hand then the minute hand, both pointing at 12, and set the time.
7. **Case back:** put it in with its tabs in the notches and twist to lock. A coin fits the cross slot.
8. **Strap:** flex each strap end's pins into the lug holes. Add the keeper.

## Fit notes
All interfaces were checked against Bambu's published ZC037 movement, crystal and hand models:
- No collisions anywhere.
- The hands clear the dial by 0.75 mm.
- The dial sits 0.4 mm above the movement, as Bambu's design guide recommends.
- The dial's centre hole is 1.8 mm and the crown hole is 1.1 mm (the guide's values for a 0.4 mm nozzle).

## Design notes
Designed by @<your MakerWorld name> (NexGen3D). The parametric source (watch.py, CadQuery) is included, so wrist length, strap width and bezel styles can be changed.

---
Before publishing:
- [ ] Print both plates and assemble with the ZC037 kit. Take real photos: on the wrist, the bezel swap, and an exploded flat-lay.
- [ ] Test the crystal snap and the bezel twist; adjust `R_CRYS` / `TOL` in watch.py if they're too tight or loose.
- [ ] Fill in your story and MakerWorld name.
- [ ] Upload as an original model (not a Remix), add the ZC037 kit to the Maker's Supply BOM, then click Join the Contest and Compete (at least 24 h before 10 Jan).
- [ ] Optional: post the build story with #MakerWatch #Contests for the Community Spotlight award.
