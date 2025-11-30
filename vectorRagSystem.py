"""
Dynamic Vector RAG System for Multi-Class Evaluation
Automatically discovers class folders and evaluates student summaries
"""

import os
import json
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# LLM Setup
try:
    import google.generativeai as genai
except ImportError:
    logger.info("Installing google-generativeai...")
    os.system("pip install google-generativeai -q")
    import google.generativeai as genai

# Vector DB Setup
try:
    from langchain_community.vectorstores import Chroma
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_core.documents import Document
except ImportError:
    logger.info("Installing langchain components...")
    os.system("pip install langchain langchain-community langchain-core chromadb sentence-transformers -q")
    from langchain_community.vectorstores import Chroma
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_core.documents import Document

# Document processor
try:
    from docx import Document as DocxDocument
except ImportError:
    logger.info("Installing python-docx...")
    os.system("pip install python-docx -q")
    from docx import Document as DocxDocument

from dotenv import load_dotenv

load_dotenv()


class VectorRAGEvaluator:
    """Vector Database-backed RAG evaluator for any class"""
    
    def __init__(self, transcript_path: str, class_name: str, persist_dir: str = "./vector_dbs"):
        """
        Initialize Vector RAG Evaluator
        
        Args:
            transcript_path: Path to class transcript (.docx or .txt)
            class_name: Name/identifier of the class (e.g., "7Aug", "23Aug")
            persist_dir: Directory to persist vector databases
        """
        self.transcript_path = Path(transcript_path)
        self.class_name = class_name
        self.persist_dir = Path(persist_dir) / class_name
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        
        self.vector_store = None
        self.embeddings = None
        self.transcript_text = None
        
        # Initialize Gemini
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("❌ GOOGLE_API_KEY not found in .env file")
        genai.configure(api_key=api_key)
        self.llm = genai.GenerativeModel('gemini-2.5-flash')
        
        logger.info(f"✅ VectorRAGEvaluator initialized for {class_name}")
    
    def load_transcript(self) -> str:
        """Load transcript from file"""
        if not self.transcript_path.exists():
            raise FileNotFoundError(f"Transcript not found: {self.transcript_path}")
        
        logger.info(f"📄 Loading transcript: {self.transcript_path.name}")
        
        if self.transcript_path.suffix.lower() == '.docx':
            doc = DocxDocument(self.transcript_path)
            text = '\n'.join([para.text for para in doc.paragraphs])
        elif self.transcript_path.suffix.lower() == '.txt':
            with open(self.transcript_path, 'r', encoding='utf-8') as f:
                text = f.read()
        else:
            raise ValueError(f"Unsupported file format: {self.transcript_path.suffix}")
        
        self.transcript_text = text
        word_count = len(text.split())
        logger.info(f"✅ Transcript loaded: {len(text)} chars, {word_count} words")
        
        return text
    
    def create_vector_store(self, force_rebuild: bool = False):
        """Create or load vector database"""
        db_file = self.persist_dir / ".processed"
        
        # Check if already exists
        if db_file.exists() and not force_rebuild:
            logger.info(f"📂 Vector store exists, loading from {self.persist_dir}")
            self._load_vector_store()
            return
        
        if not self.transcript_text:
            self.load_transcript()
        
        logger.info("🔨 Creating vector database...")
        
        # Initialize embeddings
        logger.info("   📦 Loading embeddings model (all-MiniLM-L6-v2)...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        
        # Split text into chunks
        logger.info("   ✂️  Splitting transcript into chunks...")
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100,
            separators=["\n\n", "\n", ".", " ", ""]
        )
        chunks = splitter.split_text(self.transcript_text)
        logger.info(f"   ✅ Created {len(chunks)} chunks")
        
        # Create documents with metadata
        documents = [
            Document(
                page_content=chunk,
                metadata={
                    "source": str(self.transcript_path),
                    "class": self.class_name,
                    "chunk_id": i,
                    "total_chunks": len(chunks)
                }
            )
            for i, chunk in enumerate(chunks)
        ]
        
        # Create and persist vector store
        logger.info(f"   🗄️  Creating Chroma vector store...")
        self.vector_store = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            persist_directory=str(self.persist_dir),
            collection_name=f"class_{self.class_name}"
        )
        self.vector_store.persist()
        
        # Mark as processed
        db_file.touch()
        logger.info(f"✅ Vector database created: {len(chunks)} chunks, persisted to {self.persist_dir}")
    
    def _load_vector_store(self):
        """Internal: Load existing vector store"""
        if not self.embeddings:
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
        
        self.vector_store = Chroma(
            persist_directory=str(self.persist_dir),
            embedding_function=self.embeddings,
            collection_name=f"class_{self.class_name}"
        )
        logger.info(f"✅ Vector store loaded from {self.persist_dir}")
    
    def retrieve_context(self, query: str, k: int = 3) -> Tuple[List[str], List[int]]:
        """
        Retrieve relevant chunks from vector database
        
        Args:
            query: Search query (usually student summary)
            k: Number of chunks to retrieve
        
        Returns:
            Tuple of (context_chunks, chunk_ids)
        """
        if not self.vector_store:
            self._load_vector_store()
        
        results = self.vector_store.similarity_search_with_score(query, k=k)
        
        chunks = [doc.page_content for doc, score in results]
        chunk_ids = [doc.metadata.get('chunk_id', -1) for doc, score in results]
        
        return chunks, chunk_ids
    
    def evaluate_summary(
        self,
        student_summary: str,
        student_name: str = "Student",
        retrieve_k: int = 3
    ) -> Dict[str, Any]:
        """
        Evaluate a student summary using vector RAG
        
        Args:
            student_summary: Summary text to evaluate
            student_name: Name of student
            retrieve_k: Number of relevant chunks to retrieve
        
        Returns:
            Dictionary with evaluation results and scores (0-10)
        """
        logger.info(f"🔍 Retrieving context for {student_name}...")
        
        # Retrieve relevant chunks
        relevant_chunks, chunk_ids = self.retrieve_context(student_summary, k=retrieve_k)
        context = "\n\n---\n\n".join(relevant_chunks)
        
        logger.info(f"   ✅ Retrieved {len(relevant_chunks)} relevant chunks")
        
        # Build evaluation prompt - LENIENT scoring given 5-min writing time + 100-word limit for 90-min class
        prompt = f"""You are an expert summary evaluator. Evaluate this student summary considering:
- Only 5 minutes were given to write this summary
- Summary is limited to 100 words maximum
- The class content is 90+ minutes long
- Therefore, perfection is NOT expected

Based on the class transcript context below, evaluate this student summary LENIENTLY:

CLASS TRANSCRIPT (Relevant Context):
```
{context}
```

STUDENT SUMMARY:
```
{student_summary}
```

Evaluate on these criteria (0-10 scale with lenient scoring):
1. **Relevance** (0-10): Does it address class topics? (High score if any relevant concepts mentioned)
2. **Accuracy** (0-10): Are stated facts correct? (Don't penalize for omissions, only factual errors)
3. **Completeness** (0-10): Covers key ideas? (Full marks for 3-4 main concepts in 100 words)
4. **Clarity** (0-10): Is writing understandable? (High score if readable, grammar not critical)
5. **Conciseness** (0-10): Good use of word limit? (High score if efficiently written without being too brief)

LENIENT SCORING GUIDELINES:
- 7-10: Good effort, captures main ideas, no major errors
- 5-6: Acceptable attempt, covers some key content, minor issues
- 3-4: Minimal effort, captures 1-2 concepts, incomplete but has merit
- 1-2: Very brief/unclear, barely addresses topic
- 0: Blank, unrelated, or unintelligible

IMPORTANT: Focus on WHAT WAS CAPTURED, not what was OMITTED. Given time constraints, penalize only significant gaps.

Return as JSON:
{{
    "relevance_score": <0-10>,
    "accuracy_score": <0-10>,
    "completeness_score": <0-10>,
    "clarity_score": <0-10>,
    "conciseness_score": <0-10>,
    "final_score": <average, 0-10>,
    "strengths": ["<strength1>", "<strength2>"],
    "weaknesses": ["<weakness1>", "<weakness2>"],
    "feedback": "<constructive feedback considering time/word constraints>"
}}"""
        
        logger.info("🤖 Running Gemini evaluation...")
        
        try:
            response = self.llm.generate_content(prompt)
            response_text = response.text
            
            # Parse JSON
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = {"error": "Could not parse response"}
            
            # Add metadata
            result['student_name'] = student_name
            result['class'] = self.class_name
            result['summary_preview'] = student_summary[:100] + "..."
            result['retrieved_chunks'] = len(relevant_chunks)
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Evaluation error: {str(e)}")
            return {
                "error": str(e),
                "student_name": student_name,
                "class": self.class_name
            }
    
    def batch_evaluate(
        self,
        summaries: List[Dict[str, str]],
        retrieve_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Batch evaluate multiple summaries
        
        Args:
            summaries: List of dicts with 'id', 'name', 'summary'
            retrieve_k: Chunks to retrieve per summary
        
        Returns:
            List of evaluation results
        """
        results = []
        
        for i, item in enumerate(summaries, 1):
            name = item.get('name', f"Student_{i}")
            summary = item.get('summary', '')
            summary_id = item.get('id', f"summary_{i}")
            
            logger.info(f"\n[{i}/{len(summaries)}] {name}")
            
            result = self.evaluate_summary(
                student_summary=summary,
                student_name=name,
                retrieve_k=retrieve_k
            )
            result['id'] = summary_id
            results.append(result)
            
            if 'final_score' in result:
                logger.info(f"    ✓ Score: {result['final_score']:.1f}/10")
        
        return results
    
    def get_db_info(self) -> Dict[str, Any]:
        """Get vector database information"""
        return {
            "class": self.class_name,
            "transcript": self.transcript_path.name,
            "persist_dir": str(self.persist_dir),
            "embeddings_model": "sentence-transformers/all-MiniLM-L6-v2",
            "transcript_size_chars": len(self.transcript_text) if self.transcript_text else 0
        }


class DynamicClassEvaluationSystem:
    """Dynamically discover and evaluate all class folders"""
    
    def __init__(self, root_dir: str = "/workspaces/agentic-quiz"):
        """
        Initialize system
        
        Args:
            root_dir: Root directory containing class folders
        """
        self.root_dir = Path(root_dir)
        self.evaluators: Dict[str, VectorRAGEvaluator] = {}
        self.results: Dict[str, List[Dict]] = {}
    
    def discover_classes(self) -> Dict[str, Path]:
        """
        Dynamically discover all class folders with transcripts
        
        Returns:
            Dict of {class_name: transcript_path}
        """
        classes = {}
        
        # Look for folders with transcripts
        for folder in self.root_dir.iterdir():
            if not folder.is_dir() or folder.name.startswith('.'):
                continue
            
            # Find transcript files
            transcripts = list(folder.glob("*[Tt]ranscript*.docx")) + \
                         list(folder.glob("*[Tt]ranscript*.txt"))
            
            if transcripts:
                classes[folder.name] = transcripts[0]
                logger.info(f"✅ Found class: {folder.name} → {transcripts[0].name}")
        
        return classes
    
    def initialize_evaluators(self, force_rebuild: bool = False):
        """Initialize evaluators for all discovered classes"""
        classes = self.discover_classes()
        
        if not classes:
            logger.warning("⚠️  No classes found with transcripts")
            return
        
        logger.info(f"\n🚀 Initializing evaluators for {len(classes)} classes...\n")
        
        for class_name, transcript_path in classes.items():
            try:
                evaluator = VectorRAGEvaluator(
                    transcript_path=str(transcript_path),
                    class_name=class_name
                )
                evaluator.load_transcript()
                evaluator.create_vector_store(force_rebuild=force_rebuild)
                self.evaluators[class_name] = evaluator
            except Exception as e:
                logger.error(f"❌ Failed to initialize {class_name}: {str(e)}")
    
    def evaluate_class(
        self,
        class_name: str,
        summaries: List[Dict[str, str]],
        retrieve_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Evaluate summaries for a specific class
        
        Args:
            class_name: Name of the class
            summaries: List of summaries to evaluate
            retrieve_k: Chunks to retrieve per summary
        
        Returns:
            List of evaluation results
        """
        if class_name not in self.evaluators:
            raise ValueError(f"Class '{class_name}' not initialized")
        
        logger.info(f"\n{'='*80}")
        logger.info(f"📊 EVALUATING {class_name} CLASS")
        logger.info(f"{'='*80}\n")
        
        evaluator = self.evaluators[class_name]
        results = evaluator.batch_evaluate(summaries, retrieve_k=retrieve_k)
        
        self.results[class_name] = results
        return results
    
    def save_results(self, class_name: str, output_dir: str = "."):
        """Save evaluation results to JSON"""
        if class_name not in self.results:
            logger.warning(f"No results for {class_name}")
            return
        
        output_path = Path(output_dir) / f"vectorrag_results_{class_name}.json"
        
        output_data = {
            "metadata": {
                "evaluation_date": datetime.now().isoformat(),
                "class": class_name,
                "total_evaluated": len(self.results[class_name]),
                "approach": "Vector RAG with Chroma",
                "model": "gemini-2.5-flash",
                "embeddings_model": "all-MiniLM-L6-v2"
            },
            "results": self.results[class_name]
        }
        
        with open(output_path, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        logger.info(f"✅ Results saved: {output_path}")
        return output_path
    
    def get_summary_stats(self, class_name: str) -> Dict[str, Any]:
        """Get statistics for a class evaluation"""
        if class_name not in self.results:
            return {}
        
        results = self.results[class_name]
        scores = [r.get('final_score', 0) for r in results if 'final_score' in r]
        
        if not scores:
            return {}
        
        import statistics
        return {
            "class": class_name,
            "total_evaluated": len(results),
            "average_score": sum(scores) / len(scores),
            "max_score": max(scores),
            "min_score": min(scores),
            "std_dev": statistics.stdev(scores) if len(scores) > 1 else 0,
            "median": statistics.median(scores)
        }


if __name__ == "__main__":
    # Example usage
    system = DynamicClassEvaluationSystem()
    system.initialize_evaluators()
