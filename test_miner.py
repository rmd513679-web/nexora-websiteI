import unittest
from unittest.mock import patch

from miner import Miner
from blockchain_core import (
    Block,
    DEMO_DIFFICULTY,
    INITIAL_REWARD,
    NexoraChain,
)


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

    def test_default_difficulty(self):
        miner = Miner()

        self.assertEqual(
            miner.difficulty,
            DEMO_DIFFICULTY,
        )
    
    def test_invalid_difficulty_rejected(self):
        for difficulty in [0, 6, True, 1.5]:
            with self.subTest(difficulty=difficulty):
                with self.assertRaises(ValueError):
                    Miner(difficulty=difficulty)

    def test_non_block_input_rejected(self):
        miner = Miner(difficulty=1)

        with self.assertRaises(ValueError):
            miner.mine("not a block")

    def test_chain_uses_miner_for_genesis_and_new_blocks(self):
        real_mine = Miner.mine

        with patch.object(
            Miner,
            "mine",
            autospec=True,
            side_effect=real_mine,
        ) as mocked_mine:
            chain = NexoraChain(difficulty=1)
            chain.mine_block("miner integration test")

        self.assertEqual(mocked_mine.call_count, 2)

if __name__ == "__main__":
    unittest.main()
