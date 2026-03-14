# tests/test_news_sentiment_oracle.py
import pytest
import json
from genlayer.testing import LocalTestClient
from contracts.news_sentiment_oracle import NewsSentimentOracle

TEST_API_KEY = "test_key"

@pytest.fixture
def client():
    return LocalTestClient()

@pytest.fixture
def oracle(client):
    return client.deploy(NewsSentimentOracle, TEST_API_KEY)


# ------------------------------------------------------------------ #
#  Deployment
# ------------------------------------------------------------------ #

class TestDeployment:

    def test_deploys_successfully(self, oracle):
        assert oracle is not None

    def test_owner_is_set(self, oracle):
        owner = oracle.get_owner()
        assert owner is not None
        assert len(owner) > 0

    def test_sentiments_empty_on_deploy(self, oracle):
        all_sentiments = json.loads(oracle.get_all_sentiments())
        assert all_sentiments == {}


# ------------------------------------------------------------------ #
#  Sentiment Analysis
# ------------------------------------------------------------------ #

class TestSentimentAnalysis:

    def test_analyze_sentiment_returns_json(self, oracle):
        result = json.loads(oracle.analyze_sentiment("bitcoin"))
        assert "topic" in result
        assert "sentiment" in result
        assert "confidence" in result
        assert "summary" in result

    def test_sentiment_is_valid_value(self, oracle):
        result = json.loads(oracle.analyze_sentiment("bitcoin"))
        assert result["sentiment"] in ("BULLISH", "BEARISH", "NEUTRAL")

    def test_confidence_is_in_range(self, oracle):
        result = json.loads(oracle.analyze_sentiment("bitcoin"))
        assert 0 <= result["confidence"] <= 100

    def test_topic_field_matches(self, oracle):
        result = json.loads(oracle.analyze_sentiment("ethereum"))
        assert result["topic"] == "ethereum"

    def test_result_stored_on_chain(self, oracle):
        oracle.analyze_sentiment("bitcoin")
        stored = oracle.get_sentiment("bitcoin")
        assert stored != "NOT_FOUND"
        parsed = json.loads(stored)
        assert "sentiment" in parsed

    def test_analyze_by_category_returns_json(self, oracle):
        result = json.loads(
            oracle.analyze_sentiment_by_category("tesla", "business")
        )
        assert "sentiment" in result
        assert "category" in result
        assert result["category"] == "busin