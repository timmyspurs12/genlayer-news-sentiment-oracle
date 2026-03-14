# contracts/sentiment_prediction_market.py
# GenLayer Intelligent Contract: Sentiment Prediction Market
#
# Users bet on whether a topic's sentiment will be
# BULLISH or BEARISH by a deadline. The NewsSentimentOracle
# resolves the market automatically and trustlessly.

from genlayer import gl, Address
import json


@gl.dataclass
class SentimentMarket:
    topic: str
    category: str
    description: str
    deadline: int
    resolved: bool
    outcome: str        # BULLISH | BEARISH | NEUTRAL | PENDING
    total_pool: int
    bullish_pool: int
    bearish_pool: int


@gl.dataclass
class SentimentBet:
    bettor: Address
    market_id: str
    prediction: str     # BULLISH | BEARISH
    amount: int


@gl.contract
class SentimentPredictionMarket:
    """
    Prediction market where users bet on news sentiment outcomes.
    Powered by the NewsSentimentOracle 3rd party integration.

    Example use case:
        "Will Bitcoin sentiment be BULLISH or BEARISH
         based on news in the next 24 hours?"
    """

    oracle_address: Address
    markets: dict
    bets: dict
    user_bets: dict
    owner: Address
    market_count: int

    def __init__(self, oracle_address: Address) -> None:
        self.oracle_address = oracle_address
        self.markets = {}
        self.bets = {}
        self.user_bets = {}
        self.owner = gl.message.sender_address
        self.market_count = 0

    # ------------------------------------------------------------------ #
    #  MARKET CREATION
    # ------------------------------------------------------------------ #

    @gl.public.write
    def create_market(
        self,
        topic: str,
        category: str,
        description: str,
        deadline: int,
    ) -> str:
        """
        Create a new sentiment prediction market.

        Args:
            topic:       NewsData.io search topic e.g. "bitcoin"
            category:    News category e.g. "business", "technology"
            description: Human readable e.g. "Bitcoin sentiment 24h"
            deadline:    Unix timestamp when betting closes

        Returns:
            market_id string
        """
        assert gl.message.sender_address == self.owner, "Only owner"

        market_id = f"market_{self.market_count}"
        self.market_count += 1

        market = SentimentMarket(
            topic=topic,
            category=category,
            description=description,
            deadline=deadline,
            resolved=False,
            outcome="PENDING",
            total_pool=0,
            bullish_pool=0,
            bearish_pool=0,
        )

        self.markets[market_id] = market.__dict__
        return market_id

    # ------------------------------------------------------------------ #
    #  BETTING
    # ------------------------------------------------------------------ #

    @gl.public.write
    def place_bet(
        self,
        market_id: str,
        prediction: str,
        amount: int,
    ) -> str:
        """
        Place a bet on a sentiment market.

        Args:
            market_id:  Market to bet on
            prediction: "BULLISH" or "BEARISH"
            amount:     Amount to wager

        Returns:
            bet_key string
        """
        assert market_id in self.markets, "Market not found"
        assert prediction in ("BULLISH", "BEARISH"), "Must be BULLISH or BEARISH"
        assert amount > 0, "Amount must be positive"

        market = self.markets[market_id]
        assert not market["resolved"], "Market already resolved"

        bettor = gl.message.sender_address
        bet_key = f"{market_id}_{str(bettor)}_{prediction}"

        bet = SentimentBet(
            bettor=bettor,
            market_id=market_id,
            prediction=prediction,
            amount=amount,
        )
        self.bets[bet_key] = bet.__dict__

        # Update pools
        market["total_pool"] += amount
        if prediction == "BULLISH":
            market["bullish_pool"] += amount
        else:
            market["bearish_pool"] += amount

        self.markets[market_id] = market

        # Track user bets
        user_key = str(bettor)
        if user_key not in self.user_bets:
            self.user_bets[user_key] = []
        self.user_bets[user_key].append(bet_key)

        return bet_key

    # ------------------------------------------------------------------ #
    #  RESOLUTION
    # ------------------------------------------------------------------ #

    @gl.public.write
    def resolve_market(self, market_id: str) -> str:
        """
        Resolve market by calling the NewsSentimentOracle.
        Anyone can call this after the deadline passes.

        Returns:
            JSON with resolution details and payouts
        """
        assert market_id in self.markets, "Market not found"
        market = self.markets[market_id]
        assert not market["resolved"], "Already resolved"

        # Call the oracle
        oracle_result_raw = gl.call_contract(
            self.oracle_address,
            "analyze_sentiment_by_category",
            market["topic"],
            market["category"],
        )

        try:
            oracle_data = json.loads(oracle_result_raw)
            outcome = oracle_data.get("sentiment", "NEUTRAL")
            confidence = oracle_data.get("confidence", 0)
        except Exception:
            outcome = "NEUTRAL"
            confidence = 0

        # Mark resolved
        market["resolved"] = True
        market["outcome"] = outcome
        self.markets[market_id] = market

        # Calculate payouts
        payouts = self._calculate_payouts(
            market_id, outcome, market["total_pool"]
        )

        return json.dumps({
            "status": "RESOLVED",
            "market_id": market_id,
            "topic": market["topic"],
            "outcome": outcome,
            "confidence": confidence,
            "total_pool": market["total_pool"],
            "bullish_pool": market["bullish_pool"],
            "bearish_pool": market["bearish_pool"],
            "payouts": payouts,
            "oracle_summary": oracle_data.get("summary", ""),
        })

    def _calculate_payouts(
        self, market_id: str, outcome: str, total_pool: int
    ) -> dict:
        """Proportional payout calculation for winners."""
        winners_stake = 0
        winning_bets = []

        for bet_key, bet in self.bets.items():
            if (
                bet["market_id"] == market_id
                and bet["prediction"] == outcome
            ):
                winners_stake += bet["amount"]
                winning_bets.append(bet)

        if winners_stake == 0:
            return {}

        payouts = {}
        for bet in winning_bets:
            share = bet["amount"] / winners_stake
            payout = int(share * total_pool)
            payouts[str(bet["bettor"])] = payout

        return payouts

    # ------------------------------------------------------------------ #
    #  VIEWS
    # ------------------------------------------------------------------ #

    @gl.public.view
    def get_market(self, market_id: str) -> str:
        if market_id not in self.markets:
            return "NOT_FOUND"
        return json.dumps(self.markets[market_id])

    @gl.public.view
    def get_all_markets(self) -> str:
        return json.dumps(self.markets)

    @gl.public.view
    def get_user_bets(self, user_address: str) -> str:
        bet_keys = self.user_bets.get(user_address, [])
        user_bets = {k: self.bets[k] for k in bet_keys if k in self.bets}
        return json.dumps(user_bets)

    @gl.public.view
    def get_market_odds(self, market_id: str) -> str:
        """Return current bullish vs bearish pool split."""
        if market_id not in self.markets:
            return "NOT_FOUND"
        market = self.markets[market_id]
        total = market["total_pool"]
        if total == 0:
            return json.dumps({"bullish_pct": 50, "bearish_pct": 50})
        return json.dumps({
            "bullish_pct": round(market["bullish_pool"] / total * 100),
            "bearish_pct": round(market["bearish_pool"] / total * 100),
            "total_pool": total,
        })