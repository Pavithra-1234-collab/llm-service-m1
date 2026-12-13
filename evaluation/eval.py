
import json
import re
import time
import csv
from pathlib import Path

import requests

BASE_URL = "http://127.0.0.1:8000/answer"

GOLDEN_FILE = Path("evaluation/golden.json")
RESULTS_FILE = Path("evaluation/evaluation_results.json")
CSV_FILE = Path("evaluation/evaluation_results.csv")


def normalize(text):
    """Normalize text for simple answer comparison."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9. ]", " ", text)
    return " ".join(text.split())


def check_answer(expected, actual, question_type):
    """Basic automatic evaluation."""

    expected = normalize(expected)
    actual = normalize(actual)

    if question_type == "unanswerable":
        refusal_phrases = [
            "i don't know",
            "i do not know",
            "does not contain",
            "not provide",
            "insufficient information"
        ]
        return any(
            normalize(phrase) in actual
            for phrase in refusal_phrases
        )

    if expected in actual:
        return True

    # Fallback: check whether all expected words appear.
    expected_words = expected.split()
    return bool(expected_words) and all(
        word in actual.split()
        for word in expected_words
    )


def main():

    with open(GOLDEN_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    print(f"\nStarting evaluation: {len(questions)} questions\n")

    for index, item in enumerate(questions, start=1):

        question = item["question"]
        expected = item["expected_answer"]
        question_type = item["type"]

        payload = {
            "question": question,
            "session_id": f"evaluation_{index}"
        }

        print(f"[{index}/{len(questions)}] {question}")

        start_time = time.time()

        try:
            response = requests.post(
                BASE_URL,
                json=payload,
                timeout=180
            )

            latency = round(time.time() - start_time, 2)

            response.raise_for_status()

            data = response.json()
            actual = data.get("answer", "")

            passed = check_answer(
                expected,
                actual,
                question_type
            )

            result = {
                "id": item["id"],
                "type": question_type,
                "question": question,
                "expected_answer": expected,
                "actual_answer": actual,
                "passed": passed,
                "latency_seconds": latency,
                "citations": data.get("citations", []),
                "error": None
            }

            print(
                f"  Result: {'PASS' if passed else 'CHECK'}"
                f" | Latency: {latency}s\n"
            )

        except Exception as error:

            latency = round(time.time() - start_time, 2)

            result = {
                "id": item["id"],
                "type": question_type,
                "question": question,
                "expected_answer": expected,
                "actual_answer": "",
                "passed": False,
                "latency_seconds": latency,
                "citations": [],
                "error": str(error)
            }

            print(f"  ERROR: {error}\n")

        results.append(result)

    # Save detailed JSON results
    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    # Save CSV results
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "id",
                "type",
                "question",
                "expected_answer",
                "actual_answer",
                "passed",
                "latency_seconds",
                "citations",
                "error"
            ]
        )

        writer.writeheader()

        for result in results:
            row = result.copy()
            row["citations"] = json.dumps(row["citations"])
            writer.writerow(row)

    # Summary
    total = len(results)
    passed = sum(result["passed"] for result in results)
    failed = total - passed

    successful_latencies = [
        result["latency_seconds"]
        for result in results
        if result["error"] is None
    ]

    average_latency = (
        sum(successful_latencies) / len(successful_latencies)
        if successful_latencies else 0
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total questions : {total}")
    print(f"Passed          : {passed}")
    print(f"Needs review    : {failed}")
    print(f"Pass rate       : {passed / total * 100:.2f}%")
    print(f"Average latency : {average_latency:.2f}s")
    print("========================================")

    print(f"\nDetailed results: {RESULTS_FILE}")
    print(f"CSV results     : {CSV_FILE}")


if __name__ == "__main__":
    main()

import json
import re
import time
import csv
from pathlib import Path

import requests

BASE_URL = "http://127.0.0.1:8000/answer"

GOLDEN_FILE = Path("evaluation/golden.json")
RESULTS_FILE = Path("evaluation/evaluation_results.json")
CSV_FILE = Path("evaluation/evaluation_results.csv")

# Pause between questions to reduce Gemini API rate-limit errors.
REQUEST_DELAY = 15


def normalize(text):
    """Normalize text for simple answer comparison."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9. ]", " ", text)
    return " ".join(text.split())


def check_answer(expected, actual, question_type):
    """Basic automatic evaluation."""

    expected = normalize(expected)
    actual = normalize(actual)

    if question_type == "unanswerable":
        refusal_phrases = [
            "i don't know",
            "i do not know",
            "does not contain",
            "not provide",
            "insufficient information"
        ]
        return any(normalize(p) in actual for p in refusal_phrases)

    if expected in actual:
        return True

    expected_words = expected.split()
    return bool(expected_words) and all(
        word in actual.split() for word in expected_words
    )


def main():

    with open(GOLDEN_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    print(f"\nStarting evaluation: {len(questions)} questions")
    print(f"Delay between requests: {REQUEST_DELAY} seconds\n")

    for index, item in enumerate(questions, start=1):

        question = item["question"]
        expected = item["expected_answer"]
        question_type = item["type"]

        payload = {
            "question": question,
            "session_id": f"evaluation_{index}"
        }

        print(f"[{index}/{len(questions)}] {question}")

        start_time = time.time()

        try:
            response = requests.post(
                BASE_URL,
                json=payload,
                timeout=180
            )

            latency = round(time.time() - start_time, 2)

            # Capture the actual backend error before raising an exception.
            if not response.ok:
                try:
                    error_detail = response.json()
                except ValueError:
                    error_detail = response.text

                raise RuntimeError(
                    f"HTTP {response.status_code}: {error_detail}"
                )

            data = response.json()
            actual = data.get("answer", "")

            passed = check_answer(
                expected,
                actual,
                question_type
            )

            result = {
                "id": item["id"],
                "type": question_type,
                "question": question,
                "expected_answer": expected,
                "actual_answer": actual,
                "passed": passed,
                "latency_seconds": latency,
                "citations": data.get("citations", []),
                "error": None
            }

            print(
                f"  Result: {'PASS' if passed else 'CHECK'}"
                f" | Latency: {latency}s\n"
            )

        except Exception as error:

            latency = round(time.time() - start_time, 2)

            result = {
                "id": item["id"],
                "type": question_type,
                "question": question,
                "expected_answer": expected,
                "actual_answer": "",
                "passed": False,
                "latency_seconds": latency,
                "citations": [],
                "error": str(error)
            }

            print(f"  API ERROR: {error}\n")

        results.append(result)

        # Save progress after every question, so interruptions don't lose results.
        with open(RESULTS_FILE, "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4, ensure_ascii=False)

        if index < len(questions):
            print(f"  Waiting {REQUEST_DELAY}s before next question...\n")
            time.sleep(REQUEST_DELAY)

    # Save detailed JSON results
    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    # Save CSV results
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "id", "type", "question", "expected_answer",
                "actual_answer", "passed", "latency_seconds",
                "citations", "error"
            ]
        )

        writer.writeheader()

        for result in results:
            row = result.copy()
            row["citations"] = json.dumps(row["citations"])
            writer.writerow(row)

    # Summary
    total = len(results)
    passed = sum(r["passed"] for r in results)
    api_errors = sum(r["error"] is not None for r in results)
    checked = sum(
        not r["passed"] and r["error"] is None for r in results
    )

    successful_latencies = [
        r["latency_seconds"]
        for r in results if r["error"] is None
    ]

    average_latency = (
        sum(successful_latencies) / len(successful_latencies)
        if successful_latencies else 0
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total questions      : {total}")
    print(f"Passed               : {passed}")
    print(f"Needs manual review  : {checked}")
    print(f"API errors           : {api_errors}")
    print(f"Pass rate            : {passed / total * 100:.2f}%")
    print(f"Average latency      : {average_latency:.2f}s")
    print("========================================")

    print(f"\nDetailed results: {RESULTS_FILE}")
    print(f"CSV results     : {CSV_FILE}")


if __name__ == "__main__":
    main()
