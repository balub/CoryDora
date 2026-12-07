# Additional 3D models

All assembled PCB components have resolving STEP model assignments. Added models use project-relative paths; existing working standard KiCad model links remain in place. SW1–SW7, SW8, J4 and U1 were updated through native KiCad properties. The nRF model was also saved in the ISC library footprint.

| File | Source | Notes |
| --- | --- | --- |
| ks33.step | https://github.com/DeltaWhy/ols/blob/main/other/ks33.step | Author's Gateron KS-33/KS-27 model. Git LFS payload SHA-256 b505cb60d8d2102cb4149c918083861bd3ee09c9983168a81f113a5fece47f5c verified. 15 x 15 mm body envelope; Z -3.25 to 8.55 mm. Author uses measured 11.8 mm total height; use as visualization, not an exact tolerance envelope for every KS-33 variant. |
| USB_C_Receptacle_Palconn_UTC16-G.step | https://github.com/Duckle29/kicad-packages3D/tree/USB_C_Receptacle_Palconn_UTC16-G | Model from original KiCad contribution. Valid solid; bounds X +/-4.47, Y -4.83 to 2.8, Z -1 to 3.25 mm. Pad and mounting-slot alignment checked in native preview. |
| ROT_EC11E.step | https://github.com/ebastler/marbastlib/blob/main/3dmodels/ROT_EC11E.step | Valid solid. Native top and side previews checked. Confirm the exact purchased encoder variant before using the model for tight enclosure clearances. The alternative horfee model was rejected for use pending review: its shaft top was at Z 26.6 mm. |

BQ24075: `TI_RGT0016C.step` is attached as a representative package visualization, downloaded from https://webench.ti.com/cad/dlbxl.cgi/newstep/RGT0016C.stp . It has a 3 x 3 x 1 mm envelope but a 1.88 mm exposed pad, so it is not an exact match to the existing 1.6 mm pad footprint. This model is for visualization only; the PCB footprint was not changed. TI exact-part CAD page: https://app.ultralibrarian.com/details/15a98e3a-103f-11e9-ab3a-0a3560a4cccc/Texas-Instruments/BQ24075RGTR

Mounting holes, test pads, and the solder bridge intentionally have no component body models.
