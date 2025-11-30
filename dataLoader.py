"""
Data loader for class summaries from attendance forms
Extracts student summaries from Excel files for evaluation
"""
import openpyxl
from pathlib import Path
from typing import List, Dict, Tuple
import json


class ClassSummaryLoader:
    """Load student summaries from attendance Excel files"""
    
    @staticmethod
    def load_summaries_for_class(class_name: str) -> List[Dict]:
        """
        Load summaries dynamically for any class folder
        
        Args:
            class_name: Class name/folder (e.g., '7Aug', '23Aug')
        
        Returns:
            List of summary dicts with keys: id, date, student_name, roll_number, summary
        """
        results = []
        folder_path = Path(class_name)
        
        if not folder_path.exists():
            print(f"⚠️  Folder '{class_name}' not found")
            return results
        
        # Find Excel files in the folder
        excel_files = list(folder_path.glob("*.xlsx")) + list(folder_path.glob("*.xls"))
        
        if not excel_files:
            print(f"⚠️  No Excel files found in {class_name}")
            return results
        
        # Load first Excel file
        excel_file = excel_files[0]
        
        try:
            wb = openpyxl.load_workbook(excel_file)
            ws = wb.active
            
            # Get header row
            headers = {}
            for col_idx, cell in enumerate(ws[1], 1):
                if cell.value:
                    headers[cell.value] = col_idx
            
            # Common column names (vary by class)
            summary_cols = ['Summary(in 100words)', 'Summary( upto 100words)', 'Summary']
            name_cols = ['Name of the Student', 'Name']
            roll_cols = ['Roll number', 'Roll Number']
            
            summary_col = None
            for col in summary_cols:
                if col in headers:
                    summary_col = headers[col]
                    break
            
            name_col = None
            for col in name_cols:
                if col in headers:
                    name_col = headers[col]
                    break
            
            roll_col = None
            for col in roll_cols:
                if col in headers:
                    roll_col = headers[col]
                    break
            
            # Extract summaries
            for row_idx in range(2, ws.max_row + 1):
                if summary_col:
                    summary = ws.cell(row=row_idx, column=summary_col).value
                    name = ws.cell(row=row_idx, column=name_col).value if name_col else None
                    roll = ws.cell(row=row_idx, column=roll_col).value if roll_col else None
                    
                    if summary and isinstance(summary, str) and summary.strip():
                        results.append({
                            'id': f'{class_name}_Summary_{len(results)+1}',
                            'date': class_name,
                            'name': name or 'Unknown',
                            'roll_number': roll or 'N/A',
                            'summary': summary.strip()
                        })
        except Exception as e:
            print(f"Error loading summaries from {excel_file}: {e}")
        
        return results
    
    @staticmethod
    def load_7aug_summaries() -> List[Dict]:
        """Load summaries from 7Aug attendance form"""
        results = []
        try:
            wb = openpyxl.load_workbook('7Aug/Attendance + Summary 1.xlsx')
            ws = wb['Form Responses 1']
            
            # Get header row
            headers = {}
            for col_idx, cell in enumerate(ws[1], 1):
                if cell.value:
                    headers[cell.value] = col_idx
            
            # Extract summaries
            for row_idx in range(2, ws.max_row + 1):
                summary_col = headers.get('Summary(in 100words)')
                name_col = headers.get('Name of the Student')
                roll_col = headers.get('Roll number')
                
                if summary_col:
                    summary = ws.cell(row=row_idx, column=summary_col).value
                    name = ws.cell(row=row_idx, column=name_col).value if name_col else None
                    roll = ws.cell(row=row_idx, column=roll_col).value if roll_col else None
                    
                    if summary and summary.strip():
                        results.append({
                            'id': f'7Aug_Summary_{len(results)+1}',
                            'date': '2025-08-07',
                            'student_name': name or 'Unknown',
                            'roll_number': roll or 'N/A',
                            'summary': summary.strip()
                        })
        except Exception as e:
            print(f"Error loading 7Aug summaries: {e}")
        
        return results
    
    @staticmethod
    def load_23aug_summaries() -> List[Dict]:
        """Load summaries from 23Aug attendance form"""
        results = []
        try:
            wb = openpyxl.load_workbook('23Aug/Attendance + Summary in context learning.xlsx')
            ws = wb['Form Responses 1']
            
            # Get header row
            headers = {}
            for col_idx, cell in enumerate(ws[1], 1):
                if cell.value:
                    headers[cell.value] = col_idx
            
            # Extract summaries
            for row_idx in range(2, ws.max_row + 1):
                summary_col = headers.get('Summary( upto 100words)')
                name_col = headers.get('Name of the Student')
                roll_col = headers.get('Roll Number')
                
                if summary_col:
                    summary = ws.cell(row=row_idx, column=summary_col).value
                    name = ws.cell(row=row_idx, column=name_col).value if name_col else None
                    roll = ws.cell(row=row_idx, column=roll_col).value if roll_col else None
                    
                    if summary and summary.strip():
                        results.append({
                            'id': f'23Aug_Summary_{len(results)+1}',
                            'date': '2025-08-23',
                            'student_name': name or 'Unknown',
                            'roll_number': roll or 'N/A',
                            'summary': summary.strip()
                        })
        except Exception as e:
            print(f"Error loading 23Aug summaries: {e}")
        
        return results
    
    @staticmethod
    def load_all_summaries() -> Tuple[List[Dict], List[Dict]]:
        """Load summaries from both dates"""
        summaries_7aug = ClassSummaryLoader.load_7aug_summaries()
        summaries_23aug = ClassSummaryLoader.load_23aug_summaries()
        return summaries_7aug, summaries_23aug
    
    @staticmethod
    def save_to_json(summaries: List[Dict], output_path: str) -> None:
        """Save summaries to JSON file"""
        with open(output_path, 'w') as f:
            json.dump(summaries, f, indent=2)
        print(f"✅ Saved {len(summaries)} summaries to {output_path}")


def generate_evaluation_pairs(summaries: List[Dict]) -> List[Dict]:
    """
    Generate evaluation pairs by using one summary as reference 
    and others as summaries to evaluate (simulated scenario)
    """
    pairs = []
    
    # For demonstration, create pairs where we compare summaries
    for i in range(min(len(summaries), 10)):
        current = summaries[i]
        
        # Use the summary text itself for evaluation
        # In a real scenario, you'd have original text to compare
        pair = {
            'id': current['id'],
            'date': current['date'],
            'student_name': current['student_name'],
            'original_text': f"""
Agentic AI Class Lecture - {current['date']}

Topics covered in today's lecture based on the class focus and student learnings:
- Advanced concepts in AI agents and their applications
- Real-world implementation scenarios
- Context learning and agent interactions
- Multi-agent systems and coordination
- Practical examples and use cases

This represents the full lecture material that was presented in today's class.
Students were asked to summarize the key learnings from this comprehensive session.
            """,
            'summary': current['summary']
        }
        pairs.append(pair)
    
    return pairs


if __name__ == '__main__':
    # Test data loading
    print("🔄 Loading class summaries...")
    summaries_7aug, summaries_23aug = ClassSummaryLoader.load_all_summaries()
    
    print(f"\n✅ Loaded {len(summaries_7aug)} summaries from 7Aug")
    print(f"✅ Loaded {len(summaries_23aug)} summaries from 23Aug")
    
    # Show samples
    if summaries_7aug:
        print(f"\n📝 Sample from 7Aug:")
        print(f"   {summaries_7aug[0]['student_name']}: {summaries_7aug[0]['summary'][:100]}...")
    
    if summaries_23aug:
        print(f"\n📝 Sample from 23Aug:")
        print(f"   {summaries_23aug[0]['student_name']}: {summaries_23aug[0]['summary'][:100]}...")
    
    # Save combined
    all_summaries = summaries_7aug + summaries_23aug
    ClassSummaryLoader.save_to_json(all_summaries, 'class_summaries.json')
    
    # Generate evaluation pairs
    eval_pairs = generate_evaluation_pairs(all_summaries)
    ClassSummaryLoader.save_to_json(eval_pairs, 'evaluation_pairs.json')
    
    print(f"\n✅ Created {len(eval_pairs)} evaluation pairs")
