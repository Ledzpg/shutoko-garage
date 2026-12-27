# Signs and ads

![C1 by day, with road signs and rooftop ads](images/07-c1-signs-day.jpg)

*Kanban* is Japanese for sign, and it is the word used in the files.

## Road signs

| Master | Materials | Uses | For |
|---|---|---|---|
| `Masr_ImpKanban` | 392 | 868 | Rectangular signs |
| `Masr_ImpKanbanMask` | 67 | 319 | Cut-out signs: round, shields, chevrons |

| Parameter | What it does |
|---|---|
| `tex_color` | The drawing of the sign |
| `tex_Signref` | How much it reflects: `Tdf_sRGB_50` is even mid-gray (57 materials), `Tdf_sRGB_100` is white (32) |
| `tex_emi`, `mul_emi` | Signs that glow. Usually (0.3, 0.3, 0.3), from 0.04 to 0.5 |
| `tex_normal` | Relief |

It is likely that `tex_Signref` imitates reflective film, which shines back at the headlights. We did not read the formula.

Materials named `..._ura` are the back of a sign. The faces are one-sided: **if you draw both sides, you will see mirrored writing from behind.**

Most used signs:

| Material | Meaning | Uses |
|---|---|---|
| `Misr_kbs_cr_oogata1` | Large vehicles | 108 |
| `Misr_kbs_dia_gouryu` | Diamond, merge | 74 |
| `Misr_kbs_dia_curve_r` | Diamond, right-hand bend | 45 |
| `Misr_kbs_lname_haneda`, `_kan`, `_yokohane` | Route names | 74 |
| `Misr_kbs_hijo_kaidan` | Emergency stairs | 24 |
| `Misr_kbs_cr_40`, `_50`, `_60` | Speed limits | 33 |

To swap a sign for your own, replace the texture in `tex_color` and keep the same proportions.

## Sponsor ads

There are 54 materials of the master `Ma_MK_`, one per brand, such as `Mi_MK_ENKEI` and `Mi_MK_WORK`. Each has a single parameter, `tex`, with the picture. That makes them the simplest ads to change. The brands belong to their owners.

## Animated panels

`Masr_ImpAnim` (21 materials, 265 uses) and `Masr_ImpAnim_add` (4, 115 uses) show several frames stored in one texture, like a film strip.

| Parameter | What it does |
|---|---|
| `koma_tate` | Number of frames from top to bottom |
| `koma_yoko` | Number of frames from left to right |
| `Anim_speed` | Speed. A negative number runs backwards |
| `mul_emi` | Brightness, from 20 to 500 |

Examples:

| Material | Frames (down × across) | Speed | Brightness | Uses |
|---|---|---|---|---|
| `Misr_chika2_01_00` | 2 × default | 1 | 500 | 117 |
| `Misr_denko_r_00` | default | 1 | 100 | 107 |
| `Misr_shock_shingou_00` | 1 × 4 | 1 | 500 | 92 |
| `Misr_shingou_light_00` | 2 × 1 | 1 | 100 | 17 |
| `Mi3b_syowa_00_sh` | 8 × 4 | 0.2 | default | 1 |
| `Misb_kan_p1_00_sh` | 16 × 4 | 0.05 | default | 1 |

"Default" means the value comes from the master and we did not read it. The unit of `Anim_speed` is not confirmed either.

*Chika* means blinking, *denko* is an electronic board and *shingou* is a traffic light.
