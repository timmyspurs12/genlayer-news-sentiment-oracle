# 🗞️ GenLayer News Sentiment Oracle

A **3rd Party Integration** for the [GenLayer](https://genlayer.com)
Intelligent Contract platform that brings real-world news sentiment
on-chain — enabling trustless, AI-powered prediction markets and
sentiment tracking for any topic.

---

## What It Does

This project contains three Intelligent Contracts:

| Contract | Description |
|---|---|
| `NewsSentimentOracle` | Fetches news from NewsData.io and scores sentiment using GenLayer's LLM |
| `SentimentPredictionMarket` | Users bet on whether a topic will be BULLISH or BEARISH |
| `SentimentTrendTracker` | Records sentiment snapshots over time and detects trends on-chain |

The oracle uses GenLayer's **LLM equivalence principle** to analyze
news articles consistently across all validators — making sentiment
resolution trustless and decentralized.

---

## Architecture
```
NewsSentimentOracle
  ├── analyze_sentiment(topic)
  ├── analyze_sentiment_by_category(topic, category)
  └── compare_sentiments(topic_a, topic_b)
         │
         ▼
SentimentPredictionMarket          SentimentTrendTracker
  ├── create_market()               ├── record_snapshot(topic)
  ├── place_bet()                   ├── record_multiple(topics)
  ├── resolve_market()              ├── analyze_trend(topic)
  └── get_market_odds()             └── get_history(topic)
```

---

## Supported Topics

Any keyword works — here are popular examples:

| Category | Example Topics |
|---|---|
| 🪙 Crypto | `bitcoin`, `ethereum`, `solana` |
| 📈 Stocks | `tesla stock`, `apple earnings`, `nvidia` |
| 🌍 Macro | `US inflation`, `federal reserve`, `oil prices` |
| 🏛️ Politics | `US election`, `EU policy` |
| ⚽ Sports | `premier league`, `nba finals` |

---

## Quick Start

### Prerequisites

- Python 3.8+
- GenLayer CLI: `pip install genlayer`
- Free API key from [newsdata.io](https://newsdata.io)
  (200 calls/day on free tier)

### 1. Clone the repo
```bash
git clone https://github.com/timmyspurs12/genlayer-news-sentiment-oracle
cd genlayer-news-sentiment-oracle
```

### 2. Install dependencies
```bash
pip install genlayer python-dotenv
```

### 3. Set up your API key
```bash
echo "NEWS_DATA_API_KEY=your_key_here" > .env
```

### 4. Run tests
```bash
genlayer test
# or
pytest tests/ -v
```

### 5. Deploy to testnet
```bash
python scripts/deploy.py --network testnet
```

---

## Usage Examples

### Analyze sentiment for any topic
```python
from genlayer import gl_client

client = gl_client(network="testnet")
oracle = client.attach(
    "contracts/news_sentiment_oracle.py",
    ORACLE_ADDRESS
)

# Analyze Bitcoin sentiment
result = oracle.analyze_sentiment("bitcoin")
print(result)
# {
#   "topic": "bitcoin",
#   "sentiment": "BULLISH",
#   "confidence": 78,
#   "summary": "Bitcoin news is dominated by ETF inflows
#               and institutional adoption stories.",
#   "article_count": 5,
#   "key_themes": ["ETF", "adoption", "price rally"]
# }

# Compare two topics
result = oracle.compare_sentiments("bitcoin", "ethereum")

# Filter by category
result = oracle.analyze_sentiment_by_category(
    "tesla", "business"
)
```

### Create and resolve a prediction market
```python
market = client.attach(
    "contracts/sentiment_prediction_market.py",
    MARKET_ADDRESS
)

# Create market (owner only)
market_id = market.create_market(
    topic="bitcoin",
    category="business",
    description="BTC Sentiment - Next 24 Hours",
    deadline=1735689600,
)

# Check current odds
odds = market.get_market_odds(market_id)
# {"bullish_pct": 65, "bearish_pct": 35, "total_pool": 5000}

# Place a bet
bet_key = market.place_bet(market_id, "BULLISH", 1000)

# Resolve after deadline (anyone can call)
result = market.resolve_market(market_id)
# {
#   "status": "RESOLVED",
#   "outcome": "BULLISH",
#   "confidence": 82,
#   "total_pool": 5000,
#   "payouts": {"0xYourAddress": 5000}
# }
```

### Track sentiment trends over time
```python
tracker = client.attach(
    "contracts/sentiment_trend_tracker.py",
    TRACKER_ADDRESS
)

# Record today's snapshot
tracker.record_snapshot("bitcoin")

# Track multiple topics at once
tracker.record_multiple(["bitcoin", "ethereum", "tesla"])

# Get full history
history = tracker.get_history("bitcoin")

# Analyze the trend
trend = tracker.analyze_trend("bitcoin")
# {
#   "trend": "IMPROVING",
#   "current_sentiment": "BULLISH",
#   "avg_confidence": 74,
#   "trend_summary": "Bitcoin sentiment has improved
#                    steadily over the past 7 snapshots.",
#   "recommendation": "BUY_SIGNAL"
# }
```

---

## Project Structure
```
genlayer-news-sentiment-oracle/
├── contracts/
│   ├── news_sentiment_oracle.py           # Core 3rd party integration
│   ├── sentiment_prediction_market.py     # Prediction market contract
│   └── sentiment_trend_tracker.py         # Trend tracking contract
├── tests/
│   ├── test_news_sentiment_oracle.py
│   ├── test_sentiment_prediction_market.py
│   └── test_sentiment_trend_tracker.py
├── scripts/
│   └── deploy.py
├── .env                                   # API key (never commit this)
├── .gitignore
├── deployment.json                        # Created after deploy
└── README.md
```

---

## Deployed Contracts (Testnet)

| Contract | Address |
|---|---|
| NewsSentimentOracle | 0x2Dbb0fa0f5Dc606058BF1f004482Aea4978CE5BD |
| SentimentPredictionMarket | 0x6e77435bC662c6132c3358Ab5d1CF085f82438dF |
| SentimentTrendTracker | 0xDbD5559c4F291b0dFfB1514552737EE62f46b5C8 |

## Why This Is Powerful

GenLayer's LLM equivalence principle means sentiment is not
determined by a single trusted party — **every validator
independently analyzes the news and must reach equivalent
conclusions**, making the oracle decentralized and tamper-proof.

---

## Future Extensions

- Multi-language sentiment (Arabic, French, Spanish news)
- Sentiment-gated DAO voting
- DeFi liquidation triggers based on sentiment score
- Cross-chain sentiment feeds

---

## License

MIT

---

## About

Built as a **3rd Party Integration** contribution for the
[GenLayer Foundation Incentivized Builder Program](https://points.genlayer.com/?ref=9S5B2F2Z)

News data provided by [NewsData.io](https://newsdata.io).