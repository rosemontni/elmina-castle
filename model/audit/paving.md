# Painted paving

The 11 patches contain **756 stones**. Of these, **381** follow colour boundaries measured in the calibrated photographs. The other **375** reuse rotated and scaled neighbouring outlines in places hidden from the selected cameras. Camera IDs are stored per stone in [paving_data.py](../paving_data.py). An empty tuple indicates estimated placement. The assembly uses vector shapes and enamel materials. It contains no photographic texture.

Of 1,077 paint shapes, 426 are attached to stones classified as having visible pigment evidence. The rest are estimated or transferred. These figures classify evidence at stone level. They do not establish an exact count of original brush strokes. Dark shadows, merged colours and tiny pieces can leave extra grout visible. Coverage describes the fraction of each patch seen by at least one selected view. A visible patch may contain too little useful colour for a trace.

Open a patch below for its plan view. Cyan outlines identify estimates.

| Patch | Visible | Traced | Estimated | Stone area |
|---|---:|---:|---:|---:|
| [Inner court paving](trace-Inner%20court%20paving.jpg) | 5.3% | 0 | 75 | 37.0% |
| [Walk paving](trace-Walk%20paving.jpg) | 41.2% | 74 | 62 | 33.9% |
| [Stage paving](trace-Stage%20paving.jpg) | 62.8% | 31 | 14 | 37.5% |
| [Terrace paving 6](trace-Terrace%20paving%206.jpg) | 20.9% | 13 | 58 | 33.1% |
| [Terrace paving 5](trace-Terrace%20paving%205.jpg) | 67.4% | 27 | 13 | 36.7% |
| [Terrace paving 4](trace-Terrace%20paving%204.jpg) | 54.9% | 7 | 2 | 12.4% |
| [Terrace paving 3](trace-Terrace%20paving%203.jpg) | 78.0% | 38 | 7 | 37.2% |
| [Terrace paving 2](trace-Terrace%20paving%202.jpg) | 0.0% | 0 | 6 | 34.0% |
| [Terrace paving 1](trace-Terrace%20paving%201.jpg) | 0.8% | 0 | 14 | 28.6% |
| [Terrace paving 0](trace-Terrace%20paving%200.jpg) | 82.6% | 57 | 5 | 36.8% |
| [Courtyard paving](trace-Courtyard%20paving.jpg) | 57.2% | 134 | 119 | 42.2% |

## Reproduction and checks

[Plane and sightline extraction](paving_planes.py) runs in Blender against the assembled castle. [Tracing](../trace_paving.py) projects the calibrated images to those planes, masks occluded samples and extracts colour regions. Keep the saved survey inputs to reproduce this revision. A new visibility pass after a geometry change may alter the traces. Blender only needs the generated vector file to rebuild the model.

[Blender validation](test_paving.py) found no open edges, reversed edge pairs or zero-area triangles on the paving. Independent polygon checks found every stroke contained by its stone, every stone within its patch and no intersecting stone pairs within any one patch.
