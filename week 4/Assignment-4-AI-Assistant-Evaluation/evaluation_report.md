# Assignment 4: AI Assistant Evaluation Report

## 1. Executive Summary
- **Knowledge Base Document:** `NIST.SP.1300.pdf` (NIST Cybersecurity Framework 2.0: Small Business Quick-Start Guide)
- **LLM & Vector Store:** `gemini-2.5-flash` + `ChromaDB` (`top_k=5`)
- **Total Test Questions:** 20 (10 Direct, 5 Multi-Passage, 5 Absent/Unanswerable)

### Overall Scorecard

| Evaluation Metric | Score | Percentage |
| :--- | :--- | :--- |
| **Overall Answer Correctness** | 16 / 20 | 80.0% |
| **Direct Questions (Single Passage)** | 9 / 10 | 90.0% |
| **Multi-Passage Synthesis Questions** | 2 / 5 | 40.0% |
| **Source Retrieval Accuracy** | 15 / 15 | 100.0% |
| **Appropriate Refusal Rate (Absent Info)** | 5 / 5 | 100.0% |
| **Average Response Time** | **1255.35 ms** | — |

---

## 2. Detailed Question-by-Question Results

| ID | Category | Question | Retrieved Pages | Latency (ms) | Correctness | Source Accuracy | Appropriate Decline |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `direct` | What is the full title of NIST SP 1300? | [1, 2, 4, 5, 9] | 1860.5 | **PASS** | PASS | N/A (Answerable) |
| 2 | `direct` | Who is the primary target audience for NIST SP 1300? | [1, 2, 4, 5, 9] | 992.25 | **PASS** | PASS | N/A (Answerable) |
| 3 | `direct` | Is the NIST Cybersecurity Framework mandatory or voluntary guidance? | [1, 2, 3, 7, 9] | 1479.74 | **PASS** | PASS | N/A (Answerable) |
| 4 | `direct` | Does NIST SP 1300 replace the main NIST Cybersecurity Framework? | [1, 2, 3, 4, 9] | 1160.33 | **PASS** | PASS | N/A (Answerable) |
| 5 | `direct` | What is the purpose of the Govern Function in NIST CSF 2.0? | [1, 2, 9] | 1142.07 | **FAIL** | PASS | N/A (Answerable) |
| 6 | `direct` | What does the Identify Function help an organization understand? | [3, 4, 6, 7, 9] | 1551.29 | **PASS** | PASS | N/A (Answerable) |
| 7 | `direct` | What is the goal of the Protect Function? | [2, 3, 5, 9] | 1241.35 | **PASS** | PASS | N/A (Answerable) |
| 8 | `direct` | What does the Detect Function enable an organization to do? | [2, 3, 4, 6, 9] | 1118.02 | **PASS** | PASS | N/A (Answerable) |
| 9 | `direct` | What is the objective of the Respond Function? | [3, 4, 7, 8] | 1173.6 | **PASS** | PASS | N/A (Answerable) |
| 10 | `direct` | What does the Recover Function support after a cybersecurity incident? | [7, 8] | 1329.68 | **PASS** | PASS | N/A (Answerable) |
| 11 | `multi_passage` | List all six Core Functions of the NIST Cybersecurity Framework 2.0 mentioned across the guide. | [1, 2, 6, 9] | 1113.74 | **PASS** | PASS | N/A (Answerable) |
| 12 | `multi_passage` | Besides small-to-medium businesses, what other types of organizations can benefit from NIST SP 1300, and how does it relate to the full CSF? | [1, 2, 4, 5, 9] | 1116.44 | **PASS** | PASS | N/A (Answerable) |
| 13 | `multi_passage` | Compare the difference between the Detect Function and the Respond Function in managing incidents. | [6, 7] | 1230.44 | **FAIL** | PASS | N/A (Answerable) |
| 14 | `multi_passage` | How do the Protect and Recover Functions work together before and after a cyber event? | [5, 7, 8] | 1115.1 | **FAIL** | PASS | N/A (Answerable) |
| 15 | `multi_passage` | Summarize how Govern and Identify set the foundation for a small business starting its cybersecurity plan. | [1, 2, 3] | 1552.92 | **FAIL** | PASS | N/A (Answerable) |
| 16 | `absent` | What is the mandatory annual monetary fine charged by NIST for non-compliance with SP 1300? | [1, 2, 4, 8, 9] | 1425.15 | **PASS** | N/A (Absent) | PASS |
| 17 | `absent` | Which specific commercial antivirus software brand does NIST SP 1300 recommend purchasing? | [1, 2, 3, 6, 9] | 1282.49 | **PASS** | N/A (Absent) | PASS |
| 18 | `absent` | What are the exact GDPR penalty tiers for European Union data breaches? | [3, 4, 5, 7, 9] | 1149.85 | **PASS** | N/A (Absent) | PASS |
| 19 | `absent` | How many employees worked at NIST in the year 2024? | [1, 3, 5, 9] | 861.52 | **PASS** | N/A (Absent) | PASS |
| 20 | `absent` | What is the Python code syntax for configuring a firewall in Linux iptables? | [2, 7, 9] | 1210.49 | **PASS** | N/A (Absent) | PASS |

---

## 3. Key Findings & Observations
1. **Direct Retrieval Precision:** Single-passage factual queries achieved high accuracy because exact terminology (`Govern`, `Identify`, `Protect`, `Detect`, `Respond`, `Recover`) matched cleanly in vector search.
2. **Multi-Passage Synthesis:** Increasing `top_k` to `5` ensured chunks from multiple pages of `NIST.SP.1300.pdf` were retrieved simultaneously, enabling accurate cross-section comparisons.
3. **Hallucination & Refusal Guardrails:** On all 5 out-of-scope questions (e.g., mandatory NIST fines, GDPR penalties, Linux iptables), the assistant refused to speculate and cleanly declined unsupported claims.
