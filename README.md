# 🤖 Agentic Classroom Summary Evaluator

> **Intelligent AI-powered system for evaluating student classroom summaries using advanced vector RAG technology**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange.svg)](https://jupyter.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)]()

## 🎯 Overview

The Agentic Classroom Summary Evaluator is a cutting-edge educational assessment tool that leverages:

- **Vector RAG (Retrieval-Augmented Generation)** for context-aware evaluation
- **Google Gemini AI** for intelligent scoring and feedback
- **Chroma Vector Database** for semantic similarity search
- **Automated Data Processing** for seamless workflow integration

### Key Features

✨ **Intelligent Evaluation**: AI-powered scoring with detailed feedback
📊 **Comprehensive Analytics**: Rich visualizations and performance metrics
🔄 **Automated Workflow**: End-to-end processing from transcript to results
💾 **Persistent Storage**: Reusable vector databases for efficiency
🎨 **Interactive Reports**: Dynamic visualizations and exportable results

## 🚀 Quick Start

### Prerequisites

```bash
# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables
echo "GOOGLE_API_KEY=your_gemini_api_key" > .env
```

### Run Evaluation

```bash
# Launch the interactive evaluation system
jupyter notebook summaryEvaluation22bec018.ipynb
```

Execute all cells sequentially to:
1. 🔍 Auto-discover class folders
2. 🗂️ Load transcripts and summaries
3. ⚙️ Initialize vector databases
4. 🤖 Evaluate with AI
5. 📈 Generate comprehensive reports

## 🏗️ Architecture

```mermaid
graph TD
    A[Class Transcripts] --> B[Vector Database]
    C[Student Summaries] --> D[RAG System]
    B --> D
    D --> E[Gemini AI Evaluator]
    E --> F[Scored Results]
    F --> G[Analytics Dashboard]
```

### Component Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **AI Model** | Google Gemini 2.5-Flash | Advanced language understanding |
| **Embeddings** | all-MiniLM-L6-v2 | Semantic text vectorization |
| **Vector Store** | ChromaDB | Efficient similarity search |
| **Processing** | LangChain | Text chunking and retrieval |
| **Interface** | Jupyter Notebook | Interactive evaluation |

## 📁 Project Structure

```
📦 agentic-classroom-summary-evaluator/
├── 📄 README.md                          # You are here
├── 📊 summaryEvaluation22bec018.ipynb    # Main evaluation notebook
├── 🔧 vectorRagSystem.py                 # Core RAG implementation
├── 📁 dataLoader.py                      # Data processing utilities
├── ⚙️ requirements.txt                   # Python dependencies
│
├── 📚 vector_dbs/                        # Persistent vector stores
│   ├── 7Aug/                            # Class-specific embeddings
│   └── 23Aug/
│
├── 📊 Results & Analytics/
│   ├── gradedResults7Aug22bec018.json    # Evaluation results
│   ├── ragEvaluationResults7aug.json     # RAG metrics
│   └── classSummaries.json               # Student data
│
└── 📂 Class Data/
    ├── 7Aug/                             # Class folder structure
    │   ├── *Transcript*.docx             # Lecture transcript
    │   └── *.xlsx                        # Student summaries
    └── 23Aug/
```

## 🎯 Evaluation Methodology

### Scoring Framework (0-10 Scale)

| Criteria | Weight | Description |
|----------|--------|-------------|
| **📍 Relevance** | 20% | Alignment with class topics |
| **✅ Accuracy** | 25% | Factual correctness vs transcript |
| **📋 Completeness** | 20% | Coverage of key concepts |
| **✨ Clarity** | 20% | Writing quality and structure |
| **⚡ Conciseness** | 15% | Efficient use of word limit |

### Intelligent Context Retrieval

The system uses semantic similarity to retrieve the most relevant transcript segments for each summary, ensuring:

- **Context-Aware Scoring**: Evaluations based on actual lecture content
- **Precision Targeting**: Focus on specific topics mentioned in summaries
- **Comprehensive Coverage**: Multiple relevant chunks for thorough assessment

## 📊 Analytics & Reporting

### Performance Metrics

```python
# Sample performance data
{
    "class_average": 7.8,
    "score_distribution": {
        "9-10": 15,  # Excellent
        "7-8": 45,   # Good
        "5-6": 30,   # Satisfactory
        "3-4": 8,    # Needs improvement
        "0-2": 2     # Insufficient
    },
    "evaluation_time": "~26s per summary"
}
```

### Visual Analytics

The system generates rich visualizations including:

- 📈 Score distribution histograms
- 🎯 Criteria-wise performance radar charts
- 📊 Class comparison analytics
- 🔄 Temporal performance trends

## 🛠️ Advanced Configuration

### Customizing Evaluation Parameters

```python
# In the evaluation notebook
EVALUATION_CONFIG = {
    "retrieve_k": 3,              # Context chunks per summary
    "num_samples": None,          # None = all summaries
    "evaluation_mode": "strict",  # or "lenient"
    "export_format": "json"       # json, csv, xlsx
}
```

### Adding New Classes

1. **Create Class Folder**: `mkdir YYYY-MM-DD` or `DDMon`
2. **Add Required Files**:
   - Transcript: `*Transcript*.docx`
   - Summaries: `*.xlsx` with columns:
     - `Name of the Student` / `Name`
     - `Roll number` / `Roll Number`
     - `Summary(in 100words)` / `Summary`

3. **Run Evaluation**: System auto-discovers new classes

## 🔧 API Reference

### Core Classes

```python
from vectorRagSystem import DynamicClassEvaluationSystem
from dataLoader import ClassSummaryLoader

# Initialize evaluation system
system = DynamicClassEvaluationSystem()
system.initialize_evaluators()

# Load summaries for specific class
summaries = ClassSummaryLoader.load_summaries_for_class('7Aug')

# Evaluate with custom parameters
results = system.evaluate_class(
    class_name='7Aug',
    summaries=summaries,
    retrieve_k=3
)
```

## 📈 Performance Benchmarks

| Operation | Time | Scalability |
|-----------|------|-------------|
| System initialization | ~10s | One-time setup |
| Vector DB creation | ~15s | Per class, cached |
| Single evaluation | ~26s | Linear scaling |
| Batch processing (50) | ~22 min | Parallel optimized |

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support & Troubleshooting

### Common Issues

**Vector DB Initialization Failed**
```bash
# Solution: Ensure proper file structure
ls 7Aug/  # Should show .docx and .xlsx files
```

**API Rate Limiting**
```bash
# Solution: Implement exponential backoff
# Built-in retry mechanism handles temporary failures
```

**Memory Issues with Large Datasets**
```python
# Solution: Use batch processing
NUM_SAMPLES_PER_CLASS = 10  # Process in smaller batches
```

### Getting Help

- 📧 **Email**: [support@agenticevaluator.com](mailto:support@agenticevaluator.com)
- 💬 **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- 📚 **Documentation**: [Wiki](https://github.com/your-repo/wiki)

---

<div align="center">
</div>