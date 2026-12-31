import unittest

from desk import plan


class Preview(unittest.TestCase):
    def test_training(self):
        self.assertEqual(plan("move Q5 to reed"), ("Q5", "reed"))
        self.assertEqual(plan("put N3 on moss"), ("N3", "moss"))
        self.assertEqual(plan("please send D8 to the sand shelf"), ("D8", "sand"))
        self.assertIsNone(plan("send D8 to blue"))
