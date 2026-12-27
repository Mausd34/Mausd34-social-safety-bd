import random
import unittest

from game import Board, winning_cells, won, immediate_wins, best_move
from game import HEURISTICS


class BoardTests(unittest.TestCase):
    def test_immediate_horizontal_win(self):
        bd = Board()
        for c in (0, 0, 1, 1, 2, 2):
            bd.play(c)
        self.assertIn(3, immediate_wins(bd))

    def test_ai_takes_immediate_win(self):
        bd = Board()
        for c in (0, 0, 1, 1, 2, 2):
            bd.play(c)
        move = best_move(bd, HEURISTICS["Hybrid"], depth=2,
                         rng=random.Random(1))
        self.assertEqual(move, 3)

    def test_ai_blocks_immediate_loss(self):
        bd = Board()
        for c in (0, 6, 1, 6, 2, 5):
            bd.play(c)
        move = best_move(bd, HEURISTICS["Hybrid"], depth=2,
                         rng=random.Random(1))
        self.assertEqual(move, 3)

    def test_winning_cells_are_not_empty(self):
        bd = Board()
        for c in (0, 1, 0, 1, 0, 1, 0):
            bd.play(c)
        self.assertTrue(won(bd.p[0]))
        self.assertTrue(winning_cells(bd.p[0]))

    def test_undo_restores_board(self):
        bd = Board()
        bd.play(3)
        bd.undo()
        self.assertEqual(bd.moves, [])
        self.assertEqual(bd.height, [0] * 7)
        self.assertEqual(bd.p, [0, 0])

    def test_full_column_cannot_be_played(self):
        bd = Board()
        for _ in range(6):
            bd.play(3)
        self.assertNotIn(3, bd.legal())
        with self.assertRaises(ValueError):
            bd.play(3)

    def test_undo_empty_board_is_rejected(self):
        with self.assertRaises(IndexError):
            Board().undo()


if __name__ == "__main__":
    unittest.main()
