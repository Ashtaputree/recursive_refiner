"""
Quick Demo Script - Shows how to use the Recursive Refiner
Run this after setting up your API key
"""

from recursive_refiner import RecursiveRefiner

def demo_basic_usage():
    """Basic usage example"""
    print("="*60)
    print("DEMO 1: Basic Usage")
    print("="*60)
    
    # Initialize (replace with your API key)
    api_key = "YOUR_API_KEY_HERE"  # Get from https://console.groq.com/
    refiner = RecursiveRefiner(api_key=api_key, max_iterations=3)
    
    # Run refinement
    query = "What is machine learning?"
    results = refiner.run_refinement(query)
    
    # Save results
    refiner.save_results(results, "demo_results.json")
    
    print("\n✅ Demo complete! Check demo_results.json")


def demo_comparison():
    """Show initial vs final answer"""
    print("="*60)
    print("DEMO 2: Initial vs Final Comparison")
    print("="*60)
    
    api_key = "YOUR_API_KEY_HERE"
    refiner = RecursiveRefiner(api_key=api_key, max_iterations=2)
    
    query = "Explain quantum computing"
    results = refiner.run_refinement(query, verbose=False)
    
    print("\n" + "="*60)
    print("INITIAL ANSWER:")
    print("="*60)
    print(results['iterations'][0]['answer'])
    
    print("\n" + "="*60)
    best_iter = results.get('best_iteration', 'N/A')
    print(f"FINAL BEST ANSWER (Iteration {best_iter}):")
    print("="*60)
    print(results.get('best_answer', results['iterations'][-1]['answer']))
    
    print("\n" + "="*60)
    print("IMPROVEMENT:")
    print("="*60)
    if results['iterations'][-1].get('improvement_score'):
        score = results['iterations'][-1]['improvement_score']
        print(f"Overall Quality: {score.get('overall', 'N/A')}/10")
        print(f"Explanation: {score.get('explanation', 'N/A')}")


def demo_multiple_queries():
    """Test with multiple queries"""
    print("="*60)
    print("DEMO 3: Multiple Query Testing")
    print("="*60)
    
    api_key = "YOUR_API_KEY_HERE"
    refiner = RecursiveRefiner(api_key=api_key, max_iterations=2)
    
    test_queries = [
        "What is artificial intelligence?",
        "How does blockchain work?",
        "Explain photosynthesis"
    ]
    
    all_results = []
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n[{i}/{len(test_queries)}] Processing: {query}")
        results = refiner.run_refinement(query, verbose=False)
        all_results.append(results)
        
        # Show quick summary
        best_iter = results.get('best_iteration', 'N/A')
        if 'quality_metrics' in results['iterations'][0] and 'composite_score' in results['iterations'][0]['quality_metrics']:
            best_score = max([i['quality_metrics'].get('composite_score', 0) for i in results['iterations']])
            print(f"  → Best iteration: {best_iter} (Composite Score: {best_score})")
        else:
            print(f"  → Best iteration based on improvement metric: {best_iter}")
    
    print(f"\n✅ Processed {len(test_queries)} queries successfully!")


def print_instructions():
    """Print setup instructions"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║         RECURSIVE ANSWER REFINER - Quick Start               ║
╚══════════════════════════════════════════════════════════════╝

📋 SETUP STEPS:

1. Install dependencies:
   pip install -r requirements.txt

2. Get Groq API key:
   → Visit: https://console.groq.com/
   → Sign up / Login
   → Go to API Keys section
   → Create new key
   → Copy the key

3. Update demo.py:
   → Replace "YOUR_API_KEY_HERE" with your actual key
   → Or set environment variable: export GROQ_API_KEY="your-key"

4. Run the demo:
   python demo.py

5. Run web interface:
   streamlit run app.py

═══════════════════════════════════════════════════════════════

🎯 FOR YOUR PROJECT DEMO:

Option A - Live Demo:
  → Use web interface (streamlit run app.py)
  → Show real-time refinement
  → Display metrics and comparisons

Option B - Pre-recorded Results:
  → Run demos beforehand
  → Save JSON results
  → Load and present during demo

Option C - Hybrid:
  → Show architecture first
  → Run 1 live example
  → Show pre-recorded complex examples

═══════════════════════════════════════════════════════════════

💡 DEMO TIPS:

✓ Prepare 3-4 interesting questions beforehand
✓ Test everything before the actual demo
✓ Have backup JSON results ready
✓ Explain each iteration's improvements
✓ Show the critique process
✓ Highlight quality metrics

═══════════════════════════════════════════════════════════════
""")


if __name__ == "__main__":
    print_instructions()
    
    # Uncomment to run demos after setting API key:
    # demo_basic_usage()
    # demo_comparison()
    # demo_multiple_queries()
