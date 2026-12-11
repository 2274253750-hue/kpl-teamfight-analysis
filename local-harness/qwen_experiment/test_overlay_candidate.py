import unittest

class TestOverlayMarks(unittest.TestCase):

    def test_all_empty_original(self):
        original = []
        approved = {2: 1.0}
        result = overlay_marks(original, approved)
        self.assertEqual(result, [])

    def test_zero_is_valid(self):
        original = []
        approved = {1: 0.0}
        result = overlay_marks(original, approved)
        self.assertEqual(result, [0.0])

    def test_invalid_mark_raises_value_error(self):
        original = []
        approved = {1: 0.25}
        with self.assertRaises(ValueError):
            overlay_marks(original, approved)

    def test_fixed_mark_cannot_be_changed(self):
        original = [0.5]
        approved = {1: 1.0}
        with self.assertRaises(ValueError):
            overlay_marks(original, approved)


if __name__ == '__main__':
    unittest.main()
