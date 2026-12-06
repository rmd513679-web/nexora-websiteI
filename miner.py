"""Educational NEXORA miner module.
Experimental only; not for real funds.
"""

from blockchain_core import Block, DEMO_DIFFICULTY


class Miner:
    """A simple educational interface for block mining."""

    def __init__(self, difficulty=DEMO_DIFFICULTY):
        if (
            not isinstance(difficulty, int)
            or isinstance(difficulty, bool)
            or not 1 <= difficulty <= 5
        ):
            raise ValueError("invalid demo difficulty")

        self.difficulty = difficulty

    def mine(self, block):
        """Mine a Block and return its resulting hash."""

        if not isinstance(block, Block):
            raise ValueError("block must be a Block instance")

        return block.mine(self.difficulty)
