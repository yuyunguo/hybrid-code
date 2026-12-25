# Architecture Design: Enhanced Hybrid-Code System

**Version:** 2.0  
**Date:** December 2025  
**Status:** Design Phase  
**Paper:** Enhanced Evidence Verification + Knowledge Base Expansion

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Current Architecture (Baseline)](#current-architecture-baseline)
3. [Enhanced Architecture](#enhanced-architecture)
4. [Component Designs](#component-designs)
5. [Data Flow](#data-flow)
6. [Integration Points](#integration-points)
7. [Implementation Details](#implementation-details)

---

## 🎯 Overview

### Design Goals

1. **Enhanced Evidence Verification:**
   - Negation detection
   - Temporal logic extraction
   - Exclusion rule enforcement
   - Maintain zero hallucination rate

2. **Knowledge Base Expansion:**
   - Automated extraction from CMS ICD-10-CM files
   - Data-driven prioritization
   - Scalable to 1,000+ codes
   - Maintain knowledge base integrity

3. **System Integration:**
   - Seamless integration with existing Coder
   - Backward compatibility
   - Performance optimization
   - Maintain production reliability

### Architecture Principles

- **Modularity:** Each component is independent and testable
- **Extensibility:** Easy to add new evidence verification features
- **Reliability:** Maintain zero hallucination rate and system failure rate
- **Performance:** Minimal overhead from enhancements
- **Privacy:** All processing remains on-premise

---

## 🏗️ Current Architecture (Baseline)

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Hybrid-Code System (v1.0)                │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────┐
        │      Clinical Note (Input)          │
        └─────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────────────┐
        │      Agent Coder                    │
        │  ┌──────────────────────────────┐  │
        │  │  BioMistral-7B (LLM)         │  │
        │  │  - Semantic reasoning        │  │
        │  │  - JSON output generation    │  │
        │  └──────────────────────────────┘  │
        │  ┌──────────────────────────────┐  │
        │  │  Heuristic Fallback           │  │
        │  │  - Keyword matching          │  │
        │  │  - Abbreviation mapping      │  │
        │  └──────────────────────────────┘  │
        └─────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────────────┐
        │   Candidate Codes (Proposed)        │
        │   [{code, diagnosis, confidence}]   │
        └─────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────────────┐
        │      Agent Auditor                  │
        │  ┌──────────────────────────────┐  │
        │  │  Knowledge Base (257 codes)  │  │
        │  │  - Code validation           │  │
        │  │  - Format normalization      │  │
        │  └──────────────────────────────┘  │
        │  ┌──────────────────────────────┐  │
        │  │  Evidence Check             │  │
        │  │  - Simple keyword matching  │  │
        │  └──────────────────────────────┘  │
        └─────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────────────┐
        │   Verified Codes (Output)           │
        │   [{code, verified, reasoning}]     │
        └─────────────────────────────────────┘
```

### Current Components

#### 1. Agent Coder
- **Model:** BioMistral-7B
- **Function:** Propose candidate ICD-10 codes
- **Output:** JSON array of `{code, diagnosis, confidence}`
- **Fallback:** Heuristic keyword matching

#### 2. Agent Auditor
- **Knowledge Base:** 257 ICD-10 codes
- **Functions:**
  - Code format normalization
  - Knowledge base validation
  - Simple keyword-based evidence checking
- **Output:** `{verified: bool, reasoning: str}`

#### 3. Orchestrator
- **Function:** Coordinate Coder and Auditor
- **Pipeline:** Sequential processing
- **Output:** Final verified codes

### Current Limitations

1. **Evidence Verification:**
   - Simple keyword matching (no negation detection)
   - No temporal logic (history vs. current)
   - Exclusion rules not enforced

2. **Knowledge Base:**
   - Limited to 257 codes (0.37% of ICD-10-CM)
   - Manual expansion required
   - No automated extraction

---

## 🚀 Enhanced Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│              Enhanced Hybrid-Code System (v2.0)             │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────┐
        │      Clinical Note (Input)          │
        └─────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────────────┐
        │      Agent Coder (Unchanged)         │
        │  ┌──────────────────────────────┐  │
        │  │  BioMistral-7B (LLM)         │  │
        │  │  - Semantic reasoning        │  │
        │  │  - JSON output generation    │  │
        │  └──────────────────────────────┘  │
        │  ┌──────────────────────────────┐  │
        │  │  Heuristic Fallback           │  │
        │  │  - Keyword matching          │  │
        │  │  - Abbreviation mapping      │  │
        │  └──────────────────────────────┘  │
        └─────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────────────┐
        │   Candidate Codes (Proposed)        │
        │   [{code, diagnosis, confidence}]   │
        └─────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────────────────────────────┐
        │      Enhanced Agent Auditor                          │
        │  ┌──────────────────────────────────────────────┐  │
        │  │  Expanded Knowledge Base (1,000+ codes)      │  │
        │  │  - Code validation                           │  │
        │  │  - Format normalization                      │  │
        │  │  - Automated extraction pipeline             │  │
        │  └──────────────────────────────────────────────┘  │
        │  ┌──────────────────────────────────────────────┐  │
        │  │  Enhanced Evidence Verification              │  │
        │  │  ┌────────────────────────────────────────┐ │  │
        │  │  │  Negation Detection                    │ │  │
        │  │  │  - Clinical NLP (medspaCy/scispaCy)    │ │  │
        │  │  │  - Window-based approach (±5 words)    │ │  │
        │  │  └────────────────────────────────────────┘ │  │
        │  │  ┌────────────────────────────────────────┐ │  │
        │  │  │  Temporal Logic                         │ │  │
        │  │  │  - History vs. current detection        │ │  │
        │  │  │  - Z code assignment for history        │ │  │
        │  │  └────────────────────────────────────────┘ │  │
        │  │  ┌────────────────────────────────────────┐ │  │
        │  │  │  Exclusion Rule Enforcement            │ │  │
        │  │  │  - Conflicting code detection          │ │  │
        │  │  │  - Rule-based rejection               │ │  │
        │  │  └────────────────────────────────────────┘ │  │
        │  │  ┌────────────────────────────────────────┐ │  │
        │  │  │  Keyword Matching (Baseline)           │ │  │
        │  │  │  - Fallback for simple cases           │ │  │
        │  │  └────────────────────────────────────────┘ │  │
        │  └──────────────────────────────────────────────┘  │
        └─────────────────────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────────────┐
        │   Verified Codes (Output)           │
        │   [{code, verified, reasoning}]      │
        └─────────────────────────────────────┘
```

### Key Enhancements

1. **Expanded Knowledge Base:**
   - 1,000+ codes (up from 257)
   - Automated extraction pipeline
   - Data-driven prioritization

2. **Enhanced Evidence Verification:**
   - Multi-layer verification pipeline
   - Negation detection
   - Temporal logic
   - Exclusion rule enforcement

3. **Maintained Components:**
   - Agent Coder (unchanged)
   - Orchestrator (minimal changes)
   - Core verification flow

---

## 🔧 Component Designs

### 1. Enhanced Agent Auditor

#### Class Structure

```python
class EnhancedAgentAuditor:
    def __init__(self, rules_path, nlp_model=None):
        """
        Initialize Enhanced Auditor with expanded KB and NLP models.
        
        Args:
            rules_path: Path to expanded icd10_rules.json (1,000+ codes)
            nlp_model: Optional pre-loaded NLP model for negation/temporal
        """
        self.rules_db = self._load_knowledge_base(rules_path)
        self.nlp_model = nlp_model or self._load_nlp_model()
        self.negation_detector = NegationDetector(self.nlp_model) if self.nlp_model else None
        self.temporal_extractor = TemporalExtractor(self.nlp_model) if self.nlp_model else None
        self.exclusion_checker = ExclusionRuleChecker(self.rules_db)
    
    def verify_rule(self, candidate, clinical_text):
        """
        Enhanced verification with multi-layer evidence checking.
        
        Returns:
            {
                "verified": bool,
                "reasoning": str,
                "evidence_details": {
                    "negation_detected": bool,
                    "temporal_status": str,
                    "exclusion_violations": list
                }
            }
        """
        # 1. Format normalization (existing)
        code = self._normalize_code(candidate['code'])
        
        # 2. Knowledge base validation (existing, expanded KB)
        if not self._validate_code_in_kb(code):
            return self._reject("Code not in knowledge base")
        
        # 3. Enhanced evidence verification (NEW)
        evidence_result = self._enhanced_evidence_check(code, clinical_text, candidate)
        
        # 4. Exclusion rule enforcement (NEW)
        exclusion_result = self.exclusion_checker.check(code, candidate, clinical_text)
        
        # 5. Final decision
        verified = (evidence_result['valid'] and 
                   not exclusion_result['violated'])
        
        return {
            "verified": verified,
            "reasoning": self._generate_reasoning(evidence_result, exclusion_result),
            "evidence_details": {
                "negation_detected": evidence_result.get('negation_detected', False),
                "temporal_status": evidence_result.get('temporal_status', 'current'),
                "exclusion_violations": exclusion_result.get('violations', [])
            }
        }
```

#### Verification Pipeline

```
Candidate Code + Clinical Text
         │
         ▼
┌────────────────────────┐
│ 1. Format Normalization│
│    - Auto-correct dots │
│    - Validate format   │
└────────────────────────┘
         │
         ▼
┌────────────────────────┐
│ 2. KB Validation       │
│    - Check in KB       │
│    - Get description   │
└────────────────────────┘
         │
         ▼
┌────────────────────────┐
│ 3. Negation Detection   │
│    - Check for negated  │
│      findings          │
│    - Reject if negated  │
└────────────────────────┘
         │
         ▼
┌────────────────────────┐
│ 4. Temporal Logic      │
│    - History vs current│
│    - Apply Z codes     │
└────────────────────────┘
         │
         ▼
┌────────────────────────┐
│ 5. Exclusion Rules     │
│    - Check conflicts   │
│    - Reject violations  │
└────────────────────────┘
         │
         ▼
┌────────────────────────┐
│ 6. Keyword Matching    │
│    - Fallback check    │
│    - Evidence support  │
└────────────────────────┘
         │
         ▼
    Final Decision
```

---

### 2. Negation Detection Component

#### Design

```python
class NegationDetector:
    def __init__(self, nlp_model):
        """
        Initialize negation detector using clinical NLP.
        
        Args:
            nlp_model: medspaCy or scispaCy model (can be None for pattern-only mode)
        """
        self.nlp = nlp_model
        self.negation_patterns = [
            "no sign of", "denies", "ruled out", 
            "absence of", "no evidence of", "negative for"
        ]
        self.window_size = 5  # ±5 words
    
    def detect_negation(self, text, keyword):
        """
        Detect if a keyword is negated in the text.
        
        Args:
            text: Clinical text
            keyword: Keyword to check for negation
        
        Returns:
            {
                "negated": bool,
                "confidence": float,
                "context": str  # Surrounding text
            }
        """
        # Method 1: Pattern-based (fast)
        pattern_result = self._pattern_based_negation(text, keyword)
        
        # Method 2: NLP-based (accurate)
        nlp_result = self._nlp_based_negation(text, keyword)
        
        # Combine results
        return self._combine_results(pattern_result, nlp_result)
    
    def _pattern_based_negation(self, text, keyword):
        """Fast pattern-based negation detection."""
        text_lower = text.lower()
        keyword_lower = keyword.lower()
        
        # Find keyword position
        keyword_pos = text_lower.find(keyword_lower)
        if keyword_pos == -1:
            return {"negated": False, "confidence": 0.0}
        
        # Check window around keyword (±5 words ≈ 50 characters)
        start = max(0, keyword_pos - 50)  # ~5 words before
        end = min(len(text), keyword_pos + len(keyword) + 50)  # ~5 words after
        context = text[start:end]
        
        # Check for negation patterns
        for pattern in self.negation_patterns:
            if pattern in context.lower():
                return {"negated": True, "confidence": 0.9, "context": context}
        
        return {"negated": False, "confidence": 0.1, "context": context}
    
    def _nlp_based_negation(self, text, keyword):
        """NLP-based negation detection using medspaCy/scispaCy."""
        if not self.nlp:
            return {"negated": False, "confidence": 0.0}
        
        try:
            doc = self.nlp(text)
            
            # Find entities containing keyword
            for ent in doc.ents:
                if keyword.lower() in ent.text.lower():
                    # Check for negation modifiers
                    for token in ent.sent:
                        if token.dep_ == "neg" or "neg" in token.text.lower():
                            return {
                                "negated": True,
                                "confidence": 0.95,
                                "context": ent.sent.text
                            }
        except Exception as e:
            # Fallback to pattern-based if NLP fails
            print(f"Warning: NLP negation detection failed: {e}")
        
        return {"negated": False, "confidence": 0.2}
```

---

### 3. Temporal Logic Component

#### Design

```python
class TemporalExtractor:
    def __init__(self, nlp_model):
        """
        Initialize temporal logic extractor.
        
        Args:
            nlp_model: NLP model with temporal capabilities (optional)
        """
        self.nlp = nlp_model
        self.history_indicators = [
            "history of", "h/o", "past history", 
            "previous", "prior", "former"
        ]
        self.current_indicators = [
            "current", "active", "present", 
            "ongoing", "acute"
        ]
    
    def extract_temporal_status(self, text, keyword):
        """
        Extract temporal status of a condition.
        
        Returns:
            {
                "status": "current" | "history" | "unknown",
                "confidence": float,
                "evidence": str
            }
        """
        text_lower = text.lower()
        keyword_lower = keyword.lower()
        
        # Find keyword context
        keyword_pos = text_lower.find(keyword_lower)
        if keyword_pos == -1:
            return {"status": "unknown", "confidence": 0.0}
        
        # Check context window (±10 words ≈ 100 characters)
        start = max(0, keyword_pos - 100)
        end = min(len(text), keyword_pos + len(keyword) + 100)
        context = text[start:end].lower()
        
        # Check for history indicators
        for indicator in self.history_indicators:
            if indicator in context:
                return {
                    "status": "history",
                    "confidence": 0.9,
                    "evidence": text[start:end]
                }
        
        # Check for current indicators
        for indicator in self.current_indicators:
            if indicator in context:
                return {
                    "status": "current",
                    "confidence": 0.9,
                    "evidence": text[start:end]
                }
        
        # Default to current (most common case)
        return {
            "status": "current",
            "confidence": 0.5,
            "evidence": text[start:end]
        }
    
    def should_use_z_code(self, temporal_status):
        """Determine if Z code (history) should be used."""
        return temporal_status == "history"
```

---

### 4. Exclusion Rule Checker

#### Design

```python
class ExclusionRuleChecker:
    def __init__(self, rules_db):
        """
        Initialize exclusion rule checker.
        
        Args:
            rules_db: Knowledge base with exclusion rules
        """
        self.rules_db = rules_db
        self.exclusion_cache = {}  # Cache exclusion relationships
    
    def check(self, code, candidate, clinical_text, all_candidates=None):
        """
        Check if code violates exclusion rules.
        
        Args:
            code: ICD-10 code to check
            candidate: Candidate dict
            clinical_text: Clinical text
            all_candidates: All proposed codes (for conflict checking)
        
        Returns:
            {
                "violated": bool,
                "violations": list,
                "conflicting_codes": list
            }
        """
        violations = []
        conflicting_codes = []
        
        # Get exclusion rules for this code
        rule_entry = self.rules_db.get(code, {})
        exclusion_rules = rule_entry.get('exclusion_rules', [])
        
        # Check each exclusion rule
        for rule in exclusion_rules:
            violation = self._check_exclusion_rule(rule, code, clinical_text, all_candidates)
            if violation:
                violations.append(violation)
                if violation.get('conflicting_code'):
                    conflicting_codes.append(violation['conflicting_code'])
        
        return {
            "violated": len(violations) > 0,
            "violations": violations,
            "conflicting_codes": conflicting_codes
        }
    
    def _check_exclusion_rule(self, rule, code, clinical_text, all_candidates):
        """
        Check a single exclusion rule.
        
        Example rule: "Exclude if Type 1 (E10)"
        """
        # Parse rule
        if "Exclude if" in rule:
            # Extract excluded condition
            excluded_condition = self._parse_excluded_condition(rule)
            
            # Check if excluded condition is present
            if self._condition_present(excluded_condition, clinical_text, all_candidates):
                return {
                    "rule": rule,
                    "code": code,
                    "reason": f"Exclusion rule violated: {rule}",
                    "conflicting_code": excluded_condition.get('code')
                }
        
        return None
```

---

### 5. Knowledge Base Expansion Component

#### Automated Extraction Pipeline

```python
class KnowledgeBaseExpander:
    def __init__(self, cms_files_path):
        """
        Initialize KB expansion pipeline.
        
        Args:
            cms_files_path: Path to CMS ICD-10-CM files
        """
        self.cms_path = cms_files_path
        self.extractor = CMSFileExtractor()
        self.validator = CodeValidator()
    
    def expand_knowledge_base(self, target_codes, output_path):
        """
        Expand knowledge base to target codes.
        
        Args:
            target_codes: List of codes to extract
            output_path: Path to save expanded KB
        
        Returns:
            Expanded knowledge base dict
        """
        expanded_kb = {}
        
        for code in target_codes:
            try:
                # Extract code information
                code_info = self.extractor.extract_code(code)
                
                # Validate extracted information
                if self.validator.validate(code_info):
                    expanded_kb[code] = code_info
                else:
                    print(f"Warning: Invalid extraction for {code}")
            except Exception as e:
                print(f"Error extracting {code}: {e}")
        
        # Save expanded KB
        self._save_knowledge_base(expanded_kb, output_path)
        
        return expanded_kb
    
    def prioritize_codes(self, mimic_data, top_n=1000):
        """
        Prioritize codes based on MIMIC-III frequency.
        
        Args:
            mimic_data: MIMIC-III data
            top_n: Number of top codes to return
        
        Returns:
            List of prioritized codes
        """
        # Analyze code frequency in MIMIC-III
        code_frequency = self._analyze_code_frequency(mimic_data)
        
        # Sort by frequency
        sorted_codes = sorted(
            code_frequency.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # Return top N
        return [code for code, freq in sorted_codes[:top_n]]
```

---

## 🔄 Data Flow

### Enhanced Verification Flow

```
1. Input: Candidate Code + Clinical Text
   │
   ├─> Format Normalization
   │   └─> Normalized Code
   │
   ├─> KB Validation
   │   ├─> Code in KB? ──No──> REJECT
   │   └─> Yes ──> Get Code Description
   │
   ├─> Negation Detection
   │   ├─> Keyword found in text?
   │   │   └─> No ──> REJECT (no evidence)
   │   └─> Yes ──> Check for negation
   │       └─> Negated? ──Yes──> REJECT
   │
   ├─> Temporal Logic
   │   └─> Extract temporal status
   │       ├─> History ──> Consider Z code
   │       └─> Current ──> Continue
   │
   ├─> Exclusion Rule Check
   │   └─> Check exclusion rules
   │       └─> Violated? ──Yes──> REJECT
   │
   ├─> Keyword Matching (Fallback)
   │   └─> Evidence found? ──No──> REJECT
   │
   └─> Final Decision
       └─> ACCEPT or REJECT
```

### Knowledge Base Expansion Flow

```
1. CMS ICD-10-CM Files
   │
   ├─> File Parser
   │   └─> Extract code information
   │
   ├─> MIMIC-III Analysis
   │   └─> Frequency analysis
   │       └─> Prioritize top 1,000 codes
   │
   ├─> Automated Extraction
   │   ├─> Code descriptions
   │   ├─> Inclusion/exclusion rules
   │   └─> Code relationships
   │
   ├─> Validation
   │   ├─> Format validation
   │   ├─> Content validation
   │   └─> Integrity checks
   │
   └─> Expanded Knowledge Base
       └─> 1,000+ codes in JSON format
```

---

## 🔗 Integration Points

### 1. Backward Compatibility

- **Agent Coder:** No changes required
- **Orchestrator:** Minimal changes (pass additional parameters)
- **Output Format:** Compatible with existing format

### 2. Configuration

```python
# Configuration for enhanced system
config = {
    "auditor": {
        "knowledge_base_path": "icd10_rules_expanded.json",
        "enable_negation_detection": True,
        "enable_temporal_logic": True,
        "enable_exclusion_rules": True,
        "nlp_model": "en_core_sci_sm",  # scispaCy model (or None for pattern-only)
        "nlp_model_path": None  # Optional: path to custom model
    },
    "knowledge_base": {
        "size": 1000,  # Target number of codes
        "auto_expand": True,
        "prioritization": "frequency"  # or "manual"
    }
}
```

### 3. Performance Considerations

- **NLP Model Loading:** Load once at initialization (one-time cost: ~1-2 seconds)
- **Caching:** Cache negation/temporal results for repeated keywords
- **Parallel Processing:** Process multiple codes in parallel (if multiple candidates)
- **Early Rejection:** Reject early to avoid unnecessary processing
- **Fallback Mode:** Pattern-based detection if NLP model unavailable
- **Lazy Loading:** Load NLP model only if enhanced features enabled

---

## 💻 Implementation Details

### File Structure

```
docs/
├── implementation/
│   ├── enhanced_auditor.py          # Enhanced Agent Auditor
│   ├── negation_detector.py         # Negation detection component
│   ├── temporal_extractor.py        # Temporal logic component
│   ├── exclusion_checker.py         # Exclusion rule checker
│   ├── kb_expansion/
│   │   ├── cms_extractor.py         # CMS file extraction
│   │   ├── code_prioritizer.py      # Code prioritization
│   │   └── kb_validator.py          # KB validation
│   └── integration/
│       └── enhanced_hybrid_code.py  # Integrated system
```

### Dependencies

```python
# requirements.txt additions for enhanced system
# Clinical NLP libraries for negation detection and temporal logic
medspacy>=1.0.0
scispacy>=0.5.0
spacy>=3.4.0

# scispaCy models (install separately after scispaCy)
# Small model (recommended for performance):
# python -m pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.0/en_core_sci_sm-0.5.0.tar.gz
# Or medium model (better accuracy):
# python -m pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.0/en_core_sci_md-0.5.0.tar.gz

# Existing dependencies (from current system):
# transformers>=4.30.0
# torch>=2.0.0
# psycopg2-binary>=2.9.0
# sqlalchemy>=2.0.0
# pandas>=2.0.0
```

### Testing Strategy

1. **Unit Tests:**
   - Negation detection on sample cases
   - Temporal logic extraction
   - Exclusion rule checking
   - KB expansion pipeline

2. **Integration Tests:**
   - Full verification pipeline
   - End-to-end system test
   - Performance benchmarks

3. **Evaluation:**
   - Compare with baseline (original Hybrid-Code)
   - Measure precision improvement
   - Measure coverage improvement
   - Validate zero hallucination rate

---

## 📊 Performance Targets

### Processing Time
- **Baseline:** ~0.49 seconds per case
- **Target:** <0.6 seconds per case (with enhancements)
- **Overhead:** <20% increase acceptable
- **Note:** NLP model loading adds ~1-2 seconds at initialization (one-time cost)

### Accuracy
- **Precision Improvement:** +5-10% (target)
- **Coverage Improvement:** 34.11% → 50%+ (target)
- **Hallucination Rate:** 0% (must maintain)

### Scalability
- **Knowledge Base:** Support 1,000+ codes (minimal memory impact)
- **Throughput:** Maintain 100+ cases/minute
- **Memory:** Efficient NLP model usage
  - scispaCy small model: ~50-100 MB
  - scispaCy medium model: ~200-300 MB
  - medspaCy: ~100-200 MB (depends on components)

---

## ✅ Next Steps

1. **Week 1-2:**
   - [ ] Finalize architecture design
   - [ ] Set up development environment
   - [ ] Install NLP dependencies (scispaCy/medspaCy)
   - [ ] Download and test NLP models
   - [ ] Create component skeletons

2. **Week 3-4:**
   - [ ] Implement negation detection
   - [ ] Test on sample cases
   - [ ] Measure performance impact

3. **Ongoing:**
   - [ ] Implement remaining components
   - [ ] Integrate components
   - [ ] Test and validate
   - [ ] Optimize performance

---

**This architecture design provides a solid foundation for implementing the enhanced Hybrid-Code system!** 🚀

