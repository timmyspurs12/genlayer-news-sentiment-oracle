# tests/test_sentiment_prediction_market.py
import pytest
import json
from genlayer.testing import LocalTestClient
from contracts.news_sentiment_oracle import NewsSentimentOracle
from contracts.sentiment_prediction_market import SentimentPredictionMarket

TEST_API_KEY = "test_key"
FUTURE_DEADLINE = 9999999999
PAST_DEADLINE = 1000000000

@pytest.fixture
def client():
    return LocalTestClient()

@pytest.fixture
def oracle(client):
    return client.deploy(NewsSentimentOracle, TEST_API_KEY)

@pytest.fixture
def market(client, oracle):
    return client.deploy(SentimentPredictionMarket, oracle.address)


# ------------------------------------------------------------------ #
#  Deployment
# ------------------------------------------------------------------ #

class TestDeployment:

    def test_deploys_successfully(self, market):
        assert market is not None

    def test_no_markets_on_deploy(self, market):
        all_markets = json.loads(market.get_all_markets())
        assert all_markets == {}


# ------------------------------------------------------------------ #
#  Market Creation
# ------------------------------------------------------------------ #

class TestMarketCreation:

    def test_owner_creates_market(self, market):
        market_id = market.create_market(
            "bitcoin", "business", "BTC Sentiment 24h", FUTURE_DEADLINE
        )
        assert market_id == "market_0"

    def test_market_stored_correctly(self, market):
        market_id = market.create_market(
            "bitcoin", "business", "BTC Sentiment 24h", FUTURE_DEADLINE
        )
        data = json.loads(market.get_market(market_id))
        assert data["topic"] == "bitcoin"
        assert data["category"] == "business"
        assert data["resolved"] == False
        assert data["outcome"] == "PENDING"
        assert data["total_pool"] == 0
        assert data["bullish_pool"] == 0
        assert data["bearish_pool"] == 0

    def test_multiple_markets_unique_ids(self, market):
        id1 = market.create_market(
            "bitcoin", "business", "BTC", FUTURE_DEADLINE
        )
        id2 = market.create_market(
            "ethereum", "technology", "ETH", FUTURE_DEADLINE
        )
        assert id1 != id2

    def test_get_nonexistent_market(self, market):
        assert market.get_market("market_99") == "NOT_FOUND"


# ------------------------------------------------------------------ #
#  Betting
# ------------------------------------------------------------------ #

class TestBetting:

    def test_place_bullish_bet(self, market):
        market_id = market.create_market(
            "bitcoin", "business", "BTC", FUTURE_DEADLINE
        )
        bet_key = market.place_bet(market_id, "BULLISH", 100)
        assert bet_key is not None

    def test_place_bearish_bet(self, market):
        market_id = market.create_market(
            "bitcoin", "business", "BTC", FUTURE_DEADLINE
        )
        bet_key = market.place_bet(market_id, "BEARISH", 200)
        assert bet_key is not None

    def test_pools_updated_correctly(self, market):
        market_id = market.create_market(
            "bitcoin", "business", "BTC", FUTURE_DEADLINE
        )
        market.place_bet(market_id, "BULLIS