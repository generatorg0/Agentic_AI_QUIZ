"""
Utility functions for summary evaluation
"""
import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


class EvaluationReporter:
    """Generate comprehensive evaluation reports"""
    
    @staticmethod
    def generate_csv_report(results: List[Dict], output_path: str) -> None:
        """Convert evaluation results to CSV format"""
        df_data = []
        for result in results:
            row = {
                'id': result['id'],
                'timestamp': result.get('timestamp', ''),
                'combined_score': result.get('combined_score', 0),
                'rouge_avg': result.get('rouge_avg', 0),
                'semantic_similarity': result.get('semantic_similarity', 0),
                'content_preservation': result.get('content_preservation', 0),
                'length_ratio': result.get('length_ratio', 0),
                'ai_relevance': result.get('ai_evaluation', {}).get('relevance_score', 0),
                'ai_conciseness': result.get('ai_evaluation', {}).get('conciseness_score', 0),
                'ai_coherence': result.get('ai_evaluation', {}).get('coherence_score', 0),
                'ai_factuality': result.get('ai_evaluation', {}).get('factuality_score', 0),
                'ai_completeness': result.get('ai_evaluation', {}).get('completeness_score', 0),
                'ai_overall': result.get('ai_evaluation', {}).get('overall_score', 0),
            }
            df_data.append(row)
        
        df = pd.DataFrame(df_data)
        df.to_csv(output_path, index=False)
        print(f"✅ CSV report saved to: {output_path}")
    
    @staticmethod
    def generate_html_report(results: List[Dict], output_path: str) -> None:
        """Generate an interactive HTML report"""
        df_data = []
        for result in results:
            row = {
                'Summary ID': result['id'],
                'Combined Score': f"{result.get('combined_score', 0):.3f}",
                'ROUGE': f"{result.get('rouge_avg', 0):.3f}",
                'Semantic Similarity': f"{result.get('semantic_similarity', 0):.3f}",
                'AI Relevance (0-10)': f"{result.get('ai_evaluation', {}).get('relevance_score', 0):.1f}",
                'AI Coherence (0-10)': f"{result.get('ai_evaluation', {}).get('coherence_score', 0):.1f}",
            }
            df_data.append(row)
        
        df = pd.DataFrame(df_data)
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Summary Evaluation Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                h1 {{ color: #333; }}
                table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
                th {{ background-color: #4CAF50; color: white; padding: 12px; text-align: left; }}
                td {{ border: 1px solid ddd; padding: 12px; }}
                tr:nth-child(even) {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <h1>Summary Evaluation Report</h1>
            <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>Total Summaries Evaluated: {len(results)}</p>
            {df.to_html(index=False)}
        </body>
        </html>
        """
        
        with open(output_path, 'w') as f:
            f.write(html_content)
        print(f"✅ HTML report saved to: {output_path}")
    
    @staticmethod
    def load_results_from_json(json_path: str) -> List[Dict]:
        """Load evaluation results from JSON file"""
        with open(json_path, 'r') as f:
            data = json.load(f)
        return data.get('detailed_results', [])


class DataLoader:
    """Load evaluation data from various sources"""
    
    @staticmethod
    def load_from_json(file_path: str) -> List[Dict]:
        """Load summary data from JSON file"""
        with open(file_path, 'r') as f:
            return json.load(f)
    
    @staticmethod
    def load_from_csv(file_path: str) -> List[Dict]:
        """Load summary data from CSV file"""
        df = pd.read_csv(file_path)
        return df.to_dict('records')
    
    @staticmethod
    def load_from_text_files(directory: str) -> List[Dict]:
        """Load summaries from text files in a directory"""
        results = []
        path = Path(directory)
        
        for i, txt_file in enumerate(path.glob('*.txt'), 1):
            with open(txt_file, 'r') as f:
                content = f.read()
            results.append({
                'id': txt_file.stem,
                'text': content
            })
        
        return results
