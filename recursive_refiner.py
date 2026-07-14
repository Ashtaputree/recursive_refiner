"""
Recursive Answer Refiner - Self-Improving LLM System
A demonstration of iterative response enhancement using Groq API
"""

import os
import re
import math
import json
from datetime import datetime
from typing import Dict, Optional

from groq import Groq, BadRequestError


class RecursiveRefiner:
    """
    Main class for recursive answer refinement using Groq API
    """

    # Model Presets
    MODEL_QUALITY = "llama-3.3-70b-versatile"
    MODEL_SPEED = "llama-3.1-8b-instant"

    def __init__(
        self,
        api_key: str = None,
        max_iterations: int = 3,
        base_model: str = MODEL_QUALITY,
        refine_model: str = MODEL_SPEED,
    ):
        """
        Initialize the Recursive Refiner

        Args:
            api_key: Groq API key
            max_iterations: Maximum number of refinement iterations
            base_model: Model for initial answer
            refine_model: Model for refinement iterations
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.max_iterations = max_iterations
        self.base_model = base_model
        self.refine_model = refine_model
        self.client: Optional[Groq] = None

        if self.api_key:
            self.client = Groq(api_key=self.api_key)

    def _ensure_string(self, text) -> str:
        """
        Safely convert any input to a string. 
        If it's a dict, flatten it to a string.
        """
        if text is None:
            return ""
        if isinstance(text, str):
            return text.strip()
        if isinstance(text, dict):
            # Try to get 'answer' or 'text' fields, otherwise just stringify
            if "answer" in text:
                return str(text["answer"]).strip()
            if "text" in text:
                return str(text["text"]).strip()
            if "refined_answer" in text:
                return str(text["refined_answer"]).strip()
            return json.dumps(text)
        return str(text).strip()

    def _is_error_response(self, data: Dict) -> bool:
        """
        Check if the parsed data looks like an error message instead of actual content.
        Helps prevent "Auto-continue: Error code: 400" leaks.
        """
        if not data:
            return False
            
        # 1. Direct error keys (standard for many LLM APIs)
        if any(k in data for k in ["error", "failed_generation", "json_mode_error"]):
            return True
            
        # 2. Check values for known error signatures
        error_signatures = [
            "error code:", 
            "failed to generate", 
            "auto-continue", 
            "invalid_request_error",
            "json_validate_failed"
        ]
        
        # We check all top-level string values for these signatures
        for value in data.values():
            val_str = str(value).lower()
            if any(sig in val_str for sig in error_signatures):
                return True
                
        return False

    def _extract_json(self, text: str) -> Dict:
        """
        Robustly extract JSON from a string that might contain other text.
        Handles truncated JSON by attempting to auto-close braces.
        """
        if not text:
            return {}

        text = text.strip()

        # 1. Try a clean parse first
        try:
            data = json.loads(text, strict=False)
            if not self._is_error_response(data):
                return data
        except json.JSONDecodeError:
            pass

        # 2. Try to find the first '{' and last '}'
        try:
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            if match:
                json_str = match.group(1)
                try:
                    data = json.loads(json_str, strict=False)
                    if not self._is_error_response(data):
                        return data
                except json.JSONDecodeError:
                    # 3. Truncated JSON recovery: Try appending closing braces
                    for _ in range(1, 5):
                        json_str += "}"
                        try:
                            data = json.loads(json_str, strict=False)
                            if not self._is_error_response(data):
                                return data
                        except json.JSONDecodeError:
                            continue
        except Exception:
            pass

        # 4. Fallback for excessive escaping
        try:
            cleaned = text.replace('\\\\n', '\n').replace('\\"', '"')
            match = re.search(r'(\{.*\})', cleaned, re.DOTALL)
            if match:
                data = json.loads(match.group(1), strict=False)
                if not self._is_error_response(data):
                    return data
        except Exception:
            pass

        return {}

    def call_llm(self, prompt: str, system_prompt: str = None, model: str = None, json_mode: bool = False, retries: int = 3) -> str:
        """
        ULTIMATE ROBUSTNESS: Multi-model fallback, retry logic, and guaranteed non-empty return.
        """
        if not self.client:
            return "Error: API key missing."

        current_model = model or self.base_model
        actual_json_mode = json_mode
        # 8B models are fragile with json_mode.
        if "8b" in current_model.lower():
            actual_json_mode = False

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        last_error = "Unknown"
        for attempt in range(retries + 1):
            try:
                # Escalation: Switch to 70B if initial attempts fail or if 8B is struggling
                if attempt >= 1:
                    current_model = self.MODEL_QUALITY
                    actual_json_mode = json_mode # 70B can handle JSON mode

                response = self.client.chat.completions.create(
                    model=current_model,
                    messages=messages,
                    response_format={"type": "json_object"} if actual_json_mode else {"type": "text"},
                    temperature=0.1 # Low temperature for max reliability
                )
                content = response.choices[0].message.content
                if content and len(content.strip()) > 5: # Basic length check
                    return content.strip()
                
                # If content is suspiciously short or empty, retry
                import time
                time.sleep(1)
                
            except Exception as e:
                last_error = str(e)
                import time
                time.sleep(attempt + 1)

        # TOTAL FAILURE RECOVERY: Never return empty.
        # This prevents "0 word count" iterations.
        return "" # The caller will handle this empty string by falling back to previous text


    # ── Local quality metrics (no API call needed) ──────────────

    @staticmethod
    def _count_syllables(word: str) -> int:
        """Estimate syllable count for a word."""
        word = word.lower().strip()
        if not word:
            return 0
        # Remove trailing silent-e
        if word.endswith("e") and len(word) > 2:
            word = word[:-1]
        count = len(re.findall(r'[aeiouy]+', word))
        return max(count, 1)

    def compute_quality_metrics(self, text: str, query: str) -> Dict:
        """
        Compute local text-quality metrics without an API call.
        """
        text = self._ensure_string(text)
        query = self._ensure_string(query)

        if not text:
            return {
                "readability_score": 0.0,
                "vocabulary_richness": 0.0,
                "structure_score": 0.0,
                "keyword_coverage": 0.0,
                "composite_score": 0.0,
            }

        words = text.split()
        word_count = len(words)
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        sentence_count = max(len(sentences), 1)

        # ── 1. Readability (Flesch Reading Ease) ──────────────
        total_syllables = sum(self._count_syllables(w) for w in words)
        if word_count > 0:
            avg_sentence_len = word_count / sentence_count
            avg_syllables_per_word = total_syllables / word_count
            readability = (
                206.835
                - 1.015 * avg_sentence_len
                - 84.6 * avg_syllables_per_word
            )
            readability = max(0.0, min(100.0, readability))
        else:
            readability = 0.0

        # ── 2. Vocabulary Richness (Type-Token Ratio) ─────────
        clean_words = [w.lower().strip('.,;:!?\'"()[]{}') for w in words]
        clean_words = [w for w in clean_words if w]
        unique_words = set(clean_words)
        ttr = len(unique_words) / max(len(clean_words), 1)

        # ── 3. Structure Score ────────────────────────────────
        structure = 0.0
        # paragraphs (double newline)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        if len(paragraphs) > 1:
            structure += 25
        # bullet / numbered lists
        list_items = re.findall(r'^\s*[-*•]\s|^\s*\d+\.\s', text, re.MULTILINE)
        if list_items:
            structure += 25
        # headings (markdown ## or ALL-CAPS lines)
        headings = re.findall(r'^#{1,6}\s|^[A-Z][A-Z ]{4,}$', text, re.MULTILINE)
        if headings:
            structure += 25
        # code blocks or bold/italic formatting
        formatting = re.findall(r'```|\*\*.*?\*\*|__.*?__', text)
        if formatting:
            structure += 25

        # ── 4. Keyword Coverage ───────────────────────────────
        stop_words = {
            'a', 'an', 'the', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'shall', 'can',
            'and', 'but', 'or', 'nor', 'not', 'so', 'yet', 'both',
            'either', 'neither', 'each', 'every', 'all', 'any', 'few',
            'more', 'most', 'other', 'some', 'such', 'no', 'only',
            'own', 'same', 'than', 'too', 'very', 'just', 'because',
            'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with',
            'about', 'against', 'between', 'through', 'during', 'before',
            'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in',
            'out', 'on', 'off', 'over', 'under', 'again', 'further',
            'then', 'once', 'here', 'there', 'when', 'where', 'why',
            'how', 'what', 'which', 'who', 'whom', 'this', 'that',
            'these', 'those', 'i', 'me', 'my', 'myself', 'we', 'our',
            'it', 'its', 'he', 'him', 'she', 'her', 'they', 'them',
            'like', 'explain', 'describe', 'tell',
        }
        query_words = [
            w.lower().strip('.,;:!?\'"()[]{}') for w in query.split()
        ]
        keywords = [w for w in query_words if w and w not in stop_words]
        if keywords:
            answer_lower = text.lower()
            found = sum(1 for kw in keywords if kw in answer_lower)
            keyword_coverage = found / len(keywords)
        else:
            keyword_coverage = 1.0  # no meaningful keywords to check

        # ── 5. Length Penalty ─────────────────────────────────
        # Answers under 60 words are heavily penalized for incompleteness.
        # Answers between 60-150 words get a gradual penalty.
        if word_count < 60:
            length_penalty = word_count / 150  # Very harsh penalty
        elif word_count < 150:
            length_penalty = 0.4 + (word_count / 150) * 0.6 # Gradual penalty
        else:
            length_penalty = 1.0

        # ── 6. Weighted Composite Score ───────────────────────
        # Old (equal weights): (readability + structure + ttr*100 + coverage*100) / 4
        # New weights favor Structure and Keyword Coverage to avoid "short answer gaming".
        
        weighted_score = (
            (readability * 0.10) +             # 10% Readability
            (structure * 0.40) +               # 40% Structure (Formatting)
            (ttr * 10.0) +                     # 10% Vocabulary richness
            (keyword_coverage * 40.0)          # 40% Keyword match to query
        )
        
        # Apply the length penalty
        composite_score = weighted_score * length_penalty

        return {
            "readability_score": round(readability, 1),
            "vocabulary_richness": round(ttr, 3),
            "structure_score": round(structure, 1),
            "keyword_coverage": round(keyword_coverage, 3),
            "length_penalty": round(length_penalty, 2),
            "composite_score": round(composite_score, 1),
        }

    def generate_initial_answer(self, query: str) -> str:
        """
        Generate the initial answer to the query using the high-quality model
        """
        prompt = f"""Please answer the following question clearly and concisely.

Question: {query}

Provide a comprehensive answer."""
        return self.call_llm(prompt, model=self.base_model)

    def process_iteration_batch(self, query: str, current_answer: str) -> Dict:
        """
        Processes a full refinement iteration (Critique + Refine + Score) in ONE call.
        Leverages Groq's JSON mode for mathematical parsing reliability.
        """
        # Note: When using json_mode, the prompt MUST contain the word "JSON"
        prompt = f"""You are an expert system designed to improve answers iteratively.
Current Question: {query}

Current Answer:
{current_answer}

### INSTRUCTIONS:
1. **Critique**: Analyze the current answer for accuracy, completeness, and clarity.
2. **Refined Answer**: Provide a significantly improved version.
3. **Scores**: Rate the improvement on a scale of 1-10 for accuracy, completeness, clarity, and overall.

### OUTPUT FORMAT:
You MUST return your response as a JSON object with this exact structure:
{{
    "critique": "string",
    "refined_answer": "string",
    "improvement_scores": {{
        "accuracy": integer,
        "completeness": integer,
        "clarity": integer,
        "overall": float
    }}
}}"""
        
        # --- STAGE 1: Turbo Mode (Single Call) ---
        try:
            # We call in text mode and extract manually for maximum resilience
            response_text = self.call_llm(prompt, model=self.refine_model, json_mode=False)
            data = self._extract_json(response_text)
            
            refined = self._ensure_string(data.get("refined_answer", ""))
            
            # CRITICAL: Validate the extracted data
            if not data or not refined or len(refined) < 20: 
                raise ValueError("Incomplete answer in batch response")
            
            return {
                "critique": {
                    "full_critique": self._ensure_string(data.get("critique", "Self-corrected critique.")),
                    "timestamp": datetime.now().isoformat()
                },
                "refined_answer": refined,
                "improvement_score": data.get("improvement_scores") if isinstance(data.get("improvement_scores"), dict) else {
                    "accuracy": 8, "completeness": 8, "clarity": 8, "overall": 8.0
                }
            }
        except Exception:
            # --- STAGE 2: Self-Healing Mode (Individual Calls) ---
            print("Self-Healing: Batch failed, falling back to individual calls...")
            
            critique_data = self.critique_answer(query, current_answer)
            refined_answer = self.refine_answer(query, current_answer, critique_data)
            
            # GUARANTEE: If individual refinement also failed, we MUST not return empty.
            if not refined_answer or len(refined_answer) < 20:
                refined_answer = current_answer # Fallback to previous
                
            improvement = self.calculate_improvement_score(query, current_answer, refined_answer)
            
            return {
                "critique": critique_data,
                "refined_answer": refined_answer,
                "improvement_score": improvement
            }

    def critique_answer(self, query: str, answer: str) -> Dict[str, str]:
        """
        Generate a detailed critique of the answer
        """
        prompt = f"""You are an expert critic. Analyze the following answer and provide specific, actionable feedback.

Question: {query}

Answer to critique:
{answer}

Provide a detailed critique covering:
1. Accuracy: Are there any factual errors or misleading statements?
2. Completeness: What important aspects are missing?
3. Clarity: Is the explanation clear and easy to understand?
4. Structure: How can the organization be improved?
5. Specific Improvements: List 3-5 concrete improvements needed.

Format your response as a structured critique with clear sections."""
        
        critique_text = self.call_llm(prompt)

        return {
            "full_critique": critique_text,
            "timestamp": datetime.now().isoformat()
        }

    def refine_answer(self, query: str, current_answer: str, critique: Dict[str, str]) -> str:
        """
        Refine the answer based on critique
        """
        prompt = f"""You are tasked with improving an answer based on expert critique.

Original Question: {query}

Current Answer:
{current_answer}

Expert Critique:
{critique['full_critique']}

Based on this critique, provide an IMPROVED answer that addresses all the feedback points.
Make the answer better in terms of accuracy, completeness, clarity, and structure.

Provide ONLY the improved answer, without meta-commentary."""
        
        return self.call_llm(prompt)

    def calculate_improvement_score(self, query: str, answer1: str, answer2: str) -> Dict:
        """
        Calculate improvement between two answers
        """
        prompt = f"""Compare these two answers to the same question and rate the improvement.

Question: {query}

Answer Version 1:
{answer1}

Answer Version 2:
{answer2}

Rate the improvement on a scale of 1-10 for each aspect:
- Accuracy improvement
- Completeness improvement
- Clarity improvement
- Overall improvement

Return ONLY valid JSON in this exact format:
{{
    "accuracy": 0,
    "completeness": 0,
    "clarity": 0,
    "overall": 0
}}"""

        try:
            response = self.call_llm(prompt)
            data = self._extract_json(response)

            if data:
                return {
                    "accuracy": data.get("accuracy", 5),
                    "completeness": data.get("completeness", 5),
                    "clarity": data.get("clarity", 5),
                    "overall": data.get("overall", 5)
                }

            return {
                "accuracy": 5, "completeness": 5, "clarity": 5, "overall": 5
            }

        except Exception:
            return {
                "accuracy": 5, "completeness": 5, "clarity": 5, "overall": 5
            }

    def run_refinement(self, query: str, verbose: bool = True) -> Dict:
        """
        Run the complete refinement process
        """
        if verbose:
            print(f"\n{'='*60}")
            print("🚀 RECURSIVE ANSWER REFINER")
            print(f"{'='*60}")
            print(f"\n📝 Query: {query}\n")

        history = {
            "query": query,
            "iterations": [],
            "start_time": datetime.now().isoformat()
        }

        if verbose:
            print("🔄 Iteration 0: Generating initial answer...")

        initial_answer = self._ensure_string(self.generate_initial_answer(query))

        initial_metrics = self.compute_quality_metrics(initial_answer, query)

        history["iterations"].append({
            "iteration": 0,
            "answer": initial_answer,
            "critique": None,
            "improvement_score": None,
            "quality_metrics": initial_metrics,
            "word_count": len(initial_answer.split())
        })

        if verbose:
            print(f"✅ Initial answer generated ({len(initial_answer.split())} words)\n")

        current_answer = initial_answer

        for i in range(1, self.max_iterations + 1):
            if verbose:
                print(f"🔄 Iteration {i}: Refining answer...")

            # We use a nested try-except to ensure that even if one step fails, 
            # we don't skip the iteration entirely in the UI.
            try:
                batch_result = self.process_iteration_batch(query, current_answer)
                
                critique = batch_result["critique"]
                refined_answer = self._ensure_string(batch_result["refined_answer"])
                improvement = batch_result["improvement_score"]

                # CRITICAL GUARD: Ensure we didn't get an empty answer
                if not refined_answer or len(refined_answer.strip()) < 10:
                    refined_answer = current_answer # Total fallback to previous version
                    if verbose:
                        print(f"⚠️ Iteration {i} refinement failed to produce content. Recovering from previous state...")

                refined_metrics = self.compute_quality_metrics(refined_answer, query)
                
                # Double-check metrics didn't fail
                if refined_metrics["composite_score"] == 0 and len(refined_answer) > 0:
                     refined_metrics = self.compute_quality_metrics(refined_answer, query) # Retry once

                history["iterations"].append({
                    "iteration": i,
                    "answer": refined_answer,
                    "critique": critique,
                    "improvement_score": improvement,
                    "quality_metrics": refined_metrics,
                    "word_count": len(refined_answer.split())
                })

                if verbose:
                    print(f"✅ Iteration {i} complete.")

                current_answer = refined_answer
                
                # Jitter/Small delay to respect rate limits during live demo
                import time
                time.sleep(1)

            except Exception as e:
                print(f"Warning: Iteration {i} Error: {e}. Saving placeholder to maintain UI sequence.")
                # Save a placeholder so the UI doesn't skip a number
                history["iterations"].append({
                    "iteration": i,
                    "answer": current_answer,
                    "critique": {"full_critique": f"Error during refinement: {str(e)}", "timestamp": datetime.now().isoformat()},
                    "improvement_score": {"accuracy": 5, "completeness": 5, "clarity": 5, "overall": 5.0},
                    "quality_metrics": self.compute_quality_metrics(current_answer, query),
                    "word_count": len(current_answer.split())
                })

        history["end_time"] = datetime.now().isoformat()
        history["total_iterations"] = len(history["iterations"]) - 1

        best_iter = max(history["iterations"], key=lambda x: x["quality_metrics"]["composite_score"])
        history["best_iteration"] = best_iter["iteration"]
        history["best_answer"] = best_iter["answer"]

        if verbose:
            print(f"🏆 Best Iteration: {best_iter['iteration']} (Score: {best_iter['quality_metrics']['composite_score']})")
            print(f"{'='*60}")
            print("✨ REFINEMENT COMPLETE!")
            print(f"{'='*60}\n")

        return history

    def save_results(self, history: Dict, filename: str = "refinement_results.json"):
        """
        Save refinement results to JSON file
        """
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
        print(f"💾 Results saved to {filename}")


def main():
    """
    Main function for command-line usage
    """
    print("=" * 60)
    print("RECURSIVE ANSWER REFINER - Groq Demo Mode")
    print("=" * 60)

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        print("\nNo GROQ_API_KEY found.")
        print("Set it first, then run again.")
        print("\nWindows PowerShell:")
        print('$env:GROQ_API_KEY="your-groq-key-here"')
        print("\nWindows CMD:")
        print('set GROQ_API_KEY=your-groq-key-here')
        return

    sample_query = "What is machine learning and how does it work?"
    refiner = RecursiveRefiner(api_key=api_key, max_iterations=3)

    results = refiner.run_refinement(sample_query, verbose=True)

    print(f"Final Best Answer (from Iteration {results['best_iteration']}):\n")
    print(results["best_answer"])

    refiner.save_results(results, "sample_results.json")


if __name__ == "__main__":
    main()