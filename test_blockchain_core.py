import unittest

from blockchain_core import (
    COIN,
    MAX_SUPPLY,
    MINING_ALLOCATION,
    OWNER_ALLOCATION,
    INITIAL_REWARD,
    HALVING_INTERVAL,
    NexoraChain,
    Block,
    block_reward,
)

from digital_signature import generate_key_pair
from transaction import Transaction


class CoreTests(unittest.TestCase):

    def create_signed_transaction(self, nonce=1, recipient="Bob"):
        private_key, public_key = generate_key_pair()

        tx = Transaction(
            sender="temporary",
            recipient=recipient,
            amount=100,
            fee=2,
            nonce=nonce,
            timestamp=1000,
        )

        tx.sign(private_key, public_key)
        return tx

    def create_transaction_with_keys(
        self, private_key, public_key, nonce, recipient
    ):
        tx = Transaction(
            sender="temporary",
            recipient=recipient,
            amount=100,
            fee=2,
            nonce=nonce,
            timestamp=1000,
        )
        tx.sign(private_key, public_key)
        return tx

    # Mining reward tests

    def test_initial_reward(self):
        self.assertEqual(block_reward(1, 0), 50 * COIN)

    def test_reward_at_halving_boundary(self):
        self.assertEqual(
            block_reward(HALVING_INTERVAL, 0),
            INITIAL_REWARD,
        )

    def test_reward_after_halving(self):
        self.assertEqual(
            block_reward(HALVING_INTERVAL + 1, 0),
            INITIAL_REWARD // 2,
        )

    def test_second_halving(self):
        self.assertEqual(
            block_reward(2 * HALVING_INTERVAL + 1, 0),
            INITIAL_REWARD // 4,
        )

    def test_partial_reward_at_mining_cap(self):
        self.assertEqual(
            block_reward(1, MINING_ALLOCATION - 7),
            7,
        )

    def test_no_reward_at_mining_cap(self):
        self.assertEqual(
            block_reward(1, MINING_ALLOCATION),
            0,
        )

    def test_reward_never_exceeds_remaining_allocation(self):
        self.assertLessEqual(
            block_reward(1, MINING_ALLOCATION - 10),
            10,
        )

    def test_negative_supply_rejected(self):
        with self.assertRaises(ValueError):
            block_reward(1, -1)

    def test_invalid_height_rejected(self):
        with self.assertRaises(ValueError):
            block_reward(0, 0)

    def test_non_integer_inputs_rejected(self):
        for height, issued in [
            (1.5, 0),
            (True, 0),
            (1, 1.2),
            (1, False),
        ]:
            with self.subTest(height=height, issued=issued):
                with self.assertRaises(ValueError):
                    block_reward(height, issued)

    def test_zero_reward_after_integer_schedule_ends(self):
        height = 1

        while block_reward(height, 0) > 0:
            height += HALVING_INTERVAL

        self.assertEqual(block_reward(height, 0), 0)

    def test_total_emission_schedule_is_near_28m(self):
        total = 0
        height = 1

        while True:
            reward = block_reward(height, 0)

            if reward == 0:
                break

            total += reward * HALVING_INTERVAL
            height += HALVING_INTERVAL

        self.assertEqual(
            total,
            2_799_999_996_920_000,
        )

        self.assertLessEqual(total, MINING_ALLOCATION)

    def test_allocation_constants(self):
        self.assertEqual(MAX_SUPPLY, 30_000_000 * COIN)
        self.assertEqual(MINING_ALLOCATION, 28_000_000 * COIN)
        self.assertEqual(OWNER_ALLOCATION, 2_000_000 * COIN)

        self.assertEqual(
            MINING_ALLOCATION + OWNER_ALLOCATION,
            MAX_SUPPLY,
        )

    # Block mining tests

    def test_block_mining_produces_valid_hash(self):
        block = Block(
            height=1,
            timestamp=1000,
            previous_hash="0" * 64,
            reward=INITIAL_REWARD,
        )

        mined_hash = block.mine(difficulty=1)

        self.assertEqual(mined_hash, block.calculate_hash())
        self.assertTrue(mined_hash.startswith("0"))

    def test_block_mining_rejects_bad_difficulty(self):
        block = Block(
            height=1,
            timestamp=1000,
            previous_hash="0" * 64,
            reward=INITIAL_REWARD,
        )

        for difficulty in [0, 6, True, 1.5]:
            with self.subTest(difficulty=difficulty):
                with self.assertRaises(ValueError):
                    block.mine(difficulty)

    # Chain validation tests

    def test_tampering_detected(self):
        chain = NexoraChain(difficulty=1)
        chain.mine_block("original")
        chain.blocks[1].note = "changed"

        self.assertFalse(chain.validate())

    def test_malformed_chain_detected(self):
        chain = NexoraChain(difficulty=1)
        chain.mine_block("valid")
        chain.blocks.append("not a block")

        self.assertFalse(chain.validate())

    def test_mining_never_exceeds_allocation(self):
        chain = NexoraChain(difficulty=1)

        for _ in range(5):
            chain.mine_block("supply test")

        self.assertLessEqual(
            chain.issued_supply,
            MINING_ALLOCATION,
        )
        self.assertTrue(chain.validate())

    def test_bad_difficulty_rejected(self):
        for difficulty in [0, 6, True, 1.5]:
            with self.subTest(difficulty=difficulty):
                with self.assertRaises(ValueError):
                    NexoraChain(difficulty=difficulty)

    def test_miner_created_blocks_pass_chain_validation(self):
        chain = NexoraChain(difficulty=1)

        first_block = chain.mine_block("first miner test")
        second_block = chain.mine_block("second miner test")

        self.assertTrue(first_block.hash.startswith("0"))
        self.assertTrue(second_block.hash.startswith("0"))
        self.assertTrue(chain.validate())

    def test_mine_block_rejects_invalid_note(self):
        chain = NexoraChain(difficulty=1)

        with self.assertRaises(ValueError):
            chain.mine_block(note=123)

    def test_mine_block_rejects_non_list_transactions(self):
        chain = NexoraChain(difficulty=1)

        with self.assertRaises(ValueError):
            chain.mine_block(
                "invalid transactions",
                transactions="not a list",
            )

    def test_mine_block_rejects_invalid_existing_chain(self):
        chain = NexoraChain(difficulty=1)
        chain.mine_block("original")
        chain.blocks[1].note = "tampered"

        with self.assertRaises(ValueError):
            chain.mine_block("new block")

    def test_validate_rejects_negative_nonce(self):
        chain = NexoraChain(difficulty=1)
        chain.mine_block("nonce test")
        chain.blocks[1].nonce = -1

        self.assertFalse(chain.validate())

    def test_validate_rejects_issued_supply_mismatch(self):
        chain = NexoraChain(difficulty=1)
        chain.mine_block("supply test")
        chain.issued_supply += 1

        self.assertFalse(chain.validate())

    def test_validate_rejects_empty_chain(self):
        chain = NexoraChain(difficulty=1)
        chain.blocks.clear()

        self.assertFalse(chain.validate())

    def test_validate_rejects_invalid_difficulty_after_creation(self):
        chain = NexoraChain(difficulty=1)
        chain.difficulty = True

        self.assertFalse(chain.validate())

    def test_height_returns_latest_block_height(self):
        chain = NexoraChain(difficulty=1)

        self.assertEqual(chain.height, 0)

        chain.mine_block("height test")

        self.assertEqual(chain.height, 1)

    def test_validate_rejects_negative_timestamp(self):
        chain = NexoraChain(difficulty=1)
        chain.mine_block("timestamp test")
        chain.blocks[1].timestamp = -1

        self.assertFalse(chain.validate())

    def test_validate_rejects_invalid_previous_hash(self):
        chain = NexoraChain(difficulty=1)
        chain.mine_block("previous hash test")

        block = chain.blocks[1]
        block.previous_hash = "1" * 64
        block.mine(difficulty=1)

        self.assertFalse(chain.validate())

    # Transaction tests

    def test_block_accepts_signed_transaction(self):
        chain = NexoraChain(difficulty=1)
        tx = self.create_signed_transaction()

        block = chain.mine_block(
            "transaction test",
            transactions=[tx],
        )

        self.assertEqual(len(block.transactions), 1)
        self.assertTrue(block.transactions[0].validate())
        self.assertTrue(chain.validate())

    def test_invalid_transaction_rejected(self):
        chain = NexoraChain(difficulty=1)
        tx = self.create_signed_transaction()
        tx.amount = 999

        with self.assertRaises(ValueError):
            chain.mine_block(
                "invalid transaction",
                transactions=[tx],
            )

    def test_duplicate_transaction_in_block_rejected(self):
        chain = NexoraChain(difficulty=1)
        tx = self.create_signed_transaction()

        with self.assertRaises(ValueError):
            chain.mine_block(
                "duplicate test",
                transactions=[tx, tx],
            )

    def test_duplicate_transaction_across_blocks_rejected(self):
        chain = NexoraChain(difficulty=1)
        tx = self.create_signed_transaction()

        chain.mine_block(
            "first block",
            transactions=[tx],
        )

        with self.assertRaises(ValueError):
            chain.mine_block(
                "second block",
                transactions=[tx],
            )

        self.assertTrue(chain.validate())

    def test_transaction_tampering_detected(self):
        chain = NexoraChain(difficulty=1)
        tx = self.create_signed_transaction()

        block = chain.mine_block(
            "transaction test",
            transactions=[tx],
        )

        block.transactions[0].amount = 500

        self.assertFalse(chain.validate())

    # Transaction nonce tests

    def test_sequential_nonce_across_blocks(self):
        chain = NexoraChain(difficulty=1)
        private_key, public_key = generate_key_pair()

        tx1 = self.create_transaction_with_keys(
            private_key, public_key, 1, "Bob"
        )
        tx2 = self.create_transaction_with_keys(
            private_key, public_key, 2, "Charlie"
        )

        chain.mine_block("first transaction", [tx1])
        chain.mine_block("second transaction", [tx2])

        self.assertTrue(chain.validate())

    def test_out_of_order_nonce_rejected(self):
        chain = NexoraChain(difficulty=1)
        private_key, public_key = generate_key_pair()

        tx2 = self.create_transaction_with_keys(
            private_key, public_key, 2, "Charlie"
        )

        with self.assertRaises(ValueError):
            chain.mine_block("wrong nonce", [tx2])

        self.assertTrue(chain.validate())

    def test_nonce_gap_rejected(self):
        chain = NexoraChain(difficulty=1)
        private_key, public_key = generate_key_pair()

        tx1 = self.create_transaction_with_keys(
            private_key, public_key, 1, "Bob"
        )
        tx3 = self.create_transaction_with_keys(
            private_key, public_key, 3, "David"
        )

        chain.mine_block("nonce one", [tx1])

        with self.assertRaises(ValueError):
            chain.mine_block("nonce three", [tx3])

        self.assertTrue(chain.validate())


if __name__ == "__main__":
    unittest.main()
