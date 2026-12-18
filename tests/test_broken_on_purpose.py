import unittest


class BrokenOnPurpose(unittest.TestCase):
    def test_fails_to_prove_the_gate(self):
        self.fail("broken on purpose to prove the gate fails (issue #6)")
