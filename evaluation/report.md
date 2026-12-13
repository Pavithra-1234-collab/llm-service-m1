# M2 – Document RAG System Evaluation Report

## 1. Overview

This report evaluates the document-based Retrieval-Augmented Generation (RAG) system developed for M2. The system processes public fisheries and marine research documents and answers user questions using retrieved document content.

The evaluation focuses on four question categories:
- Text-based questions
- Table-based questions
- Scanned-page and chart questions
- Unanswerable questions

The evaluation uses a golden dataset of 30 questions with expected answers and source-page references.

## 2. System Pipeline

The implemented RAG pipeline consists of:

1. **Document parsing:** PyMuPDF, pdfplumber and Tesseract OCR were tested for extracting text, tables and scanned content. Gemini Vision was also explored for complex tables and visual content.
2. **Chunking:** Extracted content is divided into chunks of approximately 1,000 characters, with 150 characters of overlap.
3. **Embeddings:** Gemini Embedding (`gemini-embedding-001`) generates 3,072-dimensional embeddings.
4. **Vector search:** Retrieves semantically similar document chunks using cosine similarity.
5. **BM25 search:** Retrieves keyword-relevant chunks.
6. **Hybrid retrieval:** Combines vector and BM25 rankings using Reciprocal Rank Fusion (RRF).
7. **Reranking:** Gemini-based reranking reorders retrieved chunks by relevance.
8. **Relevance gate:** Checks whether the retrieved context is relevant enough to answer the question.
9. **Answer generation:** The `/answer` endpoint generates document-grounded answers with page references and supports conversation history.

## 3. Evaluation Methodology

The golden dataset contains 30 questions:

| Category | Number of questions |
|---|---:|
| Text-based | 12 |
| Table-based | 6 |
| Scanned-page/chart-based | 6 |
| Unanswerable | 6 |
| **Total** | **30** |

Each question is sent to the `/answer` endpoint. The evaluation script records:
- Expected answer
- Actual generated answer
- Pass/fail result
- Response latency
- Retrieved citations
- API or network errors

Answer matching uses basic text normalization and keyword/substring checks. Unanswerable questions are checked for an appropriate refusal response.

## 4. Evaluation Results

The recorded evaluation produced the following results:

| Result | Count |
|---|---:|
| Passed | 18 |
| Needs manual review | 6 |
| API/network errors | 6 |
| **Total** | **30** |

**Observed pass rate: 60% (18 out of 30 questions).**

The six API/network errors are reported separately from answer-quality failures. Therefore, the observed pass rate should not be interpreted as a definitive measurement of the system's retrieval or generation accuracy.

### 4.1 Results by Category

| Category | Total | Passed | Manual review | API errors |
|---|---:|---:|---:|---:|
| Text | 12 | 8 | 1 | 3 |
| Tables | 6 | 4 | 2 | 0 |
| Scanned pages/charts | 6 | 2 | 3 | 1 |
| Unanswerable | 6 | 4 | 0 | 2 |

### 4.2 Successful Examples

The system successfully answered several questions, including:

- Mainland marine fish landings increased by 15.75% in 2023 compared with 2021.
- India's total estimated marine fish landings, including localized resources and the Andaman and Nicobar Islands, were 3.74 million tonnes in 2023.
- Gujarat recorded the highest marine fish landings among the states in 2023.
- Indian mackerel landings were recorded as 343,042 tonnes.
- Oil sardine landings were recorded as 245,420 tonnes.
- The Southwest region contributed 37% of marine fish landings.
- Non-penaeid shrimp landings in Gujarat were 169.61 thousand tonnes.

These examples demonstrate successful retrieval and answer generation across text, tables and charts.

### 4.3 Manual Review Cases

Six responses were marked for manual review:

- **Question 12:** The system identified the fourth quarter but omitted the expected figure of 1.29 million tonnes.
- **Question 13:** The system returned 3.53 million tonnes instead of the exact expected figure of 3,530,491 tonnes.
- **Question 18:** The system initially failed to retrieve the silver pomfret table value. A later integration test, after increasing retrieval depth and improving table-reading instructions, successfully returned 21,585 from page 22. This later test was not included in the recorded evaluation CSV.
- **Question 19:** The system identified the event dates and venue in Kochi, but the answer did not explicitly include Kerala.
- **Question 20:** The system could not retrieve the organisation name visible on the scanned banner.
- **Question 23:** The system returned 55% and the category "pelagic", but omitted the full expected label "Pelagic finfish".

These cases indicate opportunities to improve exact numeric matching, table interpretation, scanned-page extraction and answer completeness.

### 4.4 API and Network Errors

Six requests failed because of infrastructure or external API issues:

- Three requests encountered Gemini API rate-limit or network-related failures in the text and scanned-page categories.
- Two unanswerable-question requests encountered network errors.
- One additional text question encountered a DNS resolution failure.

Gemini free-tier request limits were exceeded during evaluation. The errors included HTTP 429 `RESOURCE_EXHAUSTED`, DNS resolution failures and a connection reset.

These failures prevented the affected questions from being evaluated successfully. They should not be counted as incorrect generated answers.

## 5. Performance

The previously recorded evaluation run reported an average response latency of approximately **5.50 seconds**.

Actual response times varied depending on retrieval, reranking, relevance checking and answer generation. API rate limits and network failures also affected the evaluation run.

## 6. Limitations

1. **Embedding execution:** Gemini Embedding API was used instead of a fully local embedding model. This differs from the assignment's laptop-based embedding requirement.
2. **API-based reranking and relevance checking:** These components use Gemini API calls rather than a local cross-encoder or classifier.
3. **API dependency:** Retrieval and generation depend on external API availability and rate limits.
4. **OCR quality:** Scanned pages and complex visual content may require additional extraction and manual verification.
5. **Answer evaluation:** The current evaluator uses basic keyword and substring matching. It does not perform complete semantic evaluation.
6. **Citation precision:** Retrieved chunk citations may include context that was not directly used in the final answer.
7. **Conversation storage:** Conversation history is maintained in application memory and is not persistent across server restarts.

## 7. Future Improvements

- Implement a fully local embedding model when the execution environment permits.
- Explore local cross-encoder reranking and relevance classification.
- Improve OCR and extraction for scanned charts, banners and complex tables.
- Add semantic answer evaluation and numeric tolerance checks.
- Improve API retry, backoff and quota handling.
- Validate citations against the exact evidence used in generated answers.
- Run the complete golden dataset again under stable API conditions.
- Add an automated GitHub Actions evaluation workflow.

## 8. Conclusion

The M2 implementation demonstrates a complete document RAG workflow incorporating document parsing, chunking, embeddings, hybrid retrieval, Reciprocal Rank Fusion, reranking, relevance checking and a document-grounded answer endpoint.

The recorded evaluation achieved an observed pass rate of 60%, with six additional questions requiring manual review and six requests affected by API or network failures.

The successful examples demonstrate that the system can retrieve and answer questions involving numerical values, fisheries tables, regional charts and document text. Further work is required to improve scanned-content retrieval, exact answer matching, evaluation reliability and compliance with the local-processing requirements.

The results in this report reflect the recorded evaluation run and should not be treated as final benchmark accuracy.