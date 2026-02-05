# run_evaluation.py

def run_evaluation(qa_chain, questions):
    results = []

    for q in questions:
        try:
            # Extract the question text
            question_text = q.get("question") if isinstance(q, dict) else str(q)
            
            # Call the RAG function with the question
            answer = qa_chain(question_text)
            
            # Ensure answer is a string
            if not isinstance(answer, str):
                answer = str(answer)

            # Check against expected keywords
            expected_keywords = q.get("expected_keywords", []) if isinstance(q, dict) else []
            passed = any(
                kw.lower() in answer.lower()
                for kw in expected_keywords
            ) if expected_keywords else True

            results.append({
                "id": q.get("id", len(results) + 1),
                "question": question_text,
                "answer": answer[:500],  # Limit answer length
                "pass": passed
            })
        except Exception as e:
            print(f"   [ERROR] Processing question: {str(e)[:100]}")
            results.append({
                "id": q.get("id", len(results) + 1),
                "question": q.get("question", "Unknown"),
                "answer": f"Error: {str(e)[:100]}",
                "pass": False
            })

    return results

