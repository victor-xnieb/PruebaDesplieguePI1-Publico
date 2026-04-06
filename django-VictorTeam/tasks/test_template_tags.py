from django.test import SimpleTestCase

from tasks.templatetags.tasks_extras import score_bucket, score_variant


class TasksTemplateTagsTestCase(SimpleTestCase):
    def test_score_bucket_returns_expected_bucket_for_each_range(self):
        self.assertEqual(score_bucket(4.0), "good")
        self.assertEqual(score_bucket(3.4), "warning")
        self.assertEqual(score_bucket(2.9), "danger")
        self.assertEqual(score_bucket(None), "empty")

    def test_score_variant_uses_green_for_scores_greater_or_equal_than_four(self):
        self.assertEqual(score_variant(4.0), "metric-row__value--good")
        self.assertEqual(score_variant(4.8), "metric-row__value--good")

    def test_score_variant_uses_yellow_for_scores_between_three_and_three_nine(self):
        self.assertEqual(score_variant(3.0), "metric-row__value--warning")
        self.assertEqual(score_variant(3.9), "metric-row__value--warning")

    def test_score_variant_uses_red_for_scores_below_three(self):
        self.assertEqual(score_variant(2.9), "metric-row__value--danger")
