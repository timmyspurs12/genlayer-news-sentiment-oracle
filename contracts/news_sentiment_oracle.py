

from genlayer import gl, Address
import json


@gl.contract
class NewsSentimentOracle:
    api_key: str
    sentiments: dict
    owner: Address

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key
        self.sentiments = {}
        self.owner = gl.message.sender_address

    
    @gl.public.write
    def analyze_sentiment(self, topic: str) -> str:
        
        url = (
            f"https://newsdata.io/api/1/news"
            f"?apikey={self.api_key}"
            f"&q={topic}"
            f"&language=en"
            f"&size=5"
        )

        raw = gl.get_webpage(url, mode="text")

        result = gl.eq_principle_prompt_comparative(
            raw,
            task=f"""
            You are a financial and market sentiment analyst.
            Given these news articles about "{topic}", analyze
            the overall sentiment and return ONLY a valid JSON object:

            {{
              "topic": "{topic}",
              "sentiment": "<BULLISH | BEARISH | NEUTRAL>",
              "confidence": <integer 0-100>,
              "summary": "<2 sentence explanation of why>",
              "article_count": <number of articles analyzed>,
              "key_themes": ["<theme1>", "<theme2>", "<theme3>"]
            }}

            Scoring rules:
            - BULLISH: mostly positive news, growth, adoption, gains
            - BEARISH: mostly negative news, decline, fear, losses
            - NEUTRAL: mixed or no strong signal
            - confidence: how strongly the articles lean one way
            - Return raw JSON only, no markdown or extra text
            """
        )

        self.sentiments[topic] = result
        return result

    @gl.public.write
    def analyze_sentiment_by_category(
        self, topic: str, category: str
    ) -> str:
       
        url = (
            f"https://newsdata.io/api/1/news"
            f"?apikey={self.api_key}"
            f"&q={topic}"
            f"&category={category}"
            f"&language=en"
            f"&size=5"
        )

        raw = gl.get_webpage(url, mode="text")

        result = gl.eq_principle_prompt_comparative(
            raw,
            task=f"""
            You are a sentiment analyst specializing in {category} news.
            Given these {category} news articles about "{topic}",
            return ONLY a valid JSON object:

            {{
              "topic": "{topic}",
              "category": "{category}",
              "sentiment": "<BULLISH | BEARISH | NEUTRAL>",
              "confidence": <integer 0-100>,
              "summary": "<2 sentence explanation>",
              "article_count": <number of articles analyzed>,
              "key_themes": ["<theme1>", "<theme2>", "<theme3>"]
            }}

            Return raw JSON only, no markdown or extra text.
            """
        )

        key = f"{topic}_{category}"
        self.sentiments[key] = result
        return result

    @gl.public.write
    def compare_sentiments(self, topic_a: str, topic_b: str) -> str:
       
        url_a = (
            f"https://newsdata.io/api/1/news"
            f"?apikey={self.api_key}&q={topic_a}&language=en&size=3"
        )
        url_b = (
            f"https://newsdata.io/api/1/news"
            f"?apikey={self.api_key}&q={topic_b}&language=en&size=3"
        )

        raw_a = gl.get_webpage(url_a, mode="text")
        raw_b = gl.get_webpage(url_b, mode="text")

        combined = f"TOPIC A ({topic_a}):\n{raw_a}\n\nTOPIC B ({topic_b}):\n{raw_b}"

        result = gl.eq_principle_prompt_comparative(
            combined,
            task=f"""
            Compare the news sentiment for two topics and return
            ONLY a valid JSON object:

            {{
              "topic_a": {{
                "name": "{topic_a}",
                "sentiment": "<BULLISH | BEARISH | NEUTRAL>",
                "confidence": <0-100>,
                "summary": "<1 sentence>"
              }},
              "topic_b": {{
                "name": "{topic_b}",
                "sentiment": "<BULLISH | BEARISH | NEUTRAL>",
                "confidence": <0-100>,
                "summary": "<1 sentence>"
              }},
              "stronger_sentiment": "<{topic_a} | {topic_b} | equal>",
              "comparison_note": "<1 sentence comparing both>"
            }}

            Return raw JSON only, no markdown or extra text.
            """
        )

        self.sentiments[f"{topic_a}_vs_{topic_b}"] = result
        return result

    
    @gl.public.view
    def get_sentiment(self, topic: str) -> str:
     
        return self.sentiments.get(topic, "NOT_FOUND")

    @gl.public.view
    def get_all_sentiments(self) -> str:
        
        return json.dumps(self.sentiments)

    @gl.public.view
    def get_owner(self) -> str:
        return str(self.owner)


    @gl.public.write
    def update_api_key(self, new_key: str) -> None:
        """Owner-only: update the NewsData.io API key."""
        assert gl.message.sender_address == self.owner, "Not authorized"
        self.api_key = new_key