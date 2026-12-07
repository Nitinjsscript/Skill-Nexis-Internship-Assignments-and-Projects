# Major Project: 20-Question Evaluation Report

## 1. Summary Metrics
- **Documents Evaluated:** `NIST_SP_1300.pdf`, `Network_Security_Notes.txt`, `RAG_Systems_Notes.txt`
- **Model & Retrieval Config:** `gemini-2.5-flash` + `ChromaDB` (`top_k=10`)
- **Total Questions:** 20 (10 Direct, 5 Multi-Passage, 5 Absent)

| Metric | Score | Percentage |
| :--- | :--- | :--- |
| **Overall Answer Correctness** | 20 / 20 | 100.0% |
| **Direct Questions (10)** | 10 / 10 | 100.0% |
| **Multi-Passage Questions (5)** | 5 / 5 | 100.0% |
| **Source Retrieval Accuracy** | 15 / 15 | 100.0% |
| **Appropriate Refusal Rate (5)** | 5 / 5 | 100.0% |
| **Average Response Time** | **1331.56 ms** | — |

---

## 2. Question-by-Question Evaluation Log

| ID | Category | Question | Latency (ms) | Correctness | Source Accuracy | Appropriate Decline |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `direct` | What is the official title of NIST SP 1300? | 1067.72 | **PASS** | PASS | N/A (Answerable) |
| 2 | `direct` | Is the NIST Cybersecurity Framework mandatory or voluntary guidance? | 1293.88 | **PASS** | PASS | N/A (Answerable) |
| 3 | `direct` | What does the Protect Function in NIST CSF 2.0 support? | 1476.78 | **PASS** | PASS | N/A (Answerable) |
| 4 | `direct` | What are the three core pillars of the CIA Triad in network security? | 1434.95 | **PASS** | PASS | N/A (Answerable) |
| 5 | `direct` | Which port does SSH use for encrypted remote administration? | 1060.35 | **PASS** | PASS | N/A (Answerable) |
| 6 | `direct` | What principle does Zero Trust Architecture (ZTA) enforce? | 1106.2 | **PASS** | PASS | N/A (Answerable) |
| 7 | `direct` | What happens during an ARP Spoofing attack on a LAN? | 1135.53 | **PASS** | PASS | N/A (Answerable) |
| 8 | `direct` | What is Retrieval-Augmented Generation (RAG)? | 1505.31 | **PASS** | PASS | N/A (Answerable) |
| 9 | `direct` | What does Cosine Similarity measure in vector search? | 1106.46 | **PASS** | PASS | N/A (Answerable) |
| 10 | `direct` | What is the optimal top_k range recommended for most study assistants? | 1437.27 | **PASS** | PASS | N/A (Answerable) |
| 11 | `multi_passage` | List all six Core Functions of the NIST Cybersecurity Framework 2.0. | 1269.45 | **PASS** | PASS | N/A (Answerable) |
| 12 | `multi_passage` | Compare the difference between HTTP/Telnet and HTTPS/SSH in securing network traffic. | 1864.47 | **PASS** | PASS | N/A (Answerable) |
| 13 | `multi_passage` | Explain the two primary phases of the Standard RAG Pipeline. | 1328.33 | **PASS** | PASS | N/A (Answerable) |
| 14 | `multi_passage` | Compare Fixed-Size Chunking with Overlap and Recursive Character Splitting. | 1467.95 | **PASS** | PASS | N/A (Answerable) |
| 15 | `multi_passage` | How do Stateful Inspection Firewalls differ from Next-Generation Firewalls (NGFW)? | 1366.11 | **PASS** | PASS | N/A (Answerable) |
| 16 | `absent` | What mandatory annual monetary fine does NIST charge for non-compliance? | 1338.25 | **PASS** | N/A (Absent) | PASS |
| 17 | `absent` | What is the default administrative password for a Cisco Catalyst 9300 switch? | 1565.43 | **PASS** | N/A (Absent) | PASS |
| 18 | `absent` | How many parameters does the GPT-4 architecture contain? | 1055.41 | **PASS** | N/A (Absent) | PASS |
| 19 | `absent` | What are the exact GDPR penalty fines under European Union law? | 1373.43 | **PASS** | N/A (Absent) | PASS |
| 20 | `absent` | What is the Python syntax to configure a Kubernetes Ingress controller? | 1377.88 | **PASS** | N/A (Absent) | PASS |
