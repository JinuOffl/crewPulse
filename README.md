# MarketPulse Crew 2: Customer Intelligence Crew (Real-Time Edition)

Build a real-time customer intelligence crew using CrewAI to spy on competitors' customers, producing Feature Gap & Pain Maps.

## 🚀 Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/innofusion/marketpulse.git
cd marketpulse-crew2
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```env
# Required: LLM Configuration
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL_NAME=llama3-8b-8192

# Fallback LLM (optional)
OPENROUTER_API_KEY=your_openrouter_key_here
OPENROUTER_MODEL=meta-llama/llama-3-8b-instruct

# Required: Search Tools
SERPER_API_KEY=your_serper_api_key_here

# Optional: Review API Keys (if using direct APIs)
G2_API_KEY=your_g2_api_key_here
TRUSTPILOT_API_KEY=your_trustpilot_key_here

# Optional: Proxy/Rate Limiting
HTTP_PROXY=http://proxy.example.com:8080
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_PERIOD=60
```

### 3. Run the Crew

```bash
# Basic run with competitor name
python -m marketpulse_crew2.main --competitor Samsung

# With prior crew data (Crew 1 output)
python -m marketpulse_crew2.main --competitor Samsung --prior-data crew1_output.json

# Verbose mode with debug logs
python -m marketpulse_crew2.main --competitor Samsung --verbose

# Specify output file
python -m marketpulse_crew2.main --competitor Samsung --output my_intel.json

# All options
python -m marketpulse_crew2.main --competitor Samsung --prior-data crew1.json --output intel.json --verbose
```

### 4. Output

The crew generates `customer_intel.json` with:

```json
{
  "competitor": "Samsung",
  "timestamp": "2026-01-03T12:00:00Z",
  "reviews_analyzed": 45,
  "sources": ["g2", "trustpilot", "play_store", "web_search"],
  "feature_gaps": {
    "Better AI Integration": {
      "frequency": 12,
      "user_quotes": [
        "Wish it had native AI features like competitors",
        "Missing ChatGPT integration"
      ],
      "sentiment": -0.3,
      "source": "G2"
    }
  },
  "pain_map": {
    "High Pricing": {
      "churn_signals": 7,
      "quotes": ["Too expensive compared to alternatives"],
      "sentiment": -0.8,
      "category": "cost",
      "sources": ["trustpilot", "g2"]
    }
  },
  "sentiment_analysis": {
    "overall_sentiment_score": 0.42,
    "love_signals": {
      "Build Quality": 15,
      "Design": 12
    },
    "hate_signals": {
      "High Price": 8,
      "Poor Support": 6
    },
    "neutral_count": 8
  },
  "churn_analysis": {
    "total_churn_signals": 18,
    "top_reasons": [
      "Switched to cheaper alternative",
      "Better features elsewhere",
      "Poor customer support"
    ],
    "estimated_churn_rate": "15-20%"
  },
  "competitive_positioning": {
    "main_competitors": ["Apple", "Google", "OnePlus"],
    "competitive_advantages": ["Build quality", "Design"],
    "competitive_weaknesses": ["Price", "Customer support"]
  },
  "merged_data": {
    "from_crew_1": {},
    "crew_2_additions": {}
  }
}
```

## 📋 Project Structure

```
marketpulse-crew2/
├── .gitignore
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── marketpulse_crew2/
│       ├── __init__.py
│       ├── main.py                 # CLI entry point
│       ├── crew.py                 # Crew definition with agents & tasks
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── review_fetcher.py   # Real-time review extraction
│       │   ├── sentiment_analyzer.py # VADER & LLM sentiment
│       │   ├── data_parser.py      # Parse reviews into structured data
│       │   └── merger.py           # Merge with prior crew data
│       └── config/
│           ├── agents.yaml         # Agent definitions
│           └── tasks.yaml          # Task definitions
├── tests/
│   ├── __init__.py
│   ├── test_crew.py
│   ├── test_tools.py
│   └── test_integration.py
└── outputs/
    └── customer_intel.json         # Generated output
```

## 🤖 Crew Architecture

### Agents

1. **Review Miner Agent**
   - Fetches 20+ real-time reviews from G2, Trustpilot, Play Store, web
   - Uses Serper + DuckDuckGo for live search
   - Extracts: review_text, rating, date, source

2. **Churn Detector Agent**
   - Analyzes reviews for "I left because..." signals
   - Categorizes churn reasons (cost, features, support, etc.)
   - Outputs: churn_quote, reason_category, confidence

3. **Feature Gap Miner Agent**
   - Mines user reviews for unmet needs
   - Identifies feature requests and "wish it had" signals
   - Outputs: feature, frequency, user_quotes, sentiment

4. **Sentiment Analyzer Agent**
   - Scores love/hate from real-time data
   - Uses VADER for quick sentiment + LLM for nuance
   - Outputs: overall_score (-1 to 1), love_signals, hate_signals

5. **Synthesizer Agent** (Implicit in crew)
   - Merges outputs into final JSON
   - Adds metadata (timestamp, sources, merge info)
   - Ensures mergeable format for Crew 3+

### Task Flow (Sequential)

```
Review Miner (fetch) → Churn Detector (analyze) → Feature Gap Miner (extract)
                                                        ↓
                                                  Sentiment Analyzer (score)
                                                        ↓
                                                   Synthesize → JSON output
```

## 🛠 Real-Time Data Sources

### Live APIs & Tools

| Source | Method | Coverage |
|--------|--------|----------|
| **G2** | Serper + Parsing | Enterprise SaaS reviews |
| **Trustpilot** | DuckDuckGo Search + RSS | Consumer products |
| **Play Store** | Serper (site search) | Mobile apps |
| **Web Search** | DuckDuckGo | General sentiment |

### Tool Details

**Review Fetcher** (`tools/review_fetcher.py`)
- `fetch_g2_reviews(competitor)` → Uses Serper to search "site:g2.com {competitor} reviews"
- `fetch_trustpilot_reviews(competitor)` → DuckDuckGo + RSS parsing
- `fetch_play_store_reviews(competitor)` → Serper for Play Store links
- `fetch_web_reviews(competitor)` → Broad web search for feedback
- Handles retries (tenacity), fallbacks, and graceful degradation

**Sentiment Analyzer** (`tools/sentiment_analyzer.py`)
- VADER for fast, lightweight sentiment scoring
- LLM-based nuance detection for feature mentions
- Returns: {sentiment_score, subjectivity, entities}

**Data Parser** (`tools/data_parser.py`)
- Extracts structured fields from raw review text
- Detects churn signals, feature mentions, sentiment keywords
- Returns: {review_text, rating, date, source, parsed_fields}

## 🔄 Mergeability

### Input: Prior Crew Data

```bash
python -m marketpulse_crew2.main --competitor Samsung --prior-data crew1_output.json
```

Crew 2 loads `crew1_output.json` (e.g., from Crew 1: Competitor Knowledge Graph) and appends customer intelligence to the `merged_data` section.

### Output: Mergeable Format

The output `customer_intel.json` includes a `merged_data` section:

```json
{
  "merged_data": {
    "from_crew_1": { ... },
    "crew_2_additions": { ... }
  }
}
```

This JSON can be passed to Crew 3 (Action & Strategy) as input for cross-crew insights.

### Chaining Example

```bash
# Crew 1: Competitor Knowledge Graph
python crew1/main.py --competitor Samsung → crew1_output.json

# Crew 2: Customer Intelligence (input from Crew 1)
python crew2/main.py --competitor Samsung --prior-data crew1_output.json → customer_intel.json

# Crew 3: Action & Strategy (input from Crew 2)
python crew3/main.py --prior-data customer_intel.json → strategy.json
```

## 📊 Real-Time Guarantees

- **No Mock Data**: All reviews fetched live from internet
- **Timestamp**: Every output includes `fetch_timestamp` in ISO 8601 format
- **Freshness**: Search queries include date filters (e.g., "last 30 days")
- **Retry Logic**: Tenacity retries with exponential backoff on API failures
- **Fallback Strategy**: If Serper fails, falls back to DuckDuckGo; if G2 unavailable, searches broader web
- **Error Logging**: All failures logged with context for debugging

### Internet Requirements

✅ **Required**: Active internet connection to fetch live reviews
✅ **API Keys**: GROQ_API_KEY, SERPER_API_KEY (or fallback to DuckDuckGo)
✅ **Rate Limiting**: Respects API rate limits with built-in delays

### Graceful Degradation

If a source is unavailable:
1. Log warning: "G2 API unavailable, falling back to web search"
2. Skip that source, continue with others
3. Include source availability in output: `"sources": ["g2", "trustpilot", "play_store"]`
4. Do NOT return mock data—either real or nothing

## 🔐 API Key Setup

### Free/Budget Options

1. **Groq API** (Free)
   - Sign up: https://console.groq.com
   - Get key, add to .env as `GROQ_API_KEY`

2. **Serper API** (Free tier: 100 queries/day)
   - Sign up: https://serper.dev
   - Get key, add to .env as `SERPER_API_KEY`

3. **DuckDuckGo** (Free, no key needed)
   - Integrated via langchain_community
   - No setup required

4. **OpenRouter** (Fallback, paid)
   - Sign up: https://openrouter.ai
   - Supports Llama 3 and other models

### Recommended Costs (Monthly)

- Groq: $0 (free tier sufficient)
- Serper: $0-20 (free tier + low usage)
- OpenRouter: $0-10 (optional fallback)
- **Total**: ~$10-20/month

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test
pytest tests/test_crew.py::test_crew_kickoff

# With coverage
pytest --cov=src/marketpulse_crew2

# Integration test (requires internet)
pytest tests/test_integration.py -v
```

### Test Examples

```python
# tests/test_crew.py
def test_crew_kickoff_samsung():
    inputs = {"competitor": "Samsung", "prior_data": {}}
    result = crew.kickoff(inputs=inputs)
    assert "customer_intel.json" in os.listdir("outputs")
    with open("outputs/customer_intel.json") as f:
        data = json.load(f)
    assert data["competitor"] == "Samsung"
    assert "feature_gaps" in data
    assert "pain_map" in data
```

## 🚨 Debugging

Enable verbose logging:

```bash
python -m marketpulse_crew2.main --competitor Samsung --verbose
```

This outputs:
- API calls made (URLs, payloads)
- Response times
- Parsing errors
- LLM prompts and responses
- Merge operations

Check `logs/crew2_debug.log` for detailed traces.

## 📈 Performance Notes

- **Review Fetching**: 10-30 seconds (depends on internet + API)
- **Churn Detection**: 5-15 seconds
- **Feature Gap Mining**: 10-20 seconds
- **Sentiment Analysis**: 5-10 seconds
- **Total Crew Time**: ~45-90 seconds (sequential process)
- **Output Size**: ~5-50 KB JSON (depends on review volume)

## 🛡 Error Handling

| Error | Handling |
|-------|----------|
| API Key missing | Exit with clear message on startup |
| Network timeout | Retry 3x with exponential backoff (tenacity) |
| Rate limit exceeded | Queue & delay, log warning |
| Empty results | Log warning, continue with other sources |
| Invalid JSON | Log error, skip malformed data |
| LLM token limit | Truncate review text, continue |

## 🤝 Contributing

1. Fork the repo
2. Create feature branch: `git checkout -b feature/your-feature`
3. Commit: `git commit -am 'Add feature'`
4. Push: `git push origin feature/your-feature`
5. Create Pull Request

## 📝 License

MIT License - see LICENSE file for details

## 🔗 Resources

- [CrewAI Docs](https://docs.crewai.com)
- [Groq API Docs](https://console.groq.com/docs)
- [Serper API Docs](https://serper.dev/docs)
- [LangChain Community](https://python.langchain.com/docs/integrations/tools)
- [MarketPulse Project](https://github.com/innofusion/marketpulse)

---

**Built for Samsung PRISM Hackathon | InnoFusion Team**
