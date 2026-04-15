# Enhanced Knowledge Graph RAG System

A powerful knowledge graph-based question answering system with LLM integration and advanced visualization capabilities.

## 🌟 Features

### 🧠 **Enhanced Question Answering**
- **Semantic Matching**: Advanced entity matching using sentence transformers
- **Multi-hop Reasoning**: Recursive exploration up to 3 hops deep
- **LLM Integration**: Optional OpenAI-powered question understanding and answer generation
- **Confidence Scoring**: Multi-factor confidence calculation
- **Context-aware**: Intelligent response generation based on retrieved content

### 📊 **Advanced Graph Visualization**
- **Interactive Layouts**: Spring, Circular, Kamada-Kawai, and Random layouts
- **Node Importance**: Dynamic sizing based on centrality measures
- **Relationship Colors**: Different colors for different relationship types
- **Path Highlighting**: Highlight entities from queries and most connected nodes
- **Advanced Statistics**: Graph density, clustering, and centrality metrics

### 🎯 **Enhanced Entity Extraction**
- **Multiple Methods**: spaCy NLP + regex patterns + LLM enhancement
- **Better Classification**: Improved entity type recognition
- **Confidence Scoring**: Entity confidence from multiple sources
- **Deduplication**: Smart entity merging and filtering

### 🤖 **LLM Features** (Optional)
- **Question Enhancement**: LLM analyzes questions for better understanding
- **Answer Generation**: Natural language answers from retrieved content
- **Entity Verification**: LLM confirms and classifies entities
- **Fallback Support**: Works perfectly without API key in basic mode

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip install -r requirements.txt

### Basic Usage (No API Key Required)
```bash
streamlit run app.py
```

### Enhanced Usage (With OpenAI API Key)
1. Set your OpenAI API key:
   - Option 1: Environment variable `OPENAI_API_KEY`
   - Option 2: Enter in the app when prompted

2. Run the application:
```bash
streamlit run app.py
```

## 📁 Supported File Formats

- **PDF**: `.pdf` files using PyPDF2
- **Word**: `.docx` files using python-docx
- **Text**: `.txt` files
- **Multiple Files**: Upload and process multiple documents at once

## 🎨 Interface

### 📊 **Build Graph**
- Text input with real-time processing
- File upload with drag-and-drop support
- Sample documents for quick testing
- Beautiful statistics and visualizations

### 💬 **Ask Questions**
- Enhanced question answering with LLM support
- Sample questions for guidance
- Detailed reasoning paths and context
- Entity summaries and relationships

### 🔍 **Graph Visualization**
- Interactive graph with multiple layouts
- Entity highlighting and path visualization
- Advanced graph analytics and statistics
- Real-time graph exploration

## 🛠️ Technical Stack

- **Backend**: Python with NetworkX, spaCy, Sentence Transformers
- **Frontend**: Streamlit with Plotly for visualizations
- **NLP**: spaCy for entity extraction, OpenAI for LLM features
- **Graph**: NetworkX for knowledge graph construction and analysis
- **Embeddings**: Sentence Transformers for semantic similarity
- **Visualization**: Plotly for interactive graphs and charts

## 📈 Performance

- **Fast Processing**: Optimized entity extraction and graph building
- **Memory Efficient**: Smart caching and resource management
- **Scalable**: Handles large documents and complex graphs
- **Responsive**: Real-time feedback and progress indicators

## 🔧 Configuration

### Environment Variables (Optional)
```bash
OPENAI_API_KEY=your_openai_api_key_here
```

### spaCy Models
The system automatically falls back to regex patterns if spaCy models are not installed:
```bash
# Install spaCy model (recommended)
python -m spacy download en_core_web_sm
```

## 📝️ Development

### Project Structure
```
knowledge-based-RAG/
├── app.py                 # Main Streamlit application
├── knowledge_graph_rag.py  # Core knowledge graph system
├── requirements.txt        # Python dependencies
├── README.md             # This file
└── .gitignore           # Git ignore file
```

### Running Tests
```bash
# Test the system
python test_workflow.py
```

## 🌐 Deployment Options

### 1. **Local Deployment**
```bash
git clone <repository-url>
cd knowledge-based-RAG
pip install -r requirements.txt
streamlit run app.py
```

### 2. **Streamlit Cloud**
1. Push code to GitHub
2. Connect to Streamlit Community Cloud
3. Deploy from repository

### 3. **Docker Deployment**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

### 4. **Heroku Deployment**
```bash
# Install Heroku CLI
heroku create your-app-name
git push heroku main
```

## 🔒 Security

- **API Keys**: Never commit API keys to version control
- **Input Validation**: All user inputs are validated and sanitized
- **Error Handling**: Graceful fallbacks for all failures
- **Privacy**: No data is stored permanently

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Built with ❤️ using advanced NLP and graph technologies**
