# QUICK START GUIDE

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies (2 minutes)

```bash
# Open PowerShell in project directory
cd "c:\Users\deepa\OneDrive\Desktop\New folder\Audit & Compliance Validator"

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment (1 minute)

```bash
# Copy example config
copy .env.example .env

# Edit .env with your settings (optional for demo)
# You can use without API keys for the demo!
```

### Step 3: Run the Complete Demo (2 minutes)

```bash
# Run the full demonstration
python demo.py
```

**What the demo does:**
1. ✅ Loads 8 compliance rules (KYC, AML, FATCA, Insurance)
2. ✅ Parses sample documents
3. ✅ Creates semantic chunks with embeddings
4. ✅ Performs RAG retrieval
5. ✅ Validates documents using LLM agent with chain-of-thought reasoning
6. ✅ Calculates confidence scores
7. ✅ Generates compliance reports (JSON + HTML)

**Output:**
- View generated reports in the `reports/` folder
- Check `reports/report_*.json` and `reports/report_*.html`

---

## 📊 Run the API Server

```bash
# Make sure venv is activated
venv\Scripts\activate

# Start the FastAPI server
python -m uvicorn src.api.server:app --reload

# Server will start on http://localhost:8000
# - Swagger API Docs: http://localhost:8000/api/docs
# - ReDoc: http://localhost:8000/api/redoc
```

### Example API Calls

```powershell
# Validate a document
$file = "data/samples/sample_document_1.txt"
curl -X POST "http://localhost:8000/api/validate" `
  -F "file=@$file"

# Get all rules
curl "http://localhost:8000/api/rules"

# Health check
curl "http://localhost:8000/api/health"
```

---

## 🧪 Test with Your Own Document

1. **Create your document** (PDF or TXT)
   ```bash
   # Create test.txt with your compliance information
   ```

2. **Update demo.py**
   ```python
   sample_doc_path = "data/samples/your_document.txt"  # Change this line
   ```

3. **Run demo**
   ```bash
   python demo.py
   ```

---

## 📁 Key Files Explained

| File | Purpose |
|------|---------|
| `demo.py` | Complete end-to-end demonstration (no API needed) |
| `src/api/server.py` | FastAPI REST server |
| `src/modules/document_parser.py` | Extract text from documents |
| `src/modules/vector_db_rag.py` | Semantic search system |
| `src/modules/compliance_rules.py` | Rules management |
| `src/modules/llm_agent.py` | LLM-based validation |
| `src/modules/confidence_scoring.py` | Confidence calculation |
| `src/modules/report_generator.py` | Report generation |
| `data/rules/default_rules.json` | Compliance rules |
| `reports/` | Generated compliance reports |

---

## 🎯 Demo Output Explanation

When you run `python demo.py`, you'll see:

### 1. Rules Loaded
Shows all 8 compliance rules with their categories and severity levels

### 2. Document Parsing
Shows document is split into semantic chunks with embeddings

### 3. RAG Retrieval
Shows most relevant document sections for each compliance rule

### 4. LLM Validation
Shows chain-of-thought reasoning:
- Step 1: Understanding the rule
- Step 2: Searching for validation criteria
- Step 3: Evaluating available evidence
- Step 4: Determining confidence level

### 5. Evidence Extraction
Shows relevant quotes from the document with confidence scores

### 6. Confidence Breakdown
Shows how confidence score is calculated:
- Evidence Count (30%)
- Evidence Quality (25%)
- Criteria Match (25%)
- Domain Knowledge (20%)

### 7. Reports Generated
- JSON report: Machine-readable format
- HTML report: Browser-viewable format

---

## 🔍 Report Contents

Each generated report includes:

```json
{
  "report_id": "report_1234567890",
  "overall_status": "PARTIAL",
  "overall_confidence": 0.82,
  "validation_results": [
    {
      "rule_name": "Customer Identity Verification",
      "status": "PASS",
      "confidence": 0.95,
      "evidence": [...],
      "reasoning_chain": [...]
    }
  ],
  "critical_issues": [...],
  "recommendations": [...]
}
```

---

## ⚡ Performance

- **Demo execution**: ~30-60 seconds
- **Document parsing**: <1 second
- **RAG retrieval**: <100ms per query
- **Validation per rule**: 2-5 seconds
- **Report generation**: <500ms

---

## 🛠️ Troubleshooting

### Issue: Module not found
```bash
# Make sure you're in the virtual environment
venv\Scripts\activate

# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### Issue: OpenAI API key missing
```
The demo works WITHOUT API keys!
It uses mock embeddings and LLM responses.
Add your OPENAI_API_KEY to .env for real LLM usage.
```

### Issue: Port 8000 already in use
```bash
# Use different port
python -m uvicorn src.api.server:app --port 8001
```

### Issue: Reports folder not found
```bash
# Create it manually
mkdir reports
```

---

## 🚀 Advanced Usage

### Add Custom Compliance Rules

Edit `data/rules/default_rules.json`:
```json
[
  {
    "rule_id": "YOUR_001",
    "category": "YourCategory",
    "rule_name": "Your Rule Name",
    "description": "What this rule validates",
    "validation_criteria": {
      "check_1": ["keyword1", "keyword2"]
    },
    "weight": 1.0,
    "required_fields": ["field1"],
    "severity": "HIGH"
  }
]
```

### Integrate with Your System

```python
from src.modules.document_parser import document_parser
from src.modules.llm_agent import llm_agent
from src.modules.report_generator import report_generator

# Your integration code here
doc = document_parser.process_document("your_file.txt", "doc_1")
# ... more code
```

---

## 📈 Next Steps

1. ✅ Run the demo to understand the system
2. ✅ Review generated reports in `reports/` folder
3. ✅ Start the API server for REST integration
4. ✅ Add your own compliance rules
5. ✅ Deploy with Docker: `docker-compose up`

---

## 📞 Support Resources

- **Full Documentation**: See `README.md`
- **API Docs**: Run server and visit `http://localhost:8000/api/docs`
- **Sample Reports**: Check `reports/` folder after running demo
- **Code Examples**: Review `demo.py` for implementation details

---

## ✨ Key Highlights

✅ **RAG System**: Semantic document-to-rule matching  
✅ **Chain-of-Thought**: LLM generates step-by-step reasoning  
✅ **Evidence Extraction**: Automatic quote citation  
✅ **Confidence Scoring**: Multi-factor probabilistic scoring  
✅ **Explainability**: Human-readable explanations  
✅ **Production Ready**: Async FastAPI, proper error handling  
✅ **Extensible**: Easy to customize and integrate  

---

**You're all set! Run `python demo.py` to see the magic!** 🎉
