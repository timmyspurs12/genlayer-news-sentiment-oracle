# tests/test_sentiment_trend_tracker.py
import pytest
import json
from genlayer.testing import LocalTestClient
from contracts.news_sentiment_oracle import NewsSentimentOracle
from contracts.sentiment_trend_tracker import SentimentTrendTracker

TEST_API_KEY = "test_key"

@pytest.fixture
def client():
    return LocalTestClient()

@pytest.fixture
def oracle(client):
    return client.deploy(NewsSentimentOracle, TEST_API_KEY)

@pytest.fixture
def tracker(client, oracle):
    return client.deploy(SentimentTrendTracker, oracle.address)


# ------------------------------------------------------------------ #
#  Deployment
# ------------------------------------------------------------------ #

class TestDeployment:

    def test_deploys_successfully(self, tracker):
        assert tracker is not None

    def test_no_topics_on_deploy(self, tracker):
        topics = json.loads(tracker.get_tracked_topics())
        assert topics == []

    def test_no_snapshots_on_deploy(self, tracker):
        result = tracker.get_latest("bitcoin")
        assert result == "NOT_FOUND"


# ------------------------------------------------------------------ #
#  Snapshot Recording
# ------------------------------------------------------------------ #

class TestSnapshots:

    def test_record_snapshot_returns_json(self, tracker):
        result = json.loads(tracker.record_snapshot("bitcoin"))
        assert "topic" in result
        assert "sentiment" in result
        assert "confidence" in result
        assert "snapshot_id" in result

    def test_topic_added_to_tracked(self, tracker):
        tracker.record_snapshot("bitcoin")
        topics = json.loads(tracker.get_tracked_topics())
        assert "bitcoin" in topics

    def test_snapshot_stored_in_history(self, tracker):
        tracker.record_snapshot("bitcoin")
        history = json.loads(tracker.get_history("bitcoin"))
        assert len(history) == 1

    def test_multiple_snapshots_accumulate(self, tracker):
        tracker.record_snapshot("bitcoin")
        tracker.record_snapshot("bitcoin")
        tracker.record_snapshot("bitcoin")
        history = json.loads(tracker.get_history("bitcoin"))
        assert len(history) == 3

    def test_latest_updated_on_record(self, tracker):
        tracker.record_snapshot("bitcoin")
        tracker.record_snapshot("bitcoin")
        latest = json.loads(tracker.get_latest("bitcoin"))
        assert latest["snapshot_id"] == "snap_1"

    def test_record_multiple_topics(self, tracker):
        tracker.record_multiple(["bitcoin", "ethereum", "tesla"])
        topics = json.loads(tracker.get_tracked_topics())
        assert "bitcoin" in topics
        assert "ethereum" in topics
        assert "tesla" in topics

    def test_get_last_n(self, tracker):
        for _ in range(5):
            tracker.record_snapshot("bitcoin")
        last_2 = json.loads(tracker.get_last_n("bitcoin", 2))
        assert len(last_2) == 2

    def test_get_all_latest(self, tracker):
        tracker.record_snapshot("bitcoin")
        tracker.record_snapshot("ethereum")
        all_latest = json.loads(tracker.get_all_latest())
        assert "bitcoin" in all_latest
        assert "ethereum" in all_latest


# ------------------------------------------------------------------ #
#  Trend Analysis
# ------------------------------------------------------------------ #

class TestTrendAnalysis:

    def test_analyze_trend_returns_json(self, tracker):
        tracker.record_snapshot("bitcoin")
        tracker.record_snapshot("bitcoin")
        result = json.loads(tracker.analyze_trend("bitcoin"))
        assert "trend" in result
        assert "current_sentiment" in result
        assert "recommendation" in result

    def test_trend_is_valid_value(self, tracke