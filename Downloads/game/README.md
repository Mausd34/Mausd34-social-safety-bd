# Connect Four with adversarial search (CSE 4383)
Python 3.8+, no extra packages (Linux may need `python3-tk`).

- `python experiment.py` : 6 heuristic pairs x 100 games; writes `games.csv`
- `python play.py` : human vs AI; writes `human_games.csv` (AI, depth, your seat, result, moves)

Search: minimax (negamax form) with alpha-beta pruning, depth 4.
Heuristics: Position, Offensive, Defensive, Hybrid (see `game.py`).
Fairness: 4 random opening moves; each opening is played twice with seats swapped.

Human play features: hover previews, move history, undo, session scores, winning-cell highlighting, and AI/human seat selection.
