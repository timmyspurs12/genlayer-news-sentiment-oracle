# scripts/deploy.py
import argparse
import json
import os
from dotenv import load_dotenv
from genlayer import gl_client

load_dotenv()

def deploy(network: str = "testnet"):
    api_key = os.getenv("NEWS_DATA_API_KEY")
    assert api_key, "NEWS_DATA_API_KEY not set in .env"

    print(f"\n🚀 Deploying to {network}...\n")
    client = gl_client(network=network)

    # 1. Deploy NewsSentimentOracle
    print("📡 Deploying NewsSentimentOracle...")
    oracle = client.deploy(
        contract_file="contracts/news_sentiment_oracle.py",
        args=[api_key],
    )
    print(f"   ✅ NewsSentimentOracle: {oracle.address}")

    # 2. Deploy SentimentPredictionMarket
    print("\n📊 Deploying SentimentPredictionMarket...")
    market = client.deploy(
        contract_file="contracts/sentiment_prediction_market.py",
        args=[oracle.address],
    )
    print(f"   ✅ SentimentPredictionMarket: {market.address}")

    # 3. Deploy SentimentTrendTracker
    print("\n📈 Deploying SentimentTrendTracker...")
    tracker = client.deploy(
        contract_file="contracts/sentiment_trend_tracker.py",
        args=[oracle.address],
    )
    print(f"   ✅ SentimentTrendTracker: {tracker.address}")

    # Save deployment info
    info = {
        "network": network,
        "contracts": {
            "NewsSentimentOracle": str(oracle.address),
            "SentimentPredictionMarket": str(market.address),
            "SentimentTrendTracker": str(tracker.address),
        }
    }

    with open("deployment.json", "w") as f:
        json.dump(info, f, indent=2)

    print("\n" + "─" * 50)
    print("🎉 All 3 contracts deployed!")
    print(json.dumps(info, indent=2))
    print("─" * 50)
    return info

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--network", default="testnet")
    args = parser.parse_args()
    deploy(args.network)