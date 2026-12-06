import unittest

from miner import Miner
from blockchain_core import Block, INITIAL_REWARD


class MinerTests(unittest.TestCase):

    def test_miner_creates_valid_hash(self):
        miner = Miner(difficulty=1)

        block = Block(
            height=1,
            timestamp=1000,
            previous_hash="0" * 64,
            reward=INITIAL_REWARD,
        )

        mined_hash = miner.mine(block)

        self.assertEqual(mined_hash, block.calculate_hash())
        self.assertTrue(mined_hash.startswith("0"))

    def test_invalid_difficulty_rejected(self):
        for difficulty in [0, 6, True, 1.5]:
            with self.subTest(difficulty=difficulty):
                with self.assertRaises(ValueError):
                    Miner(difficulty=difficulty)

    def test_non_block_input_rejected(self):
        miner = Miner(difficulty=1)

        with self.assertRaises(ValueError):
            miner.mine("not a block")


if __name__ == "__main__":
    unittest.main()
