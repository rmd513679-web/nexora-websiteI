"""Educational NEXORA miner module.
Experimental only; not for real funds.
"""


class Miner:
    """A simple educational interface for block mining."""

    def __init__(self, difficulty=None):
        if difficulty is None:
            from blockchain_core import DEMO_DIFFICULTY
            difficulty = DEMO_DIFFICULTY

        if (
            not isinstance(difficulty, int)
            or isinstance(difficulty, bool)
            or not 1 <= difficulty <= 5
        ):
            raise ValueError("invalid demo difficulty")

        self.difficulty = difficulty

    def mine(self, block):
        """Mine a block and return its resulting hash."""

        if not callable(getattr(block, "mine", None)):
            raise ValueError("block must support mining")

        return block.mine(self.difficulty)
