import json
import re
from typing import Dict, List, Tuple, Optional

def extract_boxed_answer(response_text: str, debug: bool = False) -> str:
    """
    Extract the answer from \\boxed{} format in the response text.
    Enhanced to handle multiple formats and extract option letters.
    
    Args:
        response_text: The response text containing \\boxed{ANSWER}
        debug: Whether to print debug information
        
    Returns:
        The extracted answer (preferably single letter) or empty string if not found
    """
    # Pattern to match \\boxed{ANSWER} format
    pattern = r'\\boxed\{([^}]+)\}'
    
    matches = re.findall(pattern, response_text)
    if matches:
        # Get the last match (in case there are multiple)
        raw_answer = matches[-1].strip()
        if debug:
            print(f"Debug: Raw boxed content: '{raw_answer}'")
        
        # Try to extract option letter from the raw answer
        parsed_answer = parse_option_letter(raw_answer)
        if parsed_answer:
            if debug:
                print(f"Debug: Parsed letter: '{parsed_answer}'")
            return parsed_answer
        
        if debug:
            print(f"Debug: Could not parse letter, returning raw: '{raw_answer}'")
        return raw_answer
    
    if debug:
        print("Debug: No boxed content found")
    return ""

def parse_option_letter(answer_text: str) -> Optional[str]:
    """
    Parse option letter from various answer formats.
    
    Args:
        answer_text: The answer text to parse
        
    Returns:
        Single letter option (A-Z) or None if not found
    """
    # Common patterns for multiple choice answers (supporting A-Z)
    patterns = [
        r'^([A-Z])\.',         # "A.", "B.", "H.", etc.
        r'^([A-Z])\s',         # "A ", "B ", "H ", etc.
        r'^([A-Z])$',          # Just "A", "B", "H", etc.
        r'answer\s+is\s+([A-Z])',  # "answer is A"
        r'option\s+([A-Z])',   # "option A"
        r'choice\s+([A-Z])',   # "choice A"
        r'([A-Z])\s*-',        # "A -", "B -", etc.
        r'([A-Z])\s*:',        # "A:", "B:", etc.
        r'([A-Z])\.',          # "H." anywhere in text
        r'\b([A-Z])\b',        # Single letter word boundary
    ]
    
    answer_text_clean = answer_text.strip().upper()
    
    for pattern in patterns:
        match = re.search(pattern, answer_text_clean, re.IGNORECASE)
        if match:
            letter = match.group(1).upper()
            # Ensure it's a valid letter (A-Z)
            if letter.isalpha() and len(letter) == 1:
                return letter
    
    # Fallback: if the answer text is just a single letter
    if len(answer_text_clean) == 1 and answer_text_clean.isalpha():
        return answer_text_clean
    
    return None

def extract_final_answer(response_text: str, debug: bool = False) -> str:
    """
    Extract the final answer using multiple strategies.
    
    Args:
        response_text: The full response text
        debug: Whether to print debug information
        
    Returns:
        The extracted answer
    """
    if debug:
        print(f"Debug: Extracting answer from: {response_text[:100]}...")
    
    # Strategy 1: Try boxed format first
    boxed_answer = extract_boxed_answer(response_text, debug)
    if boxed_answer:
        if debug:
            print(f"Debug: Found boxed answer: '{boxed_answer}'")
        return boxed_answer
    
    # Strategy 2: Look for common answer patterns in the text
    answer_patterns = [
        r'the answer is\s*([A-Z])',
        r'answer:\s*([A-Z])',
        r'final answer\s*:\s*([A-Z])',
        r'therefore,?\s*([A-Z])',
        r'so,?\s*([A-Z])',
        r'thus,?\s*([A-Z])',
        r'correct answer\s*is\s*([A-Z])',
        r'option\s*([A-Z])\s*is\s*correct',
    ]
    
    for pattern in answer_patterns:
        match = re.search(pattern, response_text, re.IGNORECASE)
        if match:
            answer = match.group(1).upper()
            if debug:
                print(f"Debug: Found pattern match: '{answer}' using pattern: {pattern}")
            return answer
    
    if debug:
        print("Debug: No answer found")
    return ""

def debug_sample_extractions(file_path: str, num_samples: int = 3):
    """
    Debug function to test answer extraction on a few samples.
    
    Args:
        file_path: Path to the JSONL file
        num_samples: Number of samples to debug
    """
    print(f"Debugging first {num_samples} samples from {file_path}")
    print("="*80)
    
    with open(file_path, 'r', encoding='utf-8') as file:
        for line_num, line in enumerate(file, 1):
            if line_num > num_samples:
                break
                
            try:
                data = json.loads(line.strip())
                
                # Extract ground truth
                ground_truth = data.get('target', '').strip().upper()
                
                # Extract model prediction from resps
                resps = data.get('resps', [])
                if not resps or not resps[0]:
                    print(f"Sample {line_num}: No response found")
                    continue
                
                # Get the first response text
                response_text = resps[0][0] if isinstance(resps[0], list) else resps[0]
                
                print(f"Sample {line_num}:")
                print(f"Ground truth: {ground_truth}")
                print(f"Response preview: {response_text[:200]}...")
                
                # Extract with debug
                predicted_answer = extract_final_answer(response_text, debug=True)
                print(f"Extracted answer: '{predicted_answer}'")
                print(f"Correct: {predicted_answer == ground_truth}")
                print("-" * 80)
                
            except Exception as e:
                print(f"Error processing sample {line_num}: {e}")
                print("-" * 80)

def process_jsonl_file(file_path: str) -> Dict:
    """
    Process the JSONL file and calculate accuracy.
    Enhanced with better answer extraction and error handling.
    
    Args:
        file_path: Path to the JSONL file
        
    Returns:
        Dictionary containing accuracy results and detailed analysis
    """
    correct = 0
    total = 0
    results = []
    parsing_errors = []
    
    with open(file_path, 'r', encoding='utf-8') as file:
        for line_num, line in enumerate(file, 1):
            try:
                data = json.loads(line.strip())
                
                # Extract ground truth
                ground_truth = data.get('target', '').strip().upper()
                
                # Extract model prediction from resps
                resps = data.get('resps', [])
                if not resps or not resps[0]:
                    parsing_errors.append({
                        'line_num': line_num,
                        'error': 'No response found',
                        'data': data.get('doc', {}).get('id', 'Unknown')
                    })
                    continue
                
                # Get the first response text
                response_text = resps[0][0] if isinstance(resps[0], list) else resps[0]
                
                # Extract the answer using enhanced method
                predicted_answer = extract_final_answer(response_text)
                
                # Normalize answers for comparison
                predicted_answer = predicted_answer.strip().upper()
                
                # Compare with ground truth
                is_correct = predicted_answer == ground_truth
                if is_correct:
                    correct += 1
                
                total += 1
                
                # Store result for detailed analysis
                doc_info = data.get('doc', {})
                result = {
                    'line_num': line_num,
                    'question_id': doc_info.get('id', 'Unknown'),
                    'subject': doc_info.get('subject', 'Unknown'),
                    'ground_truth': ground_truth,
                    'predicted_answer': predicted_answer,
                    'is_correct': is_correct,
                    'question': (doc_info.get('question', '')[:100] + '...' 
                               if len(doc_info.get('question', '')) > 100 
                               else doc_info.get('question', '')),
                    'raw_response': response_text[:200] + '...' if len(response_text) > 200 else response_text
                }
                results.append(result)
                
            except json.JSONDecodeError as e:
                parsing_errors.append({
                    'line_num': line_num,
                    'error': f'JSON decode error: {e}',
                    'data': line[:100] + '...' if len(line) > 100 else line
                })
                continue
            except Exception as e:
                parsing_errors.append({
                    'line_num': line_num,
                    'error': f'Processing error: {e}',
                    'data': str(data.get('doc', {}).get('id', 'Unknown'))
                })
                continue
    
    # Calculate accuracy
    accuracy = correct / total if total > 0 else 0
    
    return {
        'accuracy': accuracy,
        'correct': correct,
        'total': total,
        'results': results,
        'parsing_errors': parsing_errors
    }

def analyze_by_subject(results: List[Dict]) -> Dict:
    """
    Analyze accuracy by subject.
    
    Args:
        results: List of result dictionaries
        
    Returns:
        Dictionary with subject-wise accuracy
    """
    subject_stats = {}
    
    for result in results:
        subject = result['subject']
        if subject not in subject_stats:
            subject_stats[subject] = {'correct': 0, 'total': 0}
        
        subject_stats[subject]['total'] += 1
        if result['is_correct']:
            subject_stats[subject]['correct'] += 1
    
    # Calculate accuracy for each subject
    for subject in subject_stats:
        total = subject_stats[subject]['total']
        correct = subject_stats[subject]['correct']
        subject_stats[subject]['accuracy'] = correct / total if total > 0 else 0
    
    return subject_stats

def analyze_error_patterns(results: List[Dict]) -> Dict:
    """
    Analyze common error patterns in incorrect predictions.
    
    Args:
        results: List of result dictionaries
        
    Returns:
        Dictionary with error pattern analysis
    """
    error_patterns = {
        'empty_predictions': 0,
        'format_issues': 0,
        'wrong_options': {},
        'total_errors': 0
    }
    
    for result in results:
        if not result['is_correct']:
            error_patterns['total_errors'] += 1
            
            if not result['predicted_answer']:
                error_patterns['empty_predictions'] += 1
            elif result['predicted_answer'] not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
                error_patterns['format_issues'] += 1
            else:
                # Track wrong option patterns
                key = f"{result['ground_truth']} -> {result['predicted_answer']}"
                error_patterns['wrong_options'][key] = error_patterns['wrong_options'].get(key, 0) + 1
    
    return error_patterns

def print_results(analysis: Dict):
    """
    Print the analysis results in a formatted way.
    Enhanced with more detailed error analysis.
    
    Args:
        analysis: Dictionary containing analysis results
    """
    print("="*60)
    print("ACCURACY ANALYSIS RESULTS")
    print("="*60)
    
    print(f"Overall Accuracy: {analysis['accuracy']:.4f} ({analysis['correct']}/{analysis['total']})")
    print(f"Percentage: {analysis['accuracy']*100:.2f}%")
    
    # Parsing errors summary
    if analysis['parsing_errors']:
        print(f"\nParsing Errors: {len(analysis['parsing_errors'])}")
        print("First few parsing errors:")
        for error in analysis['parsing_errors'][:3]:
            print(f"  Line {error['line_num']}: {error['error']}")
    
    # Subject-wise analysis
    subject_stats = analyze_by_subject(analysis['results'])
    
    print("\n" + "="*60)
    print("SUBJECT-WISE ACCURACY")
    print("="*60)
    
    for subject, stats in sorted(subject_stats.items(), key=lambda x: x[1]['accuracy'], reverse=True):
        print(f"{subject:20}: {stats['accuracy']:.4f} ({stats['correct']:3}/{stats['total']:3}) - {stats['accuracy']*100:5.2f}%")
    
    # Error pattern analysis
    error_patterns = analyze_error_patterns(analysis['results'])
    
    print("\n" + "="*60)
    print("ERROR PATTERN ANALYSIS")
    print("="*60)
    
    print(f"Total Errors: {error_patterns['total_errors']}")
    print(f"Empty Predictions: {error_patterns['empty_predictions']}")
    print(f"Format Issues: {error_patterns['format_issues']}")
    
    if error_patterns['wrong_options']:
        print("\nMost Common Wrong Option Patterns:")
        sorted_errors = sorted(error_patterns['wrong_options'].items(), 
                             key=lambda x: x[1], reverse=True)
        for pattern, count in sorted_errors[:5]:
            print(f"  {pattern}: {count} times")
    
    # Show some incorrect predictions for debugging
    print("\n" + "="*60)
    print("SAMPLE INCORRECT PREDICTIONS (First 5)")
    print("="*60)
    
    incorrect_count = 0
    for result in analysis['results']:
        if not result['is_correct'] and incorrect_count < 5:
            print(f"ID: {result['question_id']}")
            print(f"Subject: {result['subject']}")
            print(f"Ground Truth: {result['ground_truth']}")
            print(f"Predicted: '{result['predicted_answer']}'")
            print(f"Question: {result['question']}")
            print(f"Raw Response: {result['raw_response']}")
            print("-" * 40)
            incorrect_count += 1

def save_detailed_results(analysis: Dict, output_file: str):
    """
    Save detailed results to a JSON file for further analysis.
    
    Args:
        analysis: Dictionary containing analysis results
        output_file: Path to output JSON file
    """
    output_data = {
        'summary': {
            'accuracy': analysis['accuracy'],
            'correct': analysis['correct'],
            'total': analysis['total'],
            'percentage': analysis['accuracy'] * 100
        },
        'subject_wise': analyze_by_subject(analysis['results']),
        'error_patterns': analyze_error_patterns(analysis['results']),
        'detailed_results': analysis['results'],
        'parsing_errors': analysis['parsing_errors']
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"\nDetailed results saved to: {output_file}")

# Main execution
if __name__ == "__main__":
    # Replace with your actual file path
    file_path = "/home/ma-user/work/haozhe/yiming/lmms-eval/logs_model2/20250813_173838_samples_mmmu_pro_vision_cot.jsonl"
    
    # Debug a few samples first
    print("Debug mode: Analyzing sample extractions...")
    debug_sample_extractions(file_path, num_samples=3)
    
    print("\nProcessing full JSONL file...")
    analysis = process_jsonl_file(file_path)
    print_results(analysis)
    
    # Save detailed results
    output_file = file_path.replace('.jsonl', '_analysis.json')
    save_detailed_results(analysis, output_file)