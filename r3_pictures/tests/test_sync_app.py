"""sync_app: the app's slug -> drawing rule and the pack picture rule."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import sync_app  # noqa: E402


class AppRule(unittest.TestCase):
    def test_drawn_alias_plural_count_tutor(self):
        app = sync_app.App({'owl', 'numeral_2', 'tutor', 'tt_x', 'butterfly'}, {'2': 'numeral_2'}, {'tutor_counts_x': 'tt_x'})
        self.assertEqual(app.drawing('owl'), 'owl')
        self.assertEqual(app.drawing('2'), 'numeral_2')
        self.assertEqual(app.drawing('owls'), 'owl')
        self.assertEqual(app.drawing('butterflies'), 'butterfly')
        self.assertEqual(app.drawing('owls_nine'), 'owl')
        self.assertEqual(app.drawing('tutor_counts_x'), 'tt_x')
        self.assertEqual(app.drawing('tutor_holds_owl'), 'owl')
        self.assertIsNone(app.drawing('bus'))
        self.assertIsNone(app.drawing('yes'))

    def test_pictures_of_pack(self):
        pack = {'id': 'maths.grade1.term1.w01_x', 'show': {'image': 'apple_red'},
                'beat_the_tutor': {'image': 'tutor_counts_x', 'answer': 'three'},
                'rounds': [{'type': 'count_tap', 'options': ['2', '3'], 'image': 'apples_three'},
                           {'type': 'match_sort', 'groups': ['not_red'], 'items': [{'image': 'cherry'}]}]}
        self.assertEqual(sync_app.pictures_of(pack), {'apple_red', 'tutor_counts_x', 'three', '2', '3', 'apples_three', 'red', 'cherry'})


if __name__ == '__main__':
    unittest.main()
