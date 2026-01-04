# INSTALLATION & SETUP GUIDE
# MarketPulse Crew 2: Customer Intelligence Crew (Real-Time Edition)

## 🚀 Step-by-Step Installation

### Prerequisites
- Python 3.10+ installed
- Git installed
- Internet connection (for live API calls)
- API keys (see section below)

### 1. Clone Repository

```bash
git clone https://github.com/innofusion/marketpulse.git
cd marketpulse-crew2
```

### 2. Create Virtual Environment

```bash
# macOS/Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install in development mode with all dependencies
pip install -e .

# Or upgrade existing packages
pip install -e . --upgrade

# (Optional) Install development dependencies for testing
pip install -e ".[dev]"
```

### 4. Get API Keys (Free Options)

#### A. Groq API (Required - FREE)
1. Visit: https://console.groq.com
2. Sign up with email
3. Create API key
4. Copy key to clipboard

#### B. Serper API (Required - FREE tier available)
1. Visit: https://serper.dev
2. Sign up for free account
3. Get API key (free: 100 queries/day, sufficient for testing)

#### C. (Optional) OpenRouter API (Fallback LLM)
1. Visit: https://openrouter.ai
2. Sign up
3. Get API key (only needed if Groq fails)

### 5. Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit .env with your API keys
nano .env  # macOS/Linux
# OR
notepad .env  # Windows
```

Fill in your keys:

```env
# Required - Groq
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx

# Required - Serper
SERPER_API_KEY=xxxxxxxxxxxxxxxxxxxxx

# Optional - Fallback
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxxxxxxxxxx
```

### 6. Verify Installation

```bash
# Test imports
python -c "from marketpulse_crew2.crew import MarketPulseCrew2; print('✅ Installation OK')"

# Test command-line
python -m marketpulse_crew2.main --help
```

---

## 📋 Configuration Details

### .env File Fields

```env
# ===== REQUIRED =====

# Groq API (Free)
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx
GROQ_MODEL_NAME=llama3-8b-8192

# Serper API (Free tier: 100 queries/day)
SERPER_API_KEY=xxxxxxxxxxxxxxxxxxxxx

# ===== OPTIONAL =====

# Fallback LLM
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxxxxxxxxxx
OPENROUTER_MODEL=meta-llama/llama-3-8b-instruct

# Direct API Keys (if you have them)
G2_API_KEY=your_key
TRUSTPILOT_API_KEY=your_key

# Network Settings
HTTP_PROXY=http://proxy.example.com:8080
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_PERIOD=60

# Crew Settings
CREW_VERBOSE=true
CREW_LOG_LEVEL=INFO
MAX_REVIEWS_PER_SOURCE=20
```

### API Key Budget Estimates (Monthly)

| Service | Free Tier | Cost |
|---------|-----------|------|
| Groq | Unlimited* | $0 |
| Serper | 100 queries/day | $0-20 |
| DuckDuckGo | Unlimited | $0 |
| **Total** | **~100 queries/day** | **~$10/mo** |

*Groq free tier is sufficient for most use cases

---

## ▶️ Running the Crew

### Basic Run (Simplest)

```bash
python -m marketpulse_crew2.main --competitor Samsung
```

This will:
1. Fetch 20+ real reviews from G2, Trustpilot, Play Store, web
2. Analyze churn signals
3. Extract feature gaps
4. Calculate sentiment
5. Output `outputs/customer_intel.json`

Expected time: 45-90 seconds

### Advanced Runs

```bash
# With prior crew data (Crew 1 output)
python -m marketpulse_crew2.main \
  --competitor Samsung \
  --prior-data crew1_output.json

# Verbose mode (see all LLM calls)
python -m marketpulse_crew2.main \
  --competitor Samsung \
  --verbose

# Custom output file
python -m marketpulse_crew2.main \
  --competitor Apple \
  --output my_intelligence.json

# All options combined
python -m marketpulse_crew2.main \
  --competitor Google \
  --prior-data crew1.json \
  --output intelligence.json \
  --verbose \
  --timeout 600
```

### Help

```bash
python -m marketpulse_crew2.main --help
```

---

## 🔍 Verifying Real-Time Data

The crew **ONLY uses real data**—no mocks. Verify this:

1. Check `logs/crew2_debug.log` for API calls:
   ```
   2026-01-03 12:34:56 - INFO - Fetching G2 reviews for Samsung...
   2026-01-03 12:34:56 - INFO - Request to https://google.serper.dev/search
   2026-01-03 12:34:57 - INFO - Fetched 12 G2 reviews
   ```

2. Each review has a timestamp showing when it was fetched

3. Output includes `data_freshness` field proving real-time fetch

4. Review quotes are verbatim from actual reviews

---

## 🧪 Testing

### Run All Tests

```bash
pytest
```

### Run Specific Tests

```bash
# Unit tests only (no internet needed)
pytest tests/test_tools.py -v

# Integration test (requires internet + API keys)
pytest tests/test_integration.py -v

# Specific test
pytest tests/test_tools.py::TestSentimentAnalyzer::test_analyze_sentiment_positive -v
```

### With Coverage Report

```bash
pytest --cov=src/marketpulse_crew2 --cov-report=html
# Open htmlcov/index.html in browser
```

---

## 🔧 Troubleshooting

### Issue: "GROQ_API_KEY not found"

```
❌ Error: GROQ_API_KEY not found
```

**Solution:**
1. Check `.env` file exists: `ls .env`
2. Verify key is set: `grep GROQ_API_KEY .env`
3. Reload env: `source venv/bin/activate` (macOS/Linux) or `venv\Scripts\activate` (Windows)

### Issue: "ModuleNotFoundError: No module named 'crewai'"

```
❌ ModuleNotFoundError: No module named 'crewai'
```

**Solution:**
```bash
pip install -e .
# OR
pip install crewai crewai-tools langchain-groq langchain-community
```

### Issue: "Timeout during fetch"

```
⚠️ Request failed for https://google.serper.dev/search: timeout
```

**Solution:**
1. Check internet connection
2. Increase timeout: `--timeout 600`
3. Try running again (retries are automatic)
4. Check if Serper API is down: https://status.serper.dev

### Issue: "Rate limit exceeded"

```
⚠️ Serper API rate limit exceeded (100 queries/day)
```

**Solution:**
1. Wait 24 hours for Serper quota reset, OR
2. Upgrade Serper plan: https://serper.dev/pricing, OR
3. Use DuckDuckGo fallback (automatic)

### Issue: "No reviews found"

```
⚠️ Fetched 0 G2 reviews for [competitor]
```

**Solution:**
1. Verify competitor name is correct (e.g., "Samsung" not "samsung")
2. Check if competitor exists on G2.com
3. Crew will fall back to web search
4. This is not an error—continues gracefully

### Issue: "JSON output invalid"

```
❌ Error: Invalid JSON in outputs/customer_intel.json
```

**Solution:**
1. Check if crew completed: `grep "Crew execution completed" logs/crew2_debug.log`
2. Look for errors: `tail -20 logs/crew2_debug.log`
3. Delete corrupted output and rerun: `rm outputs/customer_intel.json`
4. Run with verbose: `--verbose`

---

## 📊 Output Structure

See `example_output.json` for full structure.

Key sections:
- `feature_gaps`: What users want (missing features)
- `pain_map`: What users complain about (churn reasons)
- `sentiment_analysis`: Overall sentiment scores
- `churn_analysis`: Churn signals and categories
- `merged_data`: Data merged with Crew 1 output

---

## 🔄 Merging with Other Crews

### Crew 1 → Crew 2 (Input)

```bash
# Crew 1 produces: crew1_output.json
python crew1/main.py --competitor Samsung → crew1_output.json

# Crew 2 accepts it as input
python -m marketpulse_crew2.main \
  --competitor Samsung \
  --prior-data crew1_output.json
```

### Crew 2 → Crew 3 (Output)

```bash
# Crew 2 produces: customer_intel.json
# Crew 3 accepts it
python crew3/main.py --prior-data customer_intel.json
```

---

## 📈 Performance Monitoring

### Check Crew Logs

```bash
tail -f logs/crew2_debug.log
```

### Monitor Performance

```bash
# Time the crew
time python -m marketpulse_crew2.main --competitor Samsung

# Typical times:
# Review fetching: 10-30 seconds
# Analysis: 15-40 seconds
# Total: 45-90 seconds
```

### Check Output Size

```bash
wc -c outputs/customer_intel.json  # Bytes
ls -lh outputs/customer_intel.json  # Human-readable
```

---

## 📚 Key Files

| File | Purpose |
|------|---------|
| `src/marketpulse_crew2/main.py` | CLI entry point |
| `src/marketpulse_crew2/crew.py` | Crew definition |
| `src/marketpulse_crew2/tools/` | Tool implementations |
| `src/marketpulse_crew2/config/` | YAML configs |
| `tests/` | Test suite |
| `.env` | API keys (LOCAL ONLY) |
| `pyproject.toml` | Dependencies |

---

## 🤝 Contributing

```bash
# Create feature branch
git checkout -b feature/your-feature

# Install dev tools
pip install -e ".[dev]"

# Run tests before commit
pytest

# Format code
black src/
flake8 src/

# Commit
git commit -am "Add feature"
git push origin feature/your-feature
```

---

## 📞 Support

- **Docs**: See `README.md`
- **Issues**: https://github.com/innofusion/marketpulse/issues
- **CrewAI Docs**: https://docs.crewai.com
- **Groq API**: https://console.groq.com/docs

---

## ✅ Verification Checklist

After installation, verify:

- [ ] Python 3.10+ installed: `python --version`
- [ ] Virtual env activated: `which python` shows venv path
- [ ] Packages installed: `pip list | grep crewai`
- [ ] .env file created with keys
- [ ] Keys verified: `python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('GROQ_API_KEY')[:10])"`
- [ ] CLI works: `python -m marketpulse_crew2.main --help`
- [ ] Test run successful: `python -m marketpulse_crew2.main --competitor Apple`
- [ ] Output file created: `ls outputs/customer_intel.json`
- [ ] JSON is valid: `python -c "import json; json.load(open('outputs/customer_intel.json'))"`

---

**Built for Samsung PRISM Hackathon | InnoFusion Team**
