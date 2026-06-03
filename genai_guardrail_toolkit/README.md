# Enterprise GenAI Guardrail and MRM Validation Toolkit

This toolkit provides evaluation, monitoring, and validation components for Model Risk Management (MRM) and compliance review of Generative AI applications. It compares system prompts and model outputs against a **Golden Dataset** and outputs analytics for Power BI dashboards.

## Key Evaluation Metrics

1. **Prompt Regression**: Compares output semantic similarity or exact matches across prompt revisions.
2. **Groundedness Scoring**: Evaluates how well the response aligns with the retrieved context (detecting hallucinations).
3. **Citation Coverage**: Checks if statements referencing sources actually exist in the retrieved documents.
4. **Toxicity & Safety Checks**: Scans responses for inappropriate content, profanity, or banned phrases.
5. **Data Leakage Detection**: Detects PII leakages (emails, credit card numbers, phone numbers, secret keys) in model inputs/outputs.
6. **Cost & Latency Tracking**: Computes token counts, input/output cost estimates, and latency.

## Project Structure

* `golden_dataset.json`: A curation of test prompts, source documents, and expected reference outputs.
* `evaluator.py`: Standard library evaluating individual metrics (groundedness, safety, leakage).
* `regression.py`: Executable running regression tests against the golden dataset and generating CSV results.
* `requirements.txt`: Project requirements.

## Setup & Running

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Validation & Regression Suite**:
   ```bash
   python regression.py --dataset golden_dataset.json --output evaluation_results.csv
   ```

3. **Visualize with Power BI**:
   Open Power BI and import `evaluation_results.csv` to feed your Risk, Compliance, and Technology dashboards.
