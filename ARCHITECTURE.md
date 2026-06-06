# TECHNICAL ARCHITECTURE & DESIGN DOCUMENT

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           USER INPUT LAYER                                  │
│  CLI (demo.py) | REST API | Direct SDK Usage                               │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────────────┐
│                        DOCUMENT PROCESSING                                   │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ DocumentParser: PDF/TXT Extraction → Text Chunking (500 tokens)     │   │
│  │ - PyPDF2 for PDF text extraction                                   │   │
│  │ - Smart chunking with overlap (100 tokens)                         │   │
│  │ - Metadata preservation (filename, size, upload time)              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────────────┐
│                        EMBEDDING & INDEXING                                  │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ EmbeddingGenerator: Text → Dense Vectors (384-dim)                 │   │
│  │ - OpenAI text-embedding-3-large                                    │   │
│  │ - Fallback to mock embeddings (demo mode)                          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ VectorDB: In-Memory or Pinecone                                    │   │
│  │ - Stores: {id, embedding, content, metadata}                      │   │
│  │ - Supports cosine similarity search                                │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────────────┐
│                          RAG SYSTEM                                          │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ RAGRetriever: Context Assembly                                      │   │
│  │ - retrieve_relevant_chunks(query) → Top-K similar document chunks  │   │
│  │ - retrieve_relevant_rules(query) → Top-K similar compliance rules  │   │
│  │ - Cosine similarity scoring                                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────────────┐
│                       COMPLIANCE RULES ENGINE                                │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ ComplianceRulesEngine: Rule Management                              │   │
│  │ - Load rules from JSON files                                       │   │
│  │ - 8 default rules (KYC, AML, FATCA, Insurance, Documentation)     │   │
│  │ - By category retrieval                                           │   │
│  │ - Validation criteria checking                                    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────────────┐
│                         LLM AGENT LAYER                                      │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ LLMAgent: Intelligent Validation with Chain-of-Thought             │   │
│  │                                                                     │   │
│  │ INPUT:                                                             │   │
│  │  • Document text (full)                                           │   │
│  │  • Compliance rule (with criteria)                                │   │
│  │  • Retrieved chunks (context from RAG)                            │   │
│  │                                                                     │   │
│  │ PROCESS:                                                           │   │
│  │  1. Prepare context from retrieved chunks                         │   │
│  │  2. Generate reasoning chain (step-by-step)                       │   │
│  │  3. Extract evidence with citations                               │   │
│  │  4. Determine status (PASS/FAIL/PARTIAL)                          │   │
│  │  5. Identify missing items                                        │   │
│  │  6. Generate improvement suggestions                              │   │
│  │                                                                     │   │
│  │ OUTPUT: ValidationResult                                          │   │
│  │  • status, confidence, evidence[]                                │   │
│  │  • reasoning_chain[], risk_level                                 │   │
│  │  • missing_items[], suggestions[]                                │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────────────┐
│                    CONFIDENCE & EXPLAINABILITY                               │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ ConfidenceScorer: Multi-factor Scoring                              │   │
│  │                                                                     │   │
│  │ Formula:                                                           │   │
│  │ Confidence = (EC×0.3) + (EQ×0.25) + (CM×0.25) + (DK×0.2)         │   │
│  │ Where:                                                            │   │
│  │  EC = Evidence Count (max 3)                                      │   │
│  │  EQ = Evidence Quality (avg confidence)                           │   │
│  │  CM = Criteria Match (status score)                              │   │
│  │  DK = Domain Knowledge (risk assessment)                         │   │
│  │                                                                     │   │
│  │ Components breakdown:                                             │   │
│  │  - evidence_count: 0.3 weight                                    │   │
│  │  - evidence_quality: 0.25 weight                                 │   │
│  │  - criteria_match: 0.25 weight                                   │   │
│  │  - domain_knowledge: 0.2 weight                                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ ExplainabilityEngine: Human-Readable Explanations                   │   │
│  │  • Summary statement (plain English)                              │   │
│  │  • Decision factors (what drove the decision)                     │   │
│  │  • Uncertainty factors (what causes doubt)                        │   │
│  │  • Evidence with citations                                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────────────┐
│                      REPORT GENERATION                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ ReportGenerator: Multi-format Export                                │   │
│  │                                                                     │   │
│  │ INPUT: List of ValidationResults                                  │   │
│  │                                                                     │   │
│  │ PROCESSING:                                                        │   │
│  │  1. Calculate overall status (PASS/FAIL/PARTIAL)                 │   │
│  │  2. Calculate weighted overall confidence                         │   │
│  │  3. Summarize risks by level (Critical/High/Med/Low)              │   │
│  │  4. Extract critical issues                                       │   │
│  │  5. Generate recommendations                                      │   │
│  │  6. Create audit trail                                            │   │
│  │                                                                     │   │
│  │ OUTPUT FORMATS:                                                    │   │
│  │  • JSON: Machine-readable (reports/*.json)                        │   │
│  │  • HTML: Browser-viewable (reports/*.html)                        │   │
│  │  • PDF: Print-friendly (optional)                                 │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────────────┐
│                      API & OUTPUT LAYER                                      │
│  FastAPI Server | REST Endpoints | Report Files                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

```
Document Upload
      │
      ▼
┌─────────────────────┐
│  Document Parser    │  Extract text, create chunks
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Embedding Generator │  Create vector embeddings
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│    Vector DB        │  Store chunks with embeddings
└────────┬────────────┘
         │
         ├─────────────────────┐
         │                     │
         ▼                     ▼
   RAG Retriever         Rules Engine
      │                      │
      │ (retrieve chunks)    │ (retrieve rules)
      │                      │
      └──────────┬───────────┘
                 │
                 ▼
          ┌────────────────┐
          │   LLM Agent    │  Validate with reasoning
          └────────┬───────┘
                   │
                   ▼
         ┌──────────────────────┐
         │ Confidence Scorer    │  Calculate confidence
         └────────┬─────────────┘
                  │
                  ▼
         ┌──────────────────────┐
         │ Explainability Engine│  Generate explanations
         └────────┬─────────────┘
                  │
                  ▼
         ┌──────────────────────┐
         │ Report Generator     │  Create reports
         └────────┬─────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
    ▼             ▼             ▼
  JSON         HTML           PDF
```

---

## Data Models (Pydantic)

```python
# Core validation result
ValidationResult {
    rule_id: str
    rule_name: str
    status: PASS | FAIL | PARTIAL | SKIPPED
    confidence: 0.0-1.0
    evidence: Evidence[]
    reasoning_chain: str[]
    risk_level: CRITICAL | HIGH | MEDIUM | LOW
    missing_items: str[]
    suggestions: str[]
    timestamp: datetime
}

# Evidence piece with citation
Evidence {
    quote: str              # Exact text from document
    relevance_score: 0-1    # Semantic relevance
    location: str           # Where in document
    confidence: 0-1         # Belief score
}

# Compliance report
ComplianceReport {
    report_id: str
    document_id: str
    document_name: str
    overall_status: PASS | FAIL | PARTIAL
    overall_confidence: 0-1
    risk_summary: {Risk→count}
    critical_issues: str[]
    recommendations: str[]
    validation_results: ValidationResult[]
    audit_trail: AuditLog[]
}
```

---

## Validation Workflow

```
For each rule in rules:
    1. Query ← rule.description
    2. RelevantChunks ← RAG.retrieve(query, top_k=5)
    3. Context ← prepare_context(RelevantChunks, rule)
    
    4. ReasoningChain ← LLM.generate_reasoning(Context, rule)
    5. Evidence ← LLM.extract_evidence(Context, RelevantChunks, rule)
    6. Status, Confidence ← determine_from(Evidence, ReasoningChain)
    
    7. MissingItems ← identify_missing(Context, rule.required_fields)
    8. Suggestions ← generate_suggestions(Status, MissingItems)
    
    9. Result ← ValidationResult(...)
    
Overall_Status ← aggregate_statuses(Results[])
Overall_Confidence ← weighted_average(Results[])
```

---

## Confidence Calculation Algorithm

```
Input: ValidationResult with evidence[]

1. EVIDENCE COUNT SCORE
   EC_score = min(evidence.count() / 3, 1.0)  # Max 3 pieces
   EC_weight = 0.30
   
2. EVIDENCE QUALITY SCORE
   EQ_score = avg(evidence[].confidence)
   EQ_weight = 0.25
   
3. CRITERIA MATCH SCORE
   if status == PASS: CM_score = 1.0
   elif status == PARTIAL: CM_score = 0.5
   elif status == FAIL: CM_score = 0.1
   else: CM_score = 0.0
   CM_weight = 0.25
   
4. DOMAIN KNOWLEDGE SCORE
   risk_level_scores = {
       CRITICAL: 0.1,
       HIGH: 0.4,
       MEDIUM: 0.7,
       LOW: 0.9,
       INFO: 0.95
   }
   DK_score = risk_level_scores[result.risk_level]
   DK_weight = 0.20
   
5. FINAL CONFIDENCE
   confidence = (EC_score × EC_weight) +
                (EQ_score × EQ_weight) +
                (CM_score × CM_weight) +
                (DK_score × DK_weight)
```

---

## Rule Evaluation Logic

```
Rule: {
    rule_id: string
    description: string
    validation_criteria: {
        criterion_name: [keywords...]
    }
    required_fields: [field_names...]
    weight: 0.1-1.0
    severity: CRITICAL | HIGH | MEDIUM | LOW
}

Validation Process:
1. Check each criterion in validation_criteria
   For each keyword in criterion:
       if keyword in document_text:
           criteria_met += 1

2. Check required fields
   For each required_field:
       if required_field not in context:
           missing_items.append(required_field)

3. Determine status
   if missing_items.count > 0:
       status = PARTIAL or FAIL
   elif all_criteria_met:
       status = PASS
   else:
       status = PARTIAL

4. Confidence = (criteria_met / total_criteria) × (1 - missing_items.count)
```

---

## API Architecture

```
FastAPI Application
│
├── Routes
│   ├── GET /                           → Health check
│   ├── GET /api/health                 → Status
│   ├── GET /api/rules                  → List rules
│   ├── POST /api/validate               → Validate document
│   ├── GET /api/reports/{id}           → Get report
│   ├── GET /api/documents/{id}         → Get document details
│   └── GET /api/reports/{id}/json      → Download JSON
│
├── Middleware
│   └── CORS                            → Cross-origin support
│
├── Error Handling
│   ├── HTTPException (400, 404, 500)
│   └── Logging
│
├── Background Tasks
│   └── (Optional) Async validation
│
└── Data Stores
    ├── validation_results_store        → In-memory cache
    ├── documents_store                 → Processed documents
    └── rag_retriever                   → Indexed documents/rules
```

---

## Performance Characteristics

### Time Complexity
- Document parsing: O(n) where n = file size
- Embedding generation: O(m) where m = number of chunks
- RAG retrieval: O(k log n) where k = top_k, n = total embeddings
- LLM validation: O(1) constant LLM call per rule
- Report generation: O(r) where r = number of results

### Space Complexity
- Document storage: O(n) for full text + chunks
- Embeddings: O(m × d) where m = chunks, d = embedding dimension (384)
- Vector DB: O(m × d)
- Cache: O(r) for results

### Scalability
- Single machine: ~1000 documents
- Distributed: Use Pinecone + PostgreSQL
- Concurrent: FastAPI async handles 100+ concurrent requests

---

## Error Handling Strategy

```
Layer                   Error Type              Handling
────────────────────────────────────────────────────────
File Upload             File not found          400 Bad Request
                        Invalid type            422 Unprocessable
                        Too large               413 Payload Too Large
                        
Document Parsing        PDF corrupt             500 Internal Error
                        Invalid encoding        400 Bad Request
                        
Embedding               API rate limit          429 Too Many Requests
                        API error               503 Service Unavailable
                        
Validation              Rule not found          404 Not Found
                        Invalid rule            422 Unprocessable
                        
Report                  Failed generation       500 Internal Error
```

---

## Testing Strategy

```
Unit Tests
├── DocumentParser
│   ├── PDF extraction
│   ├── Text chunking
│   └── Metadata handling
│
├── RAG System
│   ├── Embedding generation
│   ├── Vector DB operations
│   └── Similarity search
│
├── Rules Engine
│   ├── Rule loading
│   ├── Rule filtering
│   └── Validation logic
│
└── Confidence Scorer
    ├── Score calculation
    └── Component breakdown

Integration Tests
├── End-to-end validation
├── Report generation
└── API endpoints

Performance Tests
├── Document parsing speed
├── RAG retrieval latency
└── Concurrent request handling
```

---

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Docker Container                           │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  FastAPI Application (Uvicorn)                  │  │
│  │  - Port 8000                                    │  │
│  │  - 4 workers (gunicorn production)              │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Vector DB Connection (Pinecone/Local)          │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  PostgreSQL Connection (optional)               │  │
│  └─────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
         │                          │
         ▼                          ▼
   ┌──────────────┐         ┌──────────────┐
   │  Vector DB   │         │ PostgreSQL   │
   │  (Pinecone)  │         │   DB         │
   └──────────────┘         └──────────────┘
```

---

## Security Considerations

1. **Input Validation**: Pydantic models validate all inputs
2. **File Upload**: Size limits enforced (MAX_FILE_SIZE_MB)
3. **API Authentication**: Can be added with FastAPI security
4. **Data Privacy**: No PII logging (configurable)
5. **Audit Trail**: All operations logged
6. **Environment Variables**: Sensitive keys in .env

---

## Extensibility Points

1. **Add New Rules**: JSON files in data/rules/
2. **Custom Validators**: Extend ComplianceRulesEngine
3. **New LLM Models**: Replace in LLMAgent
4. **Vector DB Providers**: Implement VectorDatabaseBase
5. **Report Formats**: Add methods to ReportGenerator
6. **Authentication**: Add FastAPI security dependencies

---

## Future Enhancements

- [ ] Real-time streaming validation
- [ ] Multi-language support
- [ ] Fine-tuned LLM models
- [ ] Advanced ML-based confidence
- [ ] User feedback loop
- [ ] API authentication & rate limiting
- [ ] Dashboard UI
- [ ] Workflow automation
- [ ] Integration with compliance platforms
- [ ] Performance monitoring & analytics
