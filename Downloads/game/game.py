"""Connect Four rules, four heuristics and alpha-beta minimax (bitboard based)."""
import random

ROWS, COLS, H = 6, 7, 7          # H = bits per column (6 cells + 1 guard bit)
ORDER = [3, 2, 4, 1, 5, 0, 6]    # centre-first ordering gives more pruning
WIN = 10**6
bit = lambda c, r: 1 << (c * H + r)
ones = lambda x: bin(x).count("1")

# All 69 four-cell lines on the board
WINDOWS = [sum(bit(c + i*dc, r + i*dr) for i in range(4))
           for c in range(COLS) for r in range(ROWS)
           for dc, dr in ((1, 0), (0, 1), (1, 1), (1, -1))
           if 0 <= c + 3*dc < COLS and 0 <= r + 3*dr < ROWS]
# Positional value of a cell = number of winning lines passing through it
CELLS = [(bit(c, r), sum(1 for w in WINDOWS if w & bit(c, r)))
         for c in range(COLS) for r in range(ROWS)]

def won(b):
    for s in (1, H, H - 1, H + 1):
        m = b & (b >> s)
        if m & (m >> 2*s):
            return True
    return False

def winning_cells(b):
    """Return all cells that belong to a completed winning line."""
    cells = set()
    for w in WINDOWS:
        if (w & b) == w:
            for c in range(COLS):
                for r in range(ROWS):
                    cell = bit(c, r)
                    if w & cell:
                        cells.add(cell)
    return cells

def immediate_wins(bd, player=None):
    """List legal moves that win immediately for a specified player."""
    player = bd.turn if player is None else player
    return [
        c for c in bd.legal()
        if won(bd.p[player] | bit(c, bd.height[c]))
    ]

class Board:
    def __init__(self):
        self.p = [0, 0]
        self.height = [0]*COLS
        self.moves = []

    @property
    def turn(self):
        return len(self.moves) % 2

    def legal(self):
        return [c for c in ORDER if self.height[c] < ROWS]

    def play(self, c):
        if c not in range(COLS):
            raise ValueError(f"invalid column: {c}")
        if self.height[c] >= ROWS:
            raise ValueError(f"column {c} is full")
        self.p[self.turn] |= bit(c, self.height[c])
        self.height[c] += 1
        self.moves.append(c)

    def undo(self):
        if not self.moves:
            raise IndexError("cannot undo from an empty board")
        c = self.moves.pop()
        self.height[c] -= 1
        self.p[self.turn] ^= bit(c, self.height[c])

    def last_player_won(self):
        return bool(self.moves) and won(self.p[1 - self.turn])

# ---------------- heuristics: score from `me`'s point of view ----------------
def h_position(me, opp):
    return sum(v if me & m else -v if opp & m else 0 for m, v in CELLS)

def _windows(me, opp, two, three, opp_two, opp_three):
    score = 0
    for w in WINDOWS:
        a, b = me & w, opp & w
        if a and not b:
            n = ones(a)
            score += three if n == 3 else two if n == 2 else 0
        elif b and not a:
            n = ones(b)
            score -= opp_three if n == 3 else opp_two if n == 2 else 0
    return score

def h_offensive(me, opp):
    return _windows(me, opp, two=10, three=100, opp_two=2, opp_three=20)

def h_defensive(me, opp):
    return _windows(me, opp, two=2, three=20, opp_two=10, opp_three=100)

def h_hybrid(me, opp):
    """Balanced windows + position + odd/even row threats (zugzwang)."""
    score = _windows(me, opp, 5, 50, 5, 60) + 2*h_position(me, opp)
    filled = me | opp
    first = ones(me) == ones(opp)    # search depth is even, so `me` is to move
    for w in WINDOWS:
        for stones, other, sign, is_first in ((me, opp, 1, first), (opp, me, -1, not first)):
            if not other & w and ones(stones & w) == 3:
                gap = w & ~filled
                if gap:
                    row = (gap.bit_length() - 1) % H
                    if (row % 2 == 0) == is_first:   # first player wants rows 1,3,5
                        score += sign*40
    return score

HEURISTICS = {"Position": h_position, "Offensive": h_offensive,
              "Defensive": h_defensive, "Hybrid": h_hybrid}

# ---------------- adversarial search ----------------
def _negamax(bd, depth, alpha, beta, h):
    if bd.last_player_won():
        return -(WIN + depth)          # prefer quicker wins, slower losses
    if len(bd.moves) == ROWS*COLS:
        return 0
    if depth == 0:
        return h(bd.p[bd.turn], bd.p[1 - bd.turn])
    for c in bd.legal():
        bd.play(c)
        val = -_negamax(bd, depth - 1, -beta, -alpha, h)
        bd.undo()
        if val >= beta:
            return val
        alpha = max(alpha, val)
    return alpha

def best_move(bd, h, depth=4, rng=random):
    # Tactical moves are resolved before the search so short wins and forced
    # blocks stay reliable even at low search depths.
    own_wins = immediate_wins(bd)
    if own_wins:
        return rng.choice(own_wins)

    opponent_wins = immediate_wins(bd, 1 - bd.turn)
    if opponent_wins:
        return rng.choice(opponent_wins)

    best, choices = -10**9, []
    for c in bd.legal():
        bd.play(c)
        # window (best-1, inf) keeps ties exact so they can be broken randomly
        val = -_negamax(bd, depth - 1, -10**9, -(best - 1), h)
        bd.undo()
        if val > best:
            best, choices = val, [c]
        elif val == best:
            choices.append(c)
    return rng.choice(choices)
