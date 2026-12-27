"""AI vs AI round robin: every pair of heuristics plays 100 games."""
import csv, random, sys, time
from itertools import combinations
from multiprocessing import Pool
from game import Board, HEURISTICS, best_move, ROWS, COLS

GAMES, DEPTH, OPENING = 100, 4, 4

def play_game(job):
    a, b, i = job
    opening = random.Random(i // 2)          # same opening twice, seats swapped
    rng = random.Random(f"{a}-{b}-{i}")      # reproducible tie-breaks
    names = (a, b) if i % 2 == 0 else (b, a)
    bd, spent, count = Board(), {a: 0.0, b: 0.0}, {a: 0, b: 0}
    while len(bd.moves) < ROWS*COLS and not bd.last_player_won():
        if len(bd.moves) < OPENING:
            bd.play(opening.choice(bd.legal()))
            continue
        n = names[bd.turn]
        t = time.perf_counter()
        move = best_move(bd, HEURISTICS[n], DEPTH, rng)
        spent[n] += time.perf_counter() - t
        count[n] += 1
        bd.play(move)
    winner = names[1 - bd.turn] if bd.last_player_won() else "Draw"
    return a, b, i + 1, names[0], winner, len(bd.moves), spent, count

if __name__ == "__main__":
    jobs = [(a, b, i) for a, b in combinations(HEURISTICS, 2) for i in range(GAMES)]
    with Pool() as pool:
        results = pool.map(play_game, jobs)
    with open("games.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["heuristic_A", "heuristic_B", "game", "first_player", "winner", "moves"])
        w.writerows(r[:6] for r in results)
    print(f"Depth {DEPTH}, {GAMES} games per pair\n")
    for a, b in combinations(HEURISTICS, 2):
        won = [r[4] for r in results if r[:2] == (a, b)]
        print(f"{a} vs {b}: {won.count(a)}-{won.count(b)}, draws {won.count('Draw')}")
    print("\nHeuristic  Win  Loss Draw  W/L   ms/move")
    for n in HEURISTICS:
        mine = [r for r in results if n in r[:2]]
        win = sum(r[4] == n for r in mine)
        draw = sum(r[4] == "Draw" for r in mine)
        loss = len(mine) - win - draw
        ms = 1000*sum(r[6][n] for r in mine) / sum(r[7][n] for r in mine)
        print(f"{n:10} {win:4} {loss:4} {draw:4}  {win/max(loss,1):.2f}  {ms:.1f}")
