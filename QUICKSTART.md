# DEPLOYMENT & QUICK REFERENCE
# MarketPulse Crew 2 - Quick Start Cheat Sheet

## ⚡ 30-Second Quick Start

```bash
# 1. Clone & enter
git clone https://github.com/innofusion/marketpulse.git && cd marketpulse-crew2

# 2. Setup
python -m venv venv && source venv/bin/activate && pip install -e .

# 3. Configure
cp .env.example .env
# Edit .env with GROQ_API_KEY and SERPER_API_KEY

# 4. Run
python -m marketpulse_crew2.main --competitor Samsung

# 5. Results
cat outputs/customer_intel.json | python -m json.tool
```

---

## 🎯 Common Commands

### Run Crew

```bash
# Basic
python -m marketpulse_crew2.main --competitor Samsung

# With all options
python -m marketpulse_crew2.main \
  --competitor Samsung \
  --prior-data crew1.json \
  --output intel.json \
  --verbose \
  --timeout 600

# Shorthand (if installed)
mp-crew2 --competitor Apple
```

### Testing

```bash
# All tests
pytest -v

# Unit only (fast, no internet)
pytest tests/test_tools.py -v

# Integration (requires API keys)
pytest tests/test_integration.py -v

# Specific test
pytest tests/test_tools.py::TestSentimentAnalyzer -v

# With coverage
pytest --cov=src/marketpulse_crew2
```

### Debugging

```bash
# Verbose logs
python -m marketpulse_crew2.main --competitor Samsung --verbose

# Check logs
tail -f logs/crew2_debug.log

# Test API keys
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(f'Groq: {bool(os.getenv(\"GROQ_API_KEY\"))}'); print(f'Serper: {bool(os.getenv(\"SERPER_API_KEY\"))}')"

# Validate JSON output
python -m json.tool outputs/customer_intel.json
```

---

## 📁 File Structure Reference

```
marketpulse-crew2/
├── src/
│   └── marketpulse_crew2/
│       ├── main.py              # Entry point
│       ├── crew.py              # Crew definition
│       ├── __init__.py
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── review_fetcher.py  # Fetch reviews
│       │   ├── sentiment_analyzer.py  # Sentiment
│       │   ├── data_parser.py    # Parse data
│       │   └── merger.py         # Merge outputs
│       └── config/
│           ├── agents.yaml       # Agent definitions
│           └── tasks.yaml        # Task definitions
├── tests/
│   ├── test_tools.py
│   ├── test_crew.py
│   └── test_integration.py
├── outputs/
│   └── customer_intel.json       # Generated output
├── logs/
│   └── crew2_debug.log          # Debug logs
├── pyproject.toml               # Dependencies
├── .env                         # API keys (LOCAL)
├── .env.example                 # Example config
├── .gitignore
├── README.md                    # Full docs
├── SETUP.md                     # Installation guide
└── QUICKSTART.md                # This file
```

---

## 🔑 API Keys Cheat Sheet

### Get Groq API Key

```
1. Go: https://console.groq.com
2. Sign up (free)
3. Click "API Keys"
4. Copy key starting with "gsk_"
5. Paste in .env: GROQ_API_KEY=gsk_xxxxx
```

### Get Serper API Key

```
1. Go: https://serper.dev
2. Sign up (free, 100 queries/day)
3. Dashboard → API Key
4. Copy key
5. Paste in .env: SERPER_API_KEY=xxxxx
```

### Test Keys Work

```bash
python -c "
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()
groq = ChatGroq(model_name='llama3-8b-8192')
msg = groq.invoke('Hi')
print('✅ Groq works')
"

# Test Serper (if have key)
curl -H 'X-API-KEY: YOUR_SERPER_KEY' \
     -X POST 'https://google.serper.dev/search' \
     -d '{"q": "test"}'
```

---

## 🚨 Common Errors & Fixes

| Error | Fix |
|-------|-----|
| `ModuleNotFoundError: crewai` | `pip install -e .` |
| `GROQ_API_KEY not found` | Set in .env and reload shell |
| `Timeout` | Use `--timeout 600` and retry |
| `Rate limit exceeded (Serper)` | Wait 24h or upgrade plan |
| `No reviews found` | Check competitor name, is OK |
| `Invalid JSON output` | Rerun crew, check logs |
| `ImportError: vaderSentiment` | `pip install vaderSentiment` |

---

## 📊 Output Format Quick Ref

```json
{
  "competitor": "Samsung",
  "timestamp": "2026-01-03T12:00:00Z",
  "reviews_analyzed": 47,
  "sources": ["g2", "trustpilot", "play_store", "web_search"],
  "feature_gaps": {
    "Feature Name": {
      "frequency": 12,
      "user_quotes": ["..."],
      "sentiment": -0.3
    }
  },
  "pain_map": {
    "Pain Point": {
      "churn_signals": 8,
      "quotes": ["..."],
      "sentiment": -0.85,
      "category": "cost"
    }
  },
  "sentiment_analysis": {
    "overall_sentiment_score": 0.42,
    "distribution": {"positive": 0.53, "neutral": 0.23, "negative": 0.24}
  },
  "churn_analysis": {
    "total_churn_signals": 18,
    "top_reasons": ["..."]
  },
  "merged_data": {
    "from_crew_1": {...},
    "crew_2_additions": {...}
  }
}
```

---

## 🔄 Crew Chaining

### Crew 1 → Crew 2 → Crew 3

```bash
# Step 1: Run Crew 1 (Competitor Knowledge Graph)
python crew1/main.py --competitor Samsung
# Output: crew1_output.json

# Step 2: Run Crew 2 (Customer Intelligence) - uses Crew 1 output
python -m marketpulse_crew2.main \
  --competitor Samsung \
  --prior-data crew1_output.json
# Output: customer_intel.json

# Step 3: Run Crew 3 (Action & Strategy) - uses Crew 2 output
python crew3/main.py --prior-data customer_intel.json
# Output: strategy.json
```

---

## ⚡ Performance Guide

| Task | Time | Notes |
|------|------|-------|
| Fetch reviews | 10-30s | Depends on internet + API |
| Churn detection | 5-15s | Quick pattern matching |
| Feature gap mining | 10-20s | LLM analysis |
| Sentiment analysis | 5-10s | VADER + LLM |
| Total crew | 45-90s | Sequential process |

### Optimize Speed

```bash
# Parallel execution (if Crew 3 supports it)
# Currently sequential, but can be parallelized in future

# Increase timeout for slow networks
python -m marketpulse_crew2.main --competitor Samsung --timeout 600

# Reduce review count (edit config)
# MAX_REVIEWS_PER_SOURCE=10  # default: 20
```

---

## 🔍 Data Validation

### Verify Real-Time Data

1. **Check timestamps**
   ```bash
   jq '.timestamp' outputs/customer_intel.json
   # Should be recent (within last 5 min)
   ```

2. **Check sources**
   ```bash
   jq '.sources' outputs/customer_intel.json
   # Should include g2, trustpilot, play_store, web_search
   ```

3. **Check quotes are real**
   ```bash
   jq '.feature_gaps | .[].user_quotes' outputs/customer_intel.json
   # Should be actual user quotes from reviews (not LLM generated)
   ```

4. **Review count reasonable**
   ```bash
   jq '.reviews_analyzed' outputs/customer_intel.json
   # Should be 20-60+ (depends on competitor)
   ```

---

## 📈 Monitoring & Analytics

### Track Crew Performance

```bash
# Count API calls made
grep -c "Request to" logs/crew2_debug.log

# Time each stage
grep "task\|agent" logs/crew2_debug.log | head -20

# Check for errors
grep -i "error\|failed\|exception" logs/crew2_debug.log

# Monitor API usage (Serper)
# Go: https://dashboard.serper.dev/usage
```

### Export Analytics

```bash
# Extract key metrics to CSV
python -c "
import json
data = json.load(open('outputs/customer_intel.json'))
print(f'Competitor,Reviews,Sentiment,Churn Signals')
print(f'{data[\"competitor\"]},{data[\"reviews_analyzed\"]},{data[\"sentiment_analysis\"][\"overall_sentiment_score\"]},{data[\"churn_analysis\"][\"total_churn_signals\"]}')"
```

---

## 🐳 Docker Deployment (Optional)

```dockerfile
# Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e .
CMD ["python", "-m", "marketpulse_crew2.main", "--competitor", "Samsung"]
```

```bash
# Build
docker build -t marketpulse-crew2 .

# Run
docker run -e GROQ_API_KEY=YOUR_KEY -e SERPER_API_KEY=YOUR_KEY marketpulse-crew2
```

---

## 📚 Additional Resources

- **Full Docs**: `README.md`
- **Installation**: `SETUP.md`
- **API Reference**: Code docstrings in `src/`
- **CrewAI Docs**: https://docs.crewai.com
- **Groq Docs**: https://console.groq.com/docs
- **Serper Docs**: https://serper.dev/docs

---

## ✅ Pre-Flight Checklist

Before running in production:

- [ ] Virtual environment activated
- [ ] API keys in .env (not in code)
- [ ] `pip install -e .` ran successfully
- [ ] Tests pass: `pytest tests/test_tools.py`
- [ ] Test run works: `python -m marketpulse_crew2.main --competitor Apple`
- [ ] Output is valid JSON
- [ ] Logs show no errors
- [ ] Internet connection stable
- [ ] API quotas available (Serper: 100/day free)
- [ ] `outputs/` directory writable

---

**MarketPulse Crew 2** | Samsung PRISM Hackathon | InnoFusion Team
