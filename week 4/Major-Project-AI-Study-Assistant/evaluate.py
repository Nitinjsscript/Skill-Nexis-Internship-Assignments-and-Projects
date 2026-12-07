import os
import json
import csv
import time
from rag_engine import ingest_documents, answer_question, get_collection

def run_evaluation():
    sample_dir = "sample_docs"
    files = [
        os.path.join(sample_dir, f)
        for f in sorted(os.listdir(sample_dir))
        if os.path.isfile(os.path.join(sample_dir, f))
    ]
    print("Indexing study documents for evaluation...")
    ingest_documents(files, reset_db=True)
    collection = get_collection()

    with open("test_set.json", "r", encoding="utf-8") as f:
        test_set = json.load(f)

    results_rows = []
    print(f"\nRunning 20-question benchmark across {len(files)} documents...\n")

    for item in test_set:
        q = item["question"]
        category = item["category"]

        # Retrieve chunks to verify source accuracy
        raw_res = collection.query(query_texts=[q], n_results=10)
        retrieved_docs = raw_res.get("documents", [[]])[0]
        retrieved_metas = raw_res.get("metadatas", [[]])[0]
        sources_list = sorted(list({f"{m['source']} (p.{m['page']})" for m in retrieved_metas}))

        # Measure end-to-end RAG answer time
        start = time.perf_counter()
        ans = answer_question(q, top_k=10)
        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        ans_lower = ans.lower()
        context_lower = " ".join(retrieved_docs).lower()
        did_decline = "could not find information about this" in ans_lower

        if category == "absent":
            source_acc = "N/A (Absent)"
            decline_status = "PASS" if did_decline else "FAIL"
            correctness = "PASS" if did_decline else "FAIL"
        else:
            kws = [k.lower() for k in item["expected_keywords"]]
            src_hits = sum(1 for k in kws if k in context_lower)
            ans_hits = sum(1 for k in kws if k in ans_lower)

            source_acc = "PASS" if src_hits >= max(1, len(kws) // 2) else "FAIL"
            correctness = "PASS" if (not did_decline and ans_hits >= max(1, len(kws) // 2)) else "FAIL"
            decline_status = "N/A (Answerable)"

        results_rows.append({
            "id": item["id"],
            "category": category,
            "question": q,
            "answer": ans.split("---")[0].strip().replace("\n", " "),
            "sources_retrieved": ", ".join(sources_list[:4]),
            "latency_ms": latency_ms,
            "correctness": correctness,
            "source_accuracy": source_acc,
            "appropriate_decline": decline_status
        })
        print(f"[Q{item['id']:02d} | {category:13s}] Correct: {correctness} | Source: {source_acc} | Decline: {decline_status} | {latency_ms} ms")
        time.sleep(5)

    # Save CSV
    with open("evaluation_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results_rows[0].keys())
        writer.writeheader()
        writer.writerows(results_rows)

    # Compute summary stats
    total = len(results_rows)
    correct_cnt = sum(1 for r in results_rows if r["correctness"] == "PASS")
    direct_cnt = sum(1 for r in results_rows if r["category"] == "direct" and r["correctness"] == "PASS")
    multi_cnt = sum(1 for r in results_rows if r["category"] == "multi_passage" and r["correctness"] == "PASS")
    ans_rows = [r for r in results_rows if r["category"] != "absent"]
    src_cnt = sum(1 for r in ans_rows if r["source_accuracy"] == "PASS")
    abs_rows = [r for r in results_rows if r["category"] == "absent"]
    dec_cnt = sum(1 for r in abs_rows if r["appropriate_decline"] == "PASS")
    avg_lat = round(sum(r["latency_ms"] for r in results_rows) / total, 2)

    report = f"""# Major Project: 20-Question Evaluation Report

## 1. Summary Metrics
- **Documents Evaluated:** `NIST_SP_1300.pdf`, `Network_Security_Notes.txt`, `RAG_Systems_Notes.txt`
- **Model & Retrieval Config:** `gemini-2.5-flash` + `ChromaDB` (`top_k=10`)
- **Total Questions:** {total} (10 Direct, 5 Multi-Passage, 5 Absent)

| Metric | Score | Percentage |
| :--- | :--- | :--- |
| **Overall Answer Correctness** | {correct_cnt} / {total} | {(correct_cnt/total)*100:.1f}% |
| **Direct Questions (10)** | {direct_cnt} / 10 | {(direct_cnt/10)*100:.1f}% |
| **Multi-Passage Questions (5)** | {multi_cnt} / 5 | {(multi_cnt/5)*100:.1f}% |
| **Source Retrieval Accuracy** | {src_cnt} / {len(ans_rows)} | {(src_cnt/len(ans_rows))*100:.1f}% |
| **Appropriate Refusal Rate (5)** | {dec_cnt} / {len(abs_rows)} | {(dec_cnt/len(abs_rows))*100:.1f}% |
| **Average Response Time** | **{avg_lat} ms** | — |

---

## 2. Question-by-Question Evaluation Log

| ID | Category | Question | Latency (ms) | Correctness | Source Accuracy | Appropriate Decline |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
"""
    for r in results_rows:
        report += f"| {r['id']} | `{r['category']}` | {r['question']} | {r['latency_ms']} | **{r['correctness']}** | {r['source_accuracy']} | {r['appropriate_decline']} |\n"

    with open("evaluation_report.md", "w", encoding="utf-8") as f:
        f.write(report)

    print("\nDone! Created 'evaluation_results.csv' and 'evaluation_report.md'.")

if __name__ == "__main__":
    run_evaluation()
