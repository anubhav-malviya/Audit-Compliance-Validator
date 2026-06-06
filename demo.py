"""
Complete Demo Script for Compliance Validator
Demonstrates end-to-end document validation without API
"""
import sys
import json
import logging
from pathlib import Path
from datetime import datetime

# Handle UTF-8 encoding on Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.modules.document_parser import document_parser
from src.modules.vector_db_rag import rag_retriever, embedding_generator
from src.modules.compliance_rules import rules_engine, create_default_rules_files
from src.modules.llm_agent import llm_agent
from src.modules.confidence_scoring import confidence_scorer, explainability_engine
from src.modules.report_generator import report_generator

def print_section(title):
    """Print formatted section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)

def demo_1_setup_and_rules():
    """Demo 1: Setup and Load Compliance Rules"""
    print_section("DEMO 1: Setup & Compliance Rules")
    
    logger.info("Creating default rules...")
    create_default_rules_files()
    
    logger.info("Loading compliance rules...")
    rules = rules_engine.get_all_rules()
    
    print(f"\n[OK] Loaded {len(rules)} compliance rules")
    print("\nAvailable Rules:")
    for rule in rules:
        print(f"  • {rule.rule_id}: {rule.rule_name} ({rule.category})")
        print(f"    - Severity: {rule.severity.value}")
        print(f"    - Weight: {rule.weight}")
    
    # Index rules for RAG
    rules_data = [r.model_dump() for r in rules]
    rag_retriever.index_compliance_rules(rules_data)
    logger.info(f"Indexed {len(rules)} rules in RAG system")
    
    return rules

def demo_2_document_parsing(document_path):
    """Demo 2: Document Parsing"""
    print_section("DEMO 2: Document Parsing & Chunking")
    
    logger.info(f"Parsing document: {document_path}")
    document = document_parser.process_document(document_path, "doc_demo_001")
    
    print(f"\n[OK] Document Parsed Successfully")
    print(f"  - Filename: {document.filename}")
    print(f"  - File Type: {document.metadata.file_type}")
    print(f"  - File Size: {document.metadata.file_size_bytes} bytes")
    print(f"  - Number of Chunks: {len(document.chunks)}")
    print(f"  - Content Length: {len(document.content)} characters")
    
    print("\nDocument Preview (First 500 chars):")
    print("-" * 80)
    print(document.content[:500] + "...")
    print("-" * 80)
    
    return document

def demo_3_rag_indexing(document):
    """Demo 3: RAG System Indexing"""
    print_section("DEMO 3: RAG System - Document Indexing")
    
    logger.info("Indexing document in RAG system...")
    
    doc_data = {
        "id": document.document_id,
        "filename": document.filename,
        "chunks": [c.model_dump() for c in document.chunks]
    }
    rag_retriever.index_documents([doc_data])
    
    print(f"\n[OK] Document Indexed Successfully")
    print(f"  - Total Chunks Indexed: {len(document.chunks)}")
    embedding_dim = len(embedding_generator.generate_embeddings(['test'])[0])
    print(f"  - Embeddings Generated: Yes ({embedding_dim} dimensions)")
    
    return document

def demo_4_retrieval(rules):
    """Demo 4: RAG Retrieval"""
    print_section("DEMO 4: RAG System - Semantic Retrieval")
    
    test_queries = [
        "Government ID verification",
        "OFAC sanctions screening",
        "Tax identification W-9"
    ]
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        print("-" * 80)
        
        # Retrieve relevant document chunks
        doc_chunks = rag_retriever.retrieve_relevant_chunks(query, top_k=2)
        print(f"  Retrieved {len(doc_chunks)} relevant document chunks:")
        for i, chunk in enumerate(doc_chunks, 1):
            relevance = chunk.get('relevance_score', 0)
            content = chunk.get('content', '')[:100] + "..."
            print(f"    {i}. Relevance: {relevance:.1%}")
            print(f"       Content: {content}")
        
        # Retrieve relevant rules
        relevant_rules = rag_retriever.retrieve_relevant_rules(query, top_k=2)
        print(f"  Retrieved {len(relevant_rules)} relevant compliance rules:")
        for i, rule in enumerate(relevant_rules, 1):
            rule_id = rule.get('rule_id', '')
            relevance = rule.get('relevance_score', 0)
            print(f"    {i}. {rule_id} (Relevance: {relevance:.1%})")

def demo_5_validation(document, rules):
    """Demo 5: LLM-Based Validation"""
    print_section("DEMO 5: LLM Agent - Compliance Validation with Chain-of-Thought")
    
    # Select first 3 rules for demo
    rules_to_validate = rules[:3]
    
    results = []
    for rule in rules_to_validate:
        print(f"\n{'-'*80}")
        print(f"VALIDATING RULE: {rule.rule_name} ({rule.rule_id})")
        print(f"{'-'*80}")
        
        # Retrieve relevant chunks for this rule
        query = rule.description
        retrieved_chunks = rag_retriever.retrieve_relevant_chunks(query, top_k=5)
        
        print(f"\nContext Retrieval:")
        print(f"  • Query: {query[:60]}...")
        print(f"  • Retrieved {len(retrieved_chunks)} relevant document sections")
        
        # Validate using LLM agent
        result = llm_agent.validate_rule_with_reasoning(
            document.content,
            rule.model_dump(),
            retrieved_chunks
        )
        
        print(f"\nChain-of-Thought Reasoning:")
        for i, step in enumerate(result.reasoning_chain, 1):
            print(f"  {i}. {step}")
        
        print(f"\nValidation Result:")
        print(f"  • Status: {result.status.value}")
        print(f"  • Confidence: {result.confidence:.0%}")
        print(f"  • Risk Level: {result.risk_level.value}")
        
        print(f"\nEvidence ({len(result.evidence)} pieces):")
        for i, evidence in enumerate(result.evidence, 1):
            print(f"  {i}. Quote: \"{evidence.quote[:80]}...\"")
            print(f"     Location: {evidence.location}")
            print(f"     Confidence: {evidence.confidence:.0%}")
        
        if result.missing_items:
            print(f"\nMissing Items:")
            for item in result.missing_items:
                print(f"  • {item}")
        
        print(f"\nSuggestions:")
        for suggestion in result.suggestions:
            print(f"  • {suggestion}")
        
        results.append(result)
    
    return results

def demo_6_confidence_scoring(results):
    """Demo 6: Confidence Scoring & Explainability"""
    print_section("DEMO 6: Confidence Scoring & Explainability")
    
    for result in results:
        print(f"\n{'-'*80}")
        print(f"RULE: {result.rule_name}")
        print(f"{'-'*80}")
        
        # Calculate confidence breakdown
        breakdown = confidence_scorer.calculate_confidence_breakdown(result)
        
        print(f"\nOverall Confidence: {breakdown['overall_confidence']:.0%}")
        print(f"Weighted Confidence: {breakdown['weighted_confidence']:.0%}")
        
        print(f"\nConfidence Components:")
        for component_name, component_data in breakdown['components'].items():
            score = component_data['score']
            weight = component_data['weight']
            explanation = component_data['explanation']
            print(f"  • {component_name}: {score:.0%} (weight: {weight:.0%})")
            print(f"    |-- {explanation}")
        
        print(f"\nConfidence Justification:")
        for justification in breakdown['confidence_justification']:
            print(f"  • {justification}")
        
        # Generate explanation
        explanation = explainability_engine.generate_explanation(result)
        
        print(f"\nExplainability Summary:")
        print(f"  {explanation['summary']}")
        
        print(f"\nDecision Factors:")
        for factor in explanation['decision_factors']:
            print(f"  • {factor}")
        
        print(f"\nUncertainty Factors:")
        for factor in explanation['uncertainty_factors']:
            print(f"  • {factor}")

def demo_7_report_generation(document, results):
    """Demo 7: Report Generation"""
    print_section("DEMO 7: Report Generation & Export")
    
    from src.core.models import ValidationResult
    
    # Convert to ValidationResult objects
    result_objs = []
    for r in results:
        result_objs.append(r)
    
    logger.info("Generating compliance report...")
    report = report_generator.generate_report(
        document_id=document.document_id,
        document_name=document.filename,
        validation_results=result_objs
    )
    
    print(f"\n[OK] Report Generated Successfully")
    print(f"  - Report ID: {report.report_id}")
    print(f"  - Document: {report.document_name}")
    print(f"  - Timestamp: {report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\nReport Summary:")
    print(f"  • Overall Status: {report.overall_status.value}")
    print(f"  • Overall Confidence: {report.overall_confidence:.0%}")
    print(f"  • Total Validations: {len(report.validation_results)}")
    
    print(f"\nRisk Summary:")
    for risk_level, count in report.risk_summary.items():
        if count > 0:
            print(f"  • {risk_level.value}: {count}")
    
    if report.critical_issues:
        print(f"\nCritical Issues:")
        for issue in report.critical_issues:
            print(f"  [!] {issue}")
    
    print(f"\nRecommendations:")
    for rec in report.recommendations[:3]:
        print(f"  • {rec}")
    
    # Save reports
    json_path = report_generator.save_report_json(report)
    html_path = report_generator.save_report_html(report)
    
    print(f"\n[OK] Reports Saved:")
    print(f"  - JSON: {json_path}")
    print(f"  - HTML: {html_path}")
    
    return report

def main():
    """Run complete demo"""
    print("\n")
    print("+" + "="*78 + "+")
    print("|" + " "*78 + "|")
    print("|" + "  AI-POWERED FINANCIAL DOCUMENT COMPLIANCE VALIDATOR - COMPLETE DEMO  ".center(78) + "|")
    print("|" + "  Hackathon Project Demonstration".center(78) + "|")
    print("|" + " "*78 + "|")
    print("+" + "="*78 + "+")
    
    try:
        # Demo 1: Setup
        rules = demo_1_setup_and_rules()
        
        # Demo 2: Parse document
        sample_doc_path = "data/samples/sample_document_1.txt"
        if not Path(sample_doc_path).exists():
            print(f"\n[ERROR] Sample document not found at {sample_doc_path}")
            return
        
        document = demo_2_document_parsing(sample_doc_path)
        
        # Demo 3: RAG Indexing
        document = demo_3_rag_indexing(document)
        
        # Demo 4: Retrieval
        demo_4_retrieval(rules)
        
        # Demo 5: Validation
        results = demo_5_validation(document, rules)
        
        # Demo 6: Confidence & Explainability
        demo_6_confidence_scoring(results)
        
        # Demo 7: Report Generation
        report = demo_7_report_generation(document, results)
        
        # Final summary
        print_section("DEMO COMPLETE - SUMMARY")
        print(f"""
╔════════════════════════════════════════════════════════════════════════════╗
║                      COMPLIANCE VALIDATION COMPLETE                        ║
╚════════════════════════════════════════════════════════════════════════════╝

📊 RESULTS SUMMARY:
  ✓ Rules Loaded: {len(rules)}
  ✓ Document Processed: {document.filename}
  ✓ Chunks Created: {len(document.chunks)}
  ✓ Validations Performed: {len(results)}
  
📈 VALIDATION OUTCOMES:
  • Overall Status: {report.overall_status.value}
  • Overall Confidence: {report.overall_confidence:.0%}
  • Passed Rules: {sum(1 for r in results if r.status.value == 'PASS')}
  • Partial Rules: {sum(1 for r in results if r.status.value == 'PARTIAL')}
  • Failed Rules: {sum(1 for r in results if r.status.value == 'FAIL')}

📁 GENERATED REPORTS:
  • JSON Report: reports/{report.report_id}.json
  • HTML Report: reports/{report.report_id}.html

🎯 KEY FEATURES DEMONSTRATED:
  ✓ RAG-based document-rule matching
  ✓ Chain-of-thought LLM reasoning
  ✓ Evidence extraction with citations
  ✓ Confidence scoring with breakdown
  ✓ Explainable AI outputs
  ✓ Comprehensive audit trail
  ✓ Multi-format report generation

🚀 NEXT STEPS:
  1. Review generated reports in reports/ directory
  2. Test with your own documents
  3. Customize compliance rules in data/rules/
  4. Start FastAPI server: python -m src.api.server
        """)
    
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)
        print(f"\n[ERROR] Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
