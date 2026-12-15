import unittest
from check_accepted_package_approval import latest_approvals
class ApprovalTests(unittest.TestCase):
 def test_latest_review_wins(self):
  reviews=[{"user":{"login":"reviewer"},"submitted_at":"2026-12-15T10:00:00Z","state":"APPROVED"},
           {"user":{"login":"reviewer"},"submitted_at":"2026-12-15T11:00:00Z","state":"CHANGES_REQUESTED"},
           {"user":{"login":"other"},"submitted_at":"2026-12-15T10:30:00Z","state":"APPROVED"}]
  self.assertEqual(latest_approvals(reviews),{"other"})
 def test_stale_commit_approval_is_rejected(self):
  reviews=[{"user":{"login":"reviewer"},"submitted_at":"2026-12-15T10:00:00Z","state":"APPROVED","commit_id":"old"}]
  self.assertEqual(latest_approvals(reviews,"current"),set())
 def test_current_commit_approval_is_accepted(self):
  reviews=[{"user":{"login":"reviewer"},"submitted_at":"2026-12-15T10:00:00Z","state":"APPROVED","commit_id":"current"}]
  self.assertEqual(latest_approvals(reviews,"current"),{"reviewer"})
 def test_missing_reviews(self):self.assertEqual(latest_approvals([]),set())
if __name__=="__main__":unittest.main(verbosity=2)
