# 🔄 Recursive Answer Refiner

**Self-Improving Language Model for Iterative Response Enhancement**

A demonstration of how Large Language Models can iteratively improve their own responses through self-critique and refinement cycles.

---

## 📋 Project Overview

### Problem Statement
Traditional LLM responses are generated in a single pass. This project explores whether LLMs can produce better answers by:
1. Generating an initial response
2. Critiquing their own answer
3. Refining based on self-generated feedback
4. Repeating for multiple iterations

### Key Features
- ✅ Automated iterative refinement (configurable iterations)
- ✅ Self-critique mechanism with structured feedback
- ✅ Quality improvement metrics (accuracy, completeness, clarity)
- ✅ Interactive web interface with visualizations
- ✅ Comparative analysis (initial vs final answers)
- ✅ Export results in JSON format

---

## 🚀 Quick Start (2-Hour Setup)

### Prerequisites
```bash
# Python 3.8+ required
python --version

# Install dependencies
pip install -r requirements.txt
```

### Get API Key
1. Visit [Groq Console](https://console.groq.com/)
2. Sign up or login
3. Navigate to API Keys
4. Create new key
5. Copy the key

### Run Web Interface
```bash
# Start the Streamlit app
streamlit run app.py

# Browser will open automatically at http://localhost:8501
```

### Run Command Line Demo
```bash
# Edit demo.py and add your API key
# Then run:
python demo.py
```

---

## 💻 Usage Examples

### Basic Python Usage

```python
from recursive_refiner import RecursiveRefiner

# Initialize with your API key
refiner = RecursiveRefiner(
    api_key="your-groq-api-key",
    max_iterations=3
)

# Run refinement
results = refiner.run_refinement("What is machine learning?")

# Access results
initial_answer = results['iterations'][0]['answer']
final_answer = results['iterations'][-1]['answer']

# Save results
refiner.save_results(results, "my_results.json")
```

### Web Interface Usage

1. Launch app: `streamlit run app.py`
2. Enter API key in sidebar
3. Type your question
4. Click "Run Refinement"
5. View iterations, metrics, and comparisons
6. Download results as JSON

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     USER QUERY                              │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              INITIAL ANSWER GENERATION                      │
│  Prompt: "Answer the following question..."                │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                 ITERATION LOOP (n times)                    │
│                                                             │
│  ┌───────────────────────────────────────────────┐         │
│  │  CRITIQUE PHASE                               │         │
│  │  - Analyze accuracy                           │         │
│  │  - Check completeness                         │         │
│  │  - Evaluate clarity                           │         │
│  │  - Assess structure                           │         │
│  └───────────────┬───────────────────────────────┘         │
│                  │                                          │
│                  ▼                                          │
│  ┌───────────────────────────────────────────────┐         │
│  │  REFINEMENT PHASE                             │         │
│  │  - Address critique points                    │         │
│  │  - Improve answer quality                     │         │
│  │  - Maintain accuracy                          │         │
│  └───────────────┬───────────────────────────────┘         │
│                  │                                          │
│                  ▼                                          │
│  ┌───────────────────────────────────────────────┐         │
│  │  EVALUATION PHASE                             │         │
│  │  - Compare with previous version              │         │
│  │  - Calculate improvement scores               │         │
│  │  - Decide if continue or stop                 │         │
│  └───────────────────────────────────────────────┘         │
│                                                             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    FINAL ANSWER                             │
│  + Complete refinement history                              │
│  + Quality metrics                                          │
│  + Critique feedback                                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Output Format

### JSON Results Structure
```json
{
  "query": "User's question",
  "total_iterations": 3,
  "start_time": "2024-01-15T10:30:00",
  "end_time": "2024-01-15T10:32:45",
  "iterations": [
    {
      "iteration": 0,
      "answer": "Initial answer text...",
      "critique": null,
      "improvement_score": null,
      "word_count": 150
    },
    {
      "iteration": 1,
      "answer": "Refined answer text...",
      "critique": {
        "full_critique": "Detailed critique...",
        "timestamp": "..."
      },
      "improvement_score": {
        "accuracy": 8,
        "completeness": 7,
        "clarity": 9,
        "overall": 8,
        "explanation": "Key improvements made..."
      },
      "word_count": 180
    }
  ]
}
```

---

## 🎯 Demo Scenarios

### Recommended Test Questions

1. **Technical Explanation**
   - "What is machine learning?"
   - "Explain how neural networks work"
   - "What is quantum computing?"

2. **Complex Concepts**
   - "How does climate change affect ocean ecosystems?"
   - "Explain the theory of relativity"

3. **Practical Problems**
   - "How can cities reduce carbon emissions?"
   - "What are effective strategies for time management?"

4. **Creative Tasks**
   - "Write a product description for smart shoes"
   - "Explain blockchain to a 10-year-old"

---

## 📈 Evaluation Metrics

The system measures improvement across:

1. **Accuracy** (1-10): Factual correctness
2. **Completeness** (1-10): Coverage of important aspects
3. **Clarity** (1-10): Ease of understanding
4. **Overall** (1-10): Combined quality assessment

Additional metrics:
- Word count changes
- Structural improvements
- Iteration-by-iteration delta

---

## 🎓 For Academic Presentation

### Report Structure

1. **Abstract** (150 words)
   - Problem statement
   - Methodology
   - Key findings

2. **Introduction**
   - Motivation for recursive refinement
   - Research questions

3. **Literature Review**
   - Self-reflection in AI (Constitutional AI, RLHF)
   - Chain-of-thought prompting
   - Iterative improvement techniques

4. **Methodology**
   - System design
   - Prompt engineering strategy
   - Evaluation framework

5. **Implementation**
   - Technology stack
   - Code architecture
   - API integration

6. **Results**
   - Test cases (5-10 examples)
   - Quantitative improvements
   - Visualizations

7. **Discussion**
   - When does refinement help most?
   - Limitations (cost, time, diminishing returns)
   - Comparison with single-pass responses

8. **Conclusion**
   - Key findings
   - Future work

9. **References**

### Viva Questions & Answers

**Q: Why recursive refinement instead of better prompting?**
A: Recursive refinement allows the model to identify gaps it couldn't see in first pass. It's like iterative editing vs. writing perfectly first time.

**Q: How do you prevent infinite loops?**
A: We use: (1) Max iteration limit, (2) Improvement threshold checking, (3) Diminishing returns detection.

**Q: What if the model makes answers worse?**
A: We track improvement scores at each step. If quality drops, we can revert to previous version or stop refinement.

**Q: Computational cost?**
A: 3 iterations = 7 API calls (1 initial + 3×(critique + refinement)). For Claude, ~$0.50 per refinement cycle.

**Q: Can this work with smaller models?**
A: Yes, but critique quality matters. Tested with GPT-3.5 - works but less sophisticated feedback than GPT-4/Claude.

---

## 🛠️ Customization

### Change Number of Iterations
```python
refiner = RecursiveRefiner(api_key=key, max_iterations=5)
```

### Modify Critique Criteria
Edit the `critique_answer()` method in `recursive_refiner.py`:
```python
# Add custom criteria
"""
Critique covering:
1. Technical accuracy
2. Citation quality  # NEW
3. Bias detection    # NEW
4. Readability
"""
```

### Add Custom Metrics
Extend `calculate_improvement_score()` to include:
- BLEU/ROUGE scores
- Readability indices (Flesch-Kincaid)
- Sentiment analysis
- Length constraints

---

## 📁 File Structure

```
recursive-answer-refiner/
├── recursive_refiner.py    # Core refinement logic
├── app.py                  # Streamlit web interface
├── demo.py                 # Command-line demos
├── requirements.txt        # Dependencies
├── README.md              # This file
├── sample_results.json    # Example output
└── results/               # Saved results directory
```

---

## 🔧 Troubleshooting

### API Key Issues
```
Error: "authentication_error"
→ Check API key is correct
→ Verify account has credits
→ Try regenerating key
```

### Installation Issues
```
Error: "ModuleNotFoundError: No module named 'groq'"
→ Run: pip install -r requirements.txt
→ Or: pip install groq streamlit
```

### Slow Performance
```
Taking too long?
→ Reduce max_iterations (try 2 instead of 3)
→ Use shorter questions for testing
→ Check internet connection
```

---

## 🌟 Advanced Features (Future Work)

- [ ] Multi-model comparison (GPT-4 vs Claude vs Llama)
- [ ] Domain-specific refinement templates
- [ ] Collaborative refinement (multiple models critique each other)
- [ ] Real-time streaming of refinement process
- [ ] A/B testing framework for prompt variations
- [ ] Cost optimization (cache intermediate results)
- [ ] Batch processing for multiple queries
- [ ] Fine-tuning based on human feedback

---

## 📚 References

1. Anthropic. (2024). Claude API Documentation.
2. Constitutional AI: Harmlessness from AI Feedback (Bai et al., 2022)
3. Chain-of-Thought Prompting (Wei et al., 2022)
4. Self-Refine: Iterative Refinement with Self-Feedback (Madaan et al., 2023)

---

## 👥 Team Members

- Member 1 - Roll No: [Your Details]
- Member 2 - Roll No: [Your Details]
- Member 3 - Roll No: [Your Details]
- Member 4 - Roll No: [Your Details]

---

## 📄 License

This project is for educational purposes as part of the Jackfruit Exercise.

---

## 🆘 Support

For issues or questions:
- Check the troubleshooting section
- Review demo.py for usage examples
- Test with sample queries first

---

**Built with ❤️ for hands-on LLM learning**
