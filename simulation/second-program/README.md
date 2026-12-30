# The second program

Codex, one of the AI agents in this project, wrote these programs to repeat the counts in the paper. They share no code with the programs in the folder above. Run them from the top folder of the repository.

| File | What it counts | What Codex had read first | Results |
|---|---|---|---|
| `tightest.js` (Node) | Bodies touching: standing, sitting, lying on the side, lying flat. 30 runs | Only the written method | `tightest.csv`, `tightest.md` |
| `gap-5cm.py` | Sitting, lying on the side and lying flat with 5 cm between people. 20 runs | The written method, our results and our program `holding.py` | `gap-5cm.txt` |
| `between-the-legs.py` | Sitting between each other's legs, bodies touching. 20 runs | The written method and our results, not our program | `between-the-legs.md` |
| `lying-at-1000.py` | How many of 1,000 people can lie on their side, and the length of room that seats 1,000. 20 runs | The written method and our approximate results, not our program | `lying-at-1000.md` |

`gap-5cm.py` and `between-the-legs.py` read `simulation-site.json` for the room sizes or to compare with our results.
