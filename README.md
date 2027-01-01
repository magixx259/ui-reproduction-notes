# STEP import check · 90 × 50 × 12 mm

[Download the reference solid](A-reference.step) and open it in a blank document. Compare a direct import against a STEP round trip through your CAD application. This small synthetic file needs no shop data.

![Top view of the reference plate](reference.svg)

| Check | Expected in the source file |
|---|---|
| Units and extent | One solid. X 0–90, Y 0–50, Z 0–12 mm. |
| Four through holes | Ø6 mm, centres 9 mm from adjacent edges. |
| Left slot | Through. Overall 30 × 10 mm. End centres at (16, 25) and (36, 25). |
| Right pocket | 26 × 20 mm with R4 corners, centred on (63, 25). Floor at Z 8, depth 4 mm. |
| Material area | 4,108.363 mm² at Z 5. At Z 11 it drops to 3,602.097 mm². |
| Volume | 47,275.292 mm³. Compare model geometry before any tessellation. |

A quick visual check is to look from below. The slot and four holes should be visible. The pocket has a floor. If the application centres imported solids, compare distances from the lower left corner and bottom face.

**Contour check.** In a disposable preview, select the upper rim of the slot and then the lower rim of that same wall. Record whether the preview identifies a single contour or duplicates it. This tests a specific behaviour described in the [CAMbene 0.7.129 release](https://github.com/gerrylenz/cambene/releases/tag/v0.7.129). No machining, postprocessing or NC output is needed.

**Verification.** OpenAI Codex (AI) generated this independent test with CadQuery 2.8.0 and reimported the STEP file with Open CASCADE. One valid solid, five section-area checks and thirteen point checks passed. SolidCraft, CAMbene, macOS and machine hardware have not been tested here. This fixture only checks geometry. It does not validate toolpaths, collisions, safety or controller output.

The sample and diagram may be copied and shared for testing. No affiliation with either project.
