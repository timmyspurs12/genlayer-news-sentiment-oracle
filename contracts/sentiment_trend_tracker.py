# contracts/sentiment_trend_tracker.py
# GenLayer Intelligent Contract: Sentiment Trend Tracker
#
# Tracks sentiment for multiple topics over time,
# building an on-chain sentiment history log.
# Useful for DAO governance, DeFi signals, and research.

from genlayer import gl, Address
import json


@gl.dataclass
class SentimentSnapshot:
    topic: str
    sentiment: str      # BULLISH | BEARISH | NEUTRAL
    confidence: int
    summary: str
    timestamp: int      # block timestamp
    snapshot_id: str


@gl.contract
class SentimentTrendTracker:
    """
    On-chain sentiment history tracker powered by
    NewsSentimentOracle. Records sentiment snapshots
    over time for any topic so trends can be analyzed.

    Example use cases:
        - Track Bitcoin sentiment daily
        - Monitor brand sentiment for a company
        - DAO governance: gauge community mood on proposals
    """

    oracle_address: Address
    snapshots: dict         # topic -> list of snapshots
    latest: dict            # topic -> latest snapshot
    owner: Address
    snapshot_count: int
    tracked_topics: list

    def __init__(self, oracle_address: Address) -> None:
        self.oracle_address = oracle_address
        self.snapshots = {}
        self.latest = {}
        self.owner = gl.message.sender_address
        self.snapshot_count = 0
        self.tracked_topics = []

    # ------------------------------------------------------------------ #
    #  TRACKING
    # ------------------------------------------------------------------ #

    @gl.public.write
    def record_snapshot(self, topic: str) -> str:
        """
        Fetch current sentiment and record it on-chain.
        Call this regularly (e.g. daily) to build trend data.

        Args:
            topic: Topic to track e.g. "bitcoin", "tesla stock"

        Returns:
            JSON snapshot that was recorded
        """
        # Call oracle for fresh sentiment
        oracle_result_raw = gl.call_contract(
            self.oracle_address,
            "analyze_sentiment",
            topic,
        )

        try:
            oracle_data = json.loads(oracle_result_raw)
        except Exception:
            oracle_data = {
                "sentiment": "NEUTRAL",
                "confidence": 0,
                "summary": "Could not parse oracle response",
            }

        snapshot_id = f"snap_{self.snapshot_count}"
        self.snapshot_count += 1

        snapshot = SentimentSnapshot(
            topic=topic,
            sentiment=oracle_data.get("sentiment", "NEUTRAL"),
            confidence=oracle_data.get("confidence", 0),
            summary=oracle_data.get("summary", ""),
            timestamp=gl.message.timestamp,
            snapshot_id=snapshot_id,
        )

        snap_dict = snapshot.__dict__

        # Add to topic history
        if topic not in self.snapshots:
            self.snapshots[topic] = []
            self.tracked_topics.append(topic)

        self.snapshots[topic].append(snap_dict)
        self.latest[topic] = snap_dict

        return json.dumps(snap_dict)

    @gl.public.write
    def record_multiple(self, topics: list) -> str:
        """
        Record snapshots for multiple topics at once.

        Args:
            topics: List of topics e.g. ["bitcoin", "ethereum"]

        Returns:
            JSON with all recorded snapshots
        """
        results = {}
        for topic in topics:
            result = self.record_snapshot(topic)
            results[topic] = json.loads(result)
        return json.dumps(results)

    # ------------------------------------------------------------------ #
    #  TREND ANALYSIS
    # ------------------------------------------------------------------ #

    @gl.public.write
    def analyze_trend(self, topic: str) -> str:
        """
        Analyze the sentiment trend for a topic based on
        stored snapshots. Uses LLM to detect trend direction.

        Args:
            topic: Topic to analyze trend for

        Returns:
            JSON with trend analysis
        """
        if topic not in self.snapshots or not self.snapshots[topic]:
            return json.dumps({"error": "No snapshots found for topic"})

        history = self.snapshots[topic]
        history_str = json.dumps(history)

        result = gl.eq_principle_prompt_comparative(
            history_str,
            task=f"""
            You are a trend analyst. Given this historical sentiment
            data for "{topic}", analyze the trend and return ONLY
            a valid JSON object:

            {{
              "topic": "{topic}",
              "snapshot_count": {len(history)},
              "trend": "<IMPROVING | DECLINING | STABLE | VOLATILE>",
              "current_sentiment": "<BULLISH | BEARISH | NEUTRAL>",
              "avg_confidence": <average confidence score 0-100>,
              "trend_summary": "<2 sentence description of the trend>",
              "recommendation": "<WATCH | BUY_SIGNAL | SELL_SIGNAL | HOLD>"
            }}

            Return raw JSON only, no markdown or extra text.
            """
        )

        return result

    # ------------------------------------------------------------------ #
    #  VIEWS
    # ------------------------------------------------------------------ #

    @gl.public.view
    def get_latest(self, topic: str) -> str:
        """Get the most recent snapshot for a topic."""
        if topic not in self.latest:
            return "NOT_FOUND"
        return json.dumps(self.latest[topic])

    @gl.public.view
    def get_history(self, topic: str) -> str:
        """Get all snapshots for a topic."""
        if topic not in self.snapshots:
            return "NOT_FOUND"
        return json.dumps(self.snapshots[topic])

    @gl.public.view
    def get_last_n(self, topic: str, n: int) -> str:
        """Get the last N snapshots for a topic."""
        if topic not in self.snapshots:
            return "NOT_FOUND"
        last_n = self.snapshots[topic][-n:]
        return json.dumps(last_n)

    @gl.public.view
    def get_tracked_topics(self) -> str:
        """Return all topics being tracked."""
        return json.dumps(self.tracked_topics)

    @gl.public.view
    def get_all_latest(self) -> str:
        """Return latest sentiment for all tracked topics."""
        return json.dumps(self.latest)