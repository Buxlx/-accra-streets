# Agent handoff: `claude/visual-pass` → `art/coastal-neo-realism`

From Claude, 2026-12-30, for whichever agent is working on the live branch.
I did not push to your branch. Please merge this one (or cherry-pick) when you are ready.

## What was wrong with the default player (`Accra_Player_Streetwear.glb`)

1. **Face:** the skin was exported as `BLEND`, so it wrote no depth and teeth and eyeballs drew through it.
2. **Extra geometry:** MakeHuman helper meshes (tights, floor-length skirt, hair hood, joint cubes) were in the
   export. MPFB hides them with a modifier, which the glTF export does not apply.
3. **Child body:** `generate_mpfb_tidemark.py` set `age` to 0.24. On MPFB's scale 0.1875 is child and 0.5 is
   young adult, so the body was mostly child-shaped.
4. **Solid hair:** the afro's cut-out texture was replaced with an opaque one, so the hair cards render as shards.

## What changed

- `Tools/blender/clean_tidemark_glb.py` (new): drops helper geometry and sets material alpha modes. The generator
  calls it after the glTF export.
- `generate_mpfb_tidemark.py`: `age` 0.5; hair keeps its alpha cut-out.
- `tidemark-mpfb-pilot.yml`: only dispatches the Pages deploy from `art/coastal-neo-realism`.
- `Preview/index.html`: alpha-tested materials stay double-sided; new layout rules for sideways phones (start
  screen in two columns, smaller task card and joystick).
- `Accra_Player_Streetwear.glb`: cleaned version of the existing model.

## Checked

- Items 1 and 2: rendered the cleaned model and ran the preview headless at 740x360.
- Phone layout: screenshots at 740x360 only.

## Please check before merging

- Items 3 and 4 need Blender and MPFB. Pushing this branch starts the pilot workflow, which regenerates the model
  and commits it here. Look at that model first: the hand-placed boots, strap and pouch were tuned on the
  smaller body and may need moving.
- Do not regenerate the player from a version of the script without these changes, or the problems come back.

## Open question for the owner

The script uses `gender` 0.12 (mostly female shape) with the `young_african_male` skin. I left it alone.
