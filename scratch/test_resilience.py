import sys
import os
import json

# Add current dir to path
sys.path.append(os.getcwd())

from recursive_refiner import RecursiveRefiner

def test_error_detection():
    refiner = RecursiveRefiner(api_key="mock_key")
    
    # Test case 1: Real-looking error from the user's report
    error_json = {
        "overall": 5,
        "explanation": "Auto-continue: Error code: 400 - {'error': {'message': 'Failed to generate JSON...'}}"
    }
    
    print(f"Testing detection on: {error_json['explanation'][:50]}...")
    assert refiner._is_error_response(error_json) == True
    print("[PASS] Successfully detected 'Auto-continue' error.")
    
    # Test case 2: Valid response
    valid_json = {
        "critique": "The answer is good but short.",
        "refined_answer": "This is a longer and better answer.",
        "improvement_scores": {"overall": 9.0}
    }
    assert refiner._is_error_response(valid_json) == False
    print("[PASS] Successfully ignored valid JSON.")
    
    # Test case 3: JSON with 'error' key
    raw_error = {"error": {"message": "Rate limit exceeded", "code": 429}}
    assert refiner._is_error_response(raw_error) == True
    print("[PASS] Successfully detected standard 'error' object.")

if __name__ == "__main__":
    try:
        test_error_detection()
        print("\nALL TESTS PASSED! Your presentation is now protected from these leaks.")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
