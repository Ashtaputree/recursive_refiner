# Recursive Answer Refiner

A self-improving Large Language Model (LLM) system designed for iterative response enhancement. This project explores how LLMs can systematically improve their own responses through recursive self-critique and refinement cycles.

## Project Overview

Traditional LLM workflows rely on single-pass generation. This project demonstrates an agentic workflow where the model can produce significantly higher-quality answers by:
1. Generating an initial baseline response.
2. Critiquing its own answer against established quality criteria (accuracy, completeness, clarity, structure).
3. Refining the response based on the self-generated feedback.
4. Repeating this feedback loop for multiple iterations.

## Key Features

* **Iterative Refinement Loop:** Configurable multi-step agentic cycle to iteratively improve responses.
* **Self-Critique Mechanism:** Uses structured feedback algorithms to identify logical gaps or missing context in the generated text.
* **Algorithmic Quality Metrics:** Evaluates iterations locally without extra API calls, computing Readability (Flesch Reading Ease), Vocabulary Richness, Formatting Structure, and Keyword Coverage.
* **Interactive UI:** A comprehensive Streamlit web interface for visualizing iterations, comparing initial vs. final answers, and analyzing improvement deltas.
* **Self-Healing Fallbacks:** Robust error handling that safely falls back to individual endpoint calls if batch processing encounters JSON parsing errors from the LLM.

## Tech Stack

* **Language:** Python 3.8+
* **LLM Provider:** Groq (utilizing highly optimized LLaMA 3 architectures)
* **Frontend:** Streamlit, Plotly
* **Libraries:** Pandas, Regex

## Getting Started

### Prerequisites

* Python 3.8 or higher installed on your system.
* A Groq API Key (available for free at console.groq.com).

### Installation

1. Clone this repository and navigate to the project root:
   ```bash
   git clone https://github.com/Ashtaputree/recursive_refiner.git
   cd recursive_refiner
   ```

2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

1. Start the Streamlit web server:
   ```bash
   streamlit run app.py
   ```

2. The application will launch in your default web browser at `http://localhost:8501`.
3. Enter your Groq API key in the sidebar.
4. Type in your prompt and click "Run Refinement" to watch the LLM iteratively improve its response.

## Architecture Highlights

1. **Initial Generation:** Base LLM creates a standard response to the user's query.
2. **Batch Critique & Refine:** In a single API call (when using Turbo mode), the LLM generates a structured JSON payload containing both the critique and the newly refined answer to minimize latency.
3. **Local Evaluation:** Custom scoring algorithms evaluate the text structure and vocabulary locally, eliminating the need for an extra LLM call to score the text.
4. **Resilience:** The backend detects API limits or malformed JSON responses and automatically recovers to the last known good state, ensuring the UI always renders successfully.
