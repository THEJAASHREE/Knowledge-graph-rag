"""
Enhanced Knowledge Graph RAG Web Application
Beautiful UI with original simple backend (no LLM)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
import sys
import os
import time
from io import StringIO
import PyPDF2
from docx import Document
import warnings
warnings.filterwarnings("ignore")

# Add path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import original knowledge graph system
try:
    from knowledge_graph_rag import KnowledgeGraphRAG
    SYSTEM_AVAILABLE = True
except ImportError:
    st.error("Could not import KnowledgeGraphRAG. Please ensure knowledge_graph_rag.py is in same directory.")
    st.stop()

# Page config
st.set_page_config(
    page_title="Enhanced Knowledge Graph RAG",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS for beautiful UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        border-radius: 10px;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
    }
    
    .answer-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
    }
    
    .high-confidence {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    }
    
    .medium-confidence {
        background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
    }
    
    .low-confidence {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        margin: 0.5rem;
        border: none;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        transform: translateY(-2px);
        box-shadow: 0 8px 12px rgba(0, 0, 0, 0.15);
    }
    
    .sample-question {
        background: linear-gradient(135deg, #f0f8ff 0%, #e6f3ff 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        cursor: pointer;
        border-left: 4px solid #667eea;
        transition: all 0.3s ease;
        border: 1px solid #e0e7ff;
    }
    
    .sample-question:hover {
        background: linear-gradient(135deg, #e6f3ff 0%, #d9e6ff 100%);
        border-left-color: #764ba2;
        transform: translateX(5px);
    }
    
    .success-message {
        background: linear-gradient(135deg, #56ab2f 0%, #a8e063 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
        font-weight: bold;
    }
    
    .warning-message {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
    }
    
    .info-message {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

def read_pdf(uploaded_file):
    """Read PDF file content"""
    try:
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return None

def read_word(uploaded_file):
    """Read Word document content"""
    try:
        doc = Document(uploaded_file)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        st.error(f"Error reading Word document: {e}")
        return None

def visualize_graph(rag_system, show_labels=True, layout_algorithm="Spring", node_size=20, highlight_entities=None):
    """Enhanced graph visualization with clustering and interactive features"""
    if not rag_system or not rag_system.graph.number_of_nodes():
        st.warning("No graph to visualize")
        return
    
    # Convert to undirected for visualization
    G = rag_system.graph.to_undirected()
    
    # Enhanced layout selection with clustering
    if layout_algorithm == "Spring":
        # Use spring layout with better parameters for clustering
        pos = nx.spring_layout(G, k=3, iterations=100, seed=42, weight='weight')
    elif layout_algorithm == "Circular":
        pos = nx.circular_layout(G)
    elif layout_algorithm == "Kamada-Kawai":
        pos = nx.kamada_kawai_layout(G, weight='weight')
    else:  # Random
        pos = nx.random_layout(G, seed=42)
    
    # Enhanced color mapping with gradients
    color_map = {
        'PERSON': '#FF6B6B',
        'ORG': '#4ECDC4', 
        'GPE': '#45B7D1',
        'PRODUCT': '#FFEAA7',
        'EVENT': '#FD79A8',
        'CONCEPT': '#96CEB4',
        'UNKNOWN': '#95A5A6'
    }
    
    # Calculate node importance for sizing
    node_importance = {}
    degree_centrality = nx.degree_centrality(G)
    betweenness_centrality = nx.betweenness_centrality(G)
    
    for node in G.nodes():
        # Combine different centrality measures
        importance = (degree_centrality.get(node, 0) * 0.5 + 
                     betweenness_centrality.get(node, 0) * 0.3 +
                     rag_system.graph.nodes[node].get('occurrences', 1) * 0.2)
        node_importance[node] = importance
    
    # Normalize importance for node sizing
    max_importance = max(node_importance.values()) if node_importance else 1
    node_sizes = {}
    for node, importance in node_importance.items():
        # Scale node size based on importance
        normalized_size = (importance / max_importance) * 30 + 10  # Range: 10-40
        node_sizes[node] = normalized_size
    
    # Enhanced edges with relationship-based styling
    edge_x = []
    edge_y = []
    edge_info = []
    edge_colors = []
    edge_widths = []
    
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        
        # Get edge info
        edge_data = rag_system.graph[edge[0]][edge[1]]
        relation = edge_data.get('relation', 'RELATED')
        confidence = edge_data.get('confidence', 0.0)
        weight = edge_data.get('weight', 1)
        
        # Edge styling based on relationship type and confidence
        relation_colors = {
            'FOUNDED': '#FF6B6B',
            'LOCATED_IN': '#45B7D1',
            'WORKS_FOR': '#4ECDC4',
            'IS_A': '#96CEB4',
            'USES': '#FFEAA7',
            'RELATED': '#95A5A6'
        }
        
        edge_color = relation_colors.get(relation, '#95A5A6')
        edge_width = max(1, min(8, confidence * 10))  # Width: 1-8 based on confidence
        
        edge_colors.append(edge_color)
        edge_widths.append(edge_width)
        
        edge_info.append(f"{edge[0]} → {edge[1]}<br>Relation: {relation}<br>Confidence: {confidence:.1%}<br>Weight: {weight}")
    
    # Create edge traces with different colors for different relationship types
    edge_traces = []
    unique_relations = set()
    for edge in G.edges():
        edge_data = rag_system.graph[edge[0]][edge[1]]
        relation = edge_data.get('relation', 'RELATED')
        unique_relations.add(relation)
    
    for relation in unique_relations:
        relation_edge_x = []
        relation_edge_y = []
        
        for edge in G.edges():
            edge_data = rag_system.graph[edge[0]][edge[1]]
            if edge_data.get('relation', 'RELATED') == relation:
                x0, y0 = pos[edge[0]]
                x1, y1 = pos[edge[1]]
                relation_edge_x.extend([x0, x1, None])
                relation_edge_y.extend([y0, y1, None])
        
        if relation_edge_x:
            edge_traces.append(go.Scatter(
                x=relation_edge_x, y=relation_edge_y,
                line=dict(width=3, color=relation_colors.get(relation, '#95A5A6')),
                hoverinfo='none',
                mode='lines',
                name=relation,
                showlegend=True
            ))
    
    # Enhanced nodes with better styling
    node_x = []
    node_y = []
    node_text = []
    node_info = []
    node_colors = []
    node_sizes_list = []
    node_symbols = []
    
    # Check if entities should be highlighted
    highlight_set = set(highlight_entities or [])
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        
        # Get node info
        node_data = rag_system.graph.nodes[node]
        display_text = node_data.get('text', node)
        node_type = node_data.get('type', 'UNKNOWN')
        occurrences = node_data.get('occurrences', 0)
        
        node_text.append(display_text)
        
        # Enhanced hover information
        neighbors = list(G.neighbors(node))
        neighbor_info = f"<br>Connected to: {', '.join(neighbors[:5])}" if neighbors else ""
        
        node_info.append(
            f"Entity: {display_text}<br>"
            f"Type: {node_type}<br>"
            f"Occurrences: {occurrences}<br>"
            f"Connections: {len(neighbors)}<br>"
            f"Importance: {node_importance[node]:.2f}"
            f"{neighbor_info}"
        )
        
        # Node styling
        base_color = color_map.get(node_type, '#95A5A6')
        
        # Highlight specified entities
        if node in highlight_set:
            node_colors.append('#FFD700')  # Gold for highlighted
            node_symbols.append('star')
        else:
            node_colors.append(base_color)
            node_symbols.append('circle')
        
        node_sizes_list.append(node_sizes[node])
    
    # Determine mode based on show_labels
    mode = 'markers+text' if show_labels else 'markers'
    
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode=mode,
        text=node_text if show_labels else None,
        textposition="top center",
        textfont=dict(color='black', size=10, family='Arial'),
        hoverinfo='text',
        hovertext=node_info,
        marker=dict(
            size=node_sizes_list,
            color=node_colors,
            line=dict(width=2, color='white'),
            symbol=node_symbols,
            opacity=0.8,
            cmin=0,
            cmax=max(node_importance.values()) if node_importance else 1,
            colorbar=dict(
                title="Node Importance",
                thicknessmode="pixels",
                thickness=20,
                lenmode="pixels",
                len=300,
                yanchor="middle",
                y=0.5
            )
        )
    )
    
    # Create enhanced figure with better layout
    fig = go.Figure(data=edge_traces + [node_trace])
    fig.update_layout(
        title={
            'text': "Enhanced Interactive Knowledge Graph Visualization",
            'x': 0.5,
            'xanchor': 'center',
            'y': 0.95,
            'yanchor': 'top',
            'font': {'size': 24, 'color': '#667eea'}
        },
        showlegend=True,
        legend=dict(
            x=0.02,
            y=0.98,
            bgcolor='rgba(255,255,255,0.8)',
            bordercolor='black',
            borderwidth=1
        ),
        hovermode='closest',
        margin=dict(b=20, l=5, r=5, t=80),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=700,
        plot_bgcolor='rgba(248, 249, 250, 0.8)',
        paper_bgcolor='white',
        # Add interactive features
        dragmode='pan',
        hoverdistance=20,
        spikedistance=20
    )
    
    # Add better interactivity
    fig.update_traces(
        hoverlabel=dict(
            bgcolor="white",
            font_size=12,
            font_family="Arial"
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Add graph statistics below the visualization
    if st.checkbox("📊 Show Advanced Graph Statistics", key="show_advanced_stats"):
        st.markdown("#### 📈 Advanced Graph Analytics")
        
        # Calculate and display advanced metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📊 Density", f"{nx.density(G):.3f}")
        
        with col2:
            st.metric("🔗 Avg. Clustering", f"{nx.average_clustering(G):.3f}")
        
        with col3:
            st.metric("🌐 Connected Components", nx.number_connected_components(G))
        
        with col4:
            st.metric("📏 Avg. Path Length", f"{nx.average_shortest_path_length(G) if nx.is_connected(G) else 'N/A'}")
        
        # Show most important entities
        st.markdown("#### 🌟 Most Important Entities")
        important_entities = sorted(node_importance.items(), key=lambda x: x[1], reverse=True)[:10]
        
        for entity, importance in important_entities:
            entity_data = rag_system.graph.nodes[entity]
            st.markdown(f"**{entity_data.get('text', entity)}** - Importance: {importance:.3f} ({entity_data.get('type', 'UNKNOWN')})")

# Initialize session state
if 'rag_system' not in st.session_state:
    st.session_state.rag_system = None
if 'graph_built' not in st.session_state:
    st.session_state.graph_built = False
if 'documents_processed' not in st.session_state:
    st.session_state.documents_processed = 0
if 'last_query_result' not in st.session_state:
    st.session_state.last_query_result = None
if 'question_input' not in st.session_state:
    st.session_state.question_input = ""

# Main header with gradient
st.markdown('<div class="main-header">Enhanced Knowledge Graph RAG</div>', unsafe_allow_html=True)

# Sidebar with enhanced design
with st.sidebar:
    st.markdown("### 🎛️ Configuration")
    
    # System status
    if st.session_state.graph_built:
        st.markdown('<div class="success-message">✅ Graph Built</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="info-message">📊 Ready to Build</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### 📋 About")
    st.info("""
    **Enhanced Knowledge Graph RAG**
    
    This system extracts entities and relationships from your documents to build an interactive knowledge graph.
    
    **Features:**
    - 📄 Multiple document formats (PDF, Word, Text)
    - 🧠 Smart entity extraction
    - 🔗 Relationship detection
    - 💬 Question answering
    - 📊 Beautiful visualizations
    - 🎨 Enhanced UI design
    """)

# Navigation with beautiful styling
st.markdown("---")
page = st.selectbox(
    "🧭 Choose a page", 
    ["📊 Build Graph", "💬 Ask Questions", "🔍 Graph Visualization", "ℹ️ About"], 
    index=0,
    format_func=lambda x: x.split(' ', 1)[1] if ' ' in x else x
)

# Build Graph Page
if page == "📊 Build Graph":
    st.markdown("### 📊 Build Enhanced Knowledge Graph")
    
    # Initialize system if needed
    if st.session_state.rag_system is None:
        # Get OpenAI API key from user or environment
        openai_api_key = st.text_input("🔑 OpenAI API Key (optional for LLM features)", 
                                    type="password", 
                                    help="Enter your OpenAI API key to enable LLM-powered question answering and enhanced entity extraction. Leave blank to use basic features only.")
        
        if st.button("🚀 Initialize System", type="primary"):
            with st.spinner("Initializing enhanced system..."):
                if openai_api_key or os.getenv('OPENAI_API_KEY'):
                    try:
                        st.session_state.rag_system = KnowledgeGraphRAG(use_gpu=False, openai_api_key=openai_api_key)
                        if st.session_state.rag_system.use_llm:
                            st.success("🤖 LLM features enabled! Enhanced question answering and entity extraction available.")
                        else:
                            st.warning("⚠️ LLM features disabled. Check your API key.")
                    except Exception as e:
                        st.error(f"⚠️ Error initializing system: {e}")
                        st.session_state.rag_system = KnowledgeGraphRAG(use_gpu=False)
                else:
                    st.session_state.rag_system = KnowledgeGraphRAG(use_gpu=False)
                    st.info("ℹ️ Running in basic mode. Add OpenAI API key for enhanced features.")
                st.rerun()
    
    # Beautiful input methods
    st.markdown("#### 📁 Input Documents")
    
    input_method = st.radio(
        "Choose input method:",
        ["✍️ Text Input", "📁 File Upload", "📚 Sample Documents"],
        index=0
    )
    
    documents = []
    
    if input_method == "✍️ Text Input":
        text_input = st.text_area(
            "Enter your text:", 
            height=200, 
            placeholder="Paste your documents here... The system will extract entities and relationships automatically."
        )
        
        if st.button("🚀 Process Text", type="primary"):
            if text_input.strip():
                documents = [text_input.strip()]
                st.markdown('<div class="success-message">✅ Text processed successfully!</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="warning-message">⚠️ Please enter some text.</div>', unsafe_allow_html=True)
    
    elif input_method == "📁 File Upload":
        uploaded_files = st.file_uploader(
            "📁 Upload documents",
            type=['txt', 'pdf', 'docx'],
            accept_multiple_files=True,
            help="Upload PDF, Word, or text files"
        )
        
        if st.button("🚀 Process Files", type="primary"):
            if uploaded_files:
                for uploaded_file in uploaded_files:
                    if uploaded_file.type == "text/plain":
                        stringio = StringIO(uploaded_file.getvalue().decode("utf-8"))
                        text = stringio.read()
                        documents.append(text)
                    elif uploaded_file.type == "application/pdf":
                        text = read_pdf(uploaded_file)
                        if text:
                            documents.append(text)
                    elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                        text = read_word(uploaded_file)
                        if text:
                            documents.append(text)
                st.markdown(f'<div class="success-message">✅ {len(documents)} files processed successfully!</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="warning-message">⚠️ Please upload at least one file.</div>', unsafe_allow_html=True)
    
    elif input_method == "📚 Sample Documents":
        sample_docs = [
            "Elon Musk founded SpaceX in 2002. SpaceX is a private aerospace manufacturer and space transport services company headquartered in Hawthorne, California.",
            "Steve Jobs co-founded Apple Computer in 1976. Apple is headquartered in Cupertino, California and designs consumer electronics.",
            "Machine learning is a subset of artificial intelligence that enables systems to learn from data without being explicitly programmed.",
            "The Internet is a global network of interconnected computer networks that use the Internet protocol suite to communicate."
        ]
        
        if st.button("🚀 Load Sample Documents", type="primary"):
            documents = sample_docs
            st.markdown('<div class="success-message">✅ Sample documents loaded!</div>', unsafe_allow_html=True)
    
    # Build graph with beautiful feedback
    if documents:
        # Check if system is initialized
        if st.session_state.rag_system is None:
            st.markdown('<div class="warning-message">⚠️ Please initialize the system first!</div>', unsafe_allow_html=True)
            st.info("Click the '🚀 Initialize System' button above to start.")
        else:
            with st.spinner("🔄 Building enhanced knowledge graph..."):
                start_time = time.time()
                
                try:
                    st.session_state.rag_system.build_graph(documents)
                    st.session_state.graph_built = True
                    st.session_state.documents_processed = len(documents)
                    
                    build_time = time.time() - start_time
                    
                    st.markdown(f'<div class="success-message">✅ Knowledge graph built successfully in {build_time:.2f} seconds!</div>', unsafe_allow_html=True)
                    
                    # Show beautiful statistics
                    stats = st.session_state.rag_system.get_graph_statistics()
                    
                    st.markdown("#### 📈 Graph Statistics")
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                        st.metric("📊 Entities", stats.get('num_nodes', 0))
                        st.markdown('</div>', unsafe_allow_html=True)
                    with col2:
                        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                        st.metric("🔗 Relationships", stats.get('num_edges', 0))
                        st.markdown('</div>', unsafe_allow_html=True)
                    with col3:
                        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                        st.metric("📄 Documents", st.session_state.documents_processed)
                        st.markdown('</div>', unsafe_allow_html=True)
                    with col4:
                        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                        st.metric("📊 Density", f"{stats.get('density', 0):.3f}")
                        st.markdown('</div>', unsafe_allow_html=True)
                
                # Show entity type distribution
                    if stats.get('entity_types'):
                        st.markdown("#### 🎨 Entity Type Distribution")
                        entity_types = stats['entity_types']
                        df_types = pd.DataFrame(list(entity_types.items()), columns=['Type', 'Count'])
                        fig = px.bar(df_types, x='Type', y='Count', title="Entity Types Distribution", 
                                    color_discrete_map={'PERSON': '#FF6B6B', 'ORG': '#4ECDC4', 'GPE': '#45B7D1', 
                                                         'PRODUCT': '#FFEAA7', 'EVENT': '#FD79A8', 'CONCEPT': '#96CEB4', 'UNKNOWN': '#95A5A6'})
                        fig.update_layout(showlegend=False)
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Show relationship type distribution
                    if stats.get('relationship_types'):
                        st.markdown("#### 🔗 Relationship Type Distribution")
                        rel_types = stats['relationship_types']
                        df_rels = pd.DataFrame(list(rel_types.items()), columns=['Type', 'Count'])
                        fig = px.pie(df_rels, values='Count', names='Type', title="Relationship Types Distribution")
                        st.plotly_chart(fig, use_container_width=True)
                
                except Exception as e:
                    st.markdown(f'<div class="warning-message">⚠️ Error building knowledge graph: {e}</div>', unsafe_allow_html=True)

# Ask Questions Page
elif page == "💬 Ask Questions":
    st.markdown("### 💬 Enhanced Question Answering")
    
    if not st.session_state.graph_built or not st.session_state.rag_system:
        st.markdown('<div class="warning-message">⚠️ Please build a knowledge graph first!</div>', unsafe_allow_html=True)
        st.info("Go to the 'Build Graph' page to create your knowledge graph.")
    else:
        # Show LLM status
        if st.session_state.rag_system.use_llm:
            st.markdown('<div class="success-message">🤖 LLM Enhanced Question Answering Active</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-message">📊 Basic Question Answering (Add OpenAI API key for LLM features)</div>', unsafe_allow_html=True)
        
        # Beautiful sample questions
        st.markdown("#### 💡 Sample Questions")
        sample_questions = [
            "What did Elon Musk found?",
            "Where is Apple located?",
            "What is machine learning?",
            "Who founded Apple?",
            "What companies are mentioned?",
            "What are the main concepts?",
            "How many entities were found?"
        ]
        
        cols = st.columns(2)
        for i, question in enumerate(sample_questions):
            with cols[i % 2]:
                if st.button(question, key=f"sample_{i}", help="Click to use this question"):
                    st.session_state.question_input = question
        
        # Beautiful question input
        st.markdown("#### ❓ Ask Your Question")
        question = st.text_input(
            "Enter your question:",
            value=st.session_state.question_input,
            placeholder="Ask anything about your documents... Try sample questions above!",
            help="Ask questions about entities, relationships, or concepts in your documents"
        )
        
        col1, col2 = st.columns([1, 3])
        with col1:
            ask_button = st.button("🚀 Ask Question", type="primary", use_container_width=True)
        with col2:
            clear_button = st.button("🗑️ Clear", use_container_width=True)
        
        if clear_button:
            st.session_state.question_input = ""
            st.session_state.last_query_result = None
            st.rerun()
        
        if ask_button:
            if question:
                st.session_state.question_input = question
                with st.spinner("🤔 Processing your question..."):
                    try:
                        result = st.session_state.rag_system.answer_question(question)
                        
                        # Store result
                        st.session_state.last_query_result = result
                        
                        # Beautiful answer display
                        confidence = result.get('confidence', 0.0)
                        llm_enhanced = result.get('llm_enhanced', False)
                        
                        # Determine confidence class
                        if confidence >= 0.7:
                            confidence_class = "high-confidence"
                        elif confidence >= 0.4:
                            confidence_class = "medium-confidence"
                        else:
                            confidence_class = "low-confidence"
                        
                        st.markdown(f'<div class="answer-card {confidence_class}">', unsafe_allow_html=True)
                        st.markdown(f"### 💬 Answer")
                        st.markdown(f"**{result['answer']}**")
                        
                        # Show enhancement status
                        if llm_enhanced:
                            st.markdown("**🤖 Enhanced with LLM**")
                        else:
                            st.markdown("**📊 Knowledge Graph Based**")
                        
                        st.markdown(f"**🎯 Confidence:** {confidence:.1%}")
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                        # Show detailed answer
                        if result.get('detailed_answer'):
                            with st.expander("📖 View Detailed Answer"):
                                st.markdown(result['detailed_answer'])
                        
                        # Show reasoning path
                        if result.get('reasoning_path'):
                            with st.expander("🧠 View Reasoning Path"):
                                path = result['reasoning_path']
                                for i, entity in enumerate(path):
                                    st.markdown(f"**Step {i+1}:** {entity}")
                        
                        # Show context
                        if result.get('context'):
                            with st.expander("📋 Context"):
                                st.markdown(result['context'])
                        
                        # Beautiful metrics
                        st.markdown("#### 📊 Query Metrics")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                            st.metric("🎯 Confidence", f"{confidence:.1%}")
                            st.markdown('</div>', unsafe_allow_html=True)
                        with col2:
                            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                            st.metric("🔢 Hops", result.get('hops', 0))
                            st.markdown('</div>', unsafe_allow_html=True)
                        with col3:
                            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                            st.metric("🔗 Relationships", result.get('relationships_found', 0))
                            st.markdown('</div>', unsafe_allow_html=True)
                        
                        # Show retrieved contents
                        if result.get('retrieved_contents'):
                            with st.expander("📄 Retrieved Contents"):
                                st.markdown("**📋 Content retrieved based on your question:**")
                                for i, content in enumerate(result['retrieved_contents'][:10], 1):
                                    st.markdown(f"""
                                    **{i}. {content['source_entity']} → {content['target_entity']}**
                                    - **Relationship:** {content['relationship']}
                                    - **Confidence:** {content['confidence']:.1%}
                                    - **Source Type:** {content['source_type']}
                                    - **Target Type:** {content['target_type']}
                                    - **Documents:** {', '.join(map(str, content['documents']))}
                                    """)
                        
                        # Show entity summary
                        if result.get('entity_summary'):
                            with st.expander("🎯 Entity Summary"):
                                st.markdown("**🏷️ All related entities and their connections:**")
                                for entity_key, entity_data in result['entity_summary'].items():
                                    st.markdown(f"""
                                    **📌 {entity_data['entity_text']}** ({entity_data['entity_type']})
                                    - **Occurrences:** {entity_data['occurrences']}
                                    - **Total Connections:** {entity_data['total_connections']}
                                    - **Related Entities:** {', '.join(entity_data['related_entities'][:5])}
                                    """)
                                    
                                    # Show outgoing relationships
                                    if entity_data['outgoing_relationships']:
                                        st.markdown("**→ Outgoing Relationships:**")
                                        for rel in entity_data['outgoing_relationships']:
                                            st.markdown(f"  • {rel['related_entity']} ({rel['type']}) - {rel['relationship']} - {rel['confidence']:.1%}")
                                    
                                    # Show incoming relationships
                                    if entity_data['incoming_relationships']:
                                        st.markdown("**← Incoming Relationships:**")
                                        for rel in entity_data['incoming_relationships']:
                                            st.markdown(f"  • {rel['related_entity']} ({rel['type']}) - {rel['relationship']} - {rel['confidence']:.1%}")
                                    
                                    st.markdown("---")
                        
                        # Show suggestions if available
                        if result.get('suggestions'):
                            with st.expander("💡 Suggestions"):
                                for suggestion in result['suggestions']:
                                    st.markdown(f"• {suggestion}")
                        
                    except Exception as e:
                        st.markdown(f'<div class="warning-message">⚠️ Error processing question: {e}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="warning-message">⚠️ Please enter a question.</div>', unsafe_allow_html=True)
        
        # Show last result if available
        if st.session_state.last_query_result and not question:
            result = st.session_state.last_query_result
            st.markdown("#### 📝 Last Query Result")
            st.markdown(f"**❓ Question:** {st.session_state.question_input}")
            st.markdown(f"**💬 Answer:** {result['answer']}")

# Graph Visualization Page
elif page == "🔍 Graph Visualization":
    st.markdown("### 🔍 Interactive Graph Visualization")
    
    if not st.session_state.graph_built or not st.session_state.rag_system:
        st.markdown('<div class="warning-message">⚠️ Please build a knowledge graph first!</div>', unsafe_allow_html=True)
        st.info("Go to the 'Build Graph' page to create your knowledge graph.")
    else:
        # Beautiful graph statistics
        stats = st.session_state.rag_system.get_graph_statistics()
        
        st.markdown("#### 📈 Graph Overview")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("📊 Entities", stats.get('num_nodes', 0))
            st.markdown('</div>', unsafe_allow_html=True)
        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("🔗 Relationships", stats.get('num_edges', 0))
            st.markdown('</div>', unsafe_allow_html=True)
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("📊 Density", f"{stats.get('density', 0):.3f}")
            st.markdown('</div>', unsafe_allow_html=True)
        with col4:
            if stats.get('most_central_entity'):
                st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                st.metric("🌟 Most Central", stats.get('most_central_entity', 'N/A')[:15] + "...")
                st.markdown('</div>', unsafe_allow_html=True)
        
        # Interactive graph visualization
        st.markdown("#### 🎨 Enhanced Interactive Graph")
        
        # Enhanced graph controls
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            show_labels = st.checkbox("🏷️ Show Labels", value=True)
        with col2:
            layout_algorithm = st.selectbox("🎨 Layout", ["Spring", "Circular", "Kamada-Kawai", "Random"])
        with col3:
            node_size = st.slider("📊 Base Node Size", 10, 50, 20)
        with col4:
            highlight_mode = st.selectbox("✨ Highlight Mode", ["None", "Last Query Entities", "Most Connected"])
        
        # Entity highlighting based on mode
        highlight_entities = None
        if highlight_mode == "Last Query Entities" and st.session_state.last_query_result:
            highlight_entities = st.session_state.last_query_result.get('top_entities', [])
        elif highlight_mode == "Most Connected":
            # Get most connected entities
            degree_dict = dict(st.session_state.rag_system.graph.degree())
            most_connected = sorted(degree_dict.items(), key=lambda x: x[1], reverse=True)[:5]
            highlight_entities = [entity[0] for entity in most_connected]
        
        # Enhanced graph visualization with highlighting
        visualize_graph(st.session_state.rag_system, show_labels, layout_algorithm, node_size, highlight_entities)
        
        # Entity details
        st.markdown("#### 📋 Entity Details")
        with st.expander("👁️ View All Entities"):
            entity_data = []
            for node in st.session_state.rag_system.graph.nodes():
                node_data = st.session_state.rag_system.graph.nodes[node]
                entity_data.append({
                    'Entity': node_data.get('text', node),
                    'Type': node_data.get('type', 'UNKNOWN'),
                    'Occurrences': node_data.get('occurrences', 0),
                    'Documents': len(node_data.get('documents', []))
                })
            
            if entity_data:
                entity_df = pd.DataFrame(entity_data)
                st.dataframe(entity_df, use_container_width=True)
            else:
                st.info("No entities found in the graph.")
        
        # Relationship details
        st.markdown("#### 🔗 Relationship Details")
        with st.expander("👁️ View All Relationships"):
            rel_data = []
            for edge in st.session_state.rag_system.graph.edges(data=True):
                rel_data.append({
                    'Source': edge[0],
                    'Target': edge[1],
                    'Relationship': edge[2].get('relation', 'RELATED'),
                    'Confidence': f"{edge[2].get('confidence', 0.0):.1%}",
                    'Documents': len(edge[2].get('documents', []))
                })
            
            if rel_data:
                rel_df = pd.DataFrame(rel_data)
                st.dataframe(rel_df, use_container_width=True)
            else:
                st.info("No relationships found in the graph.")

# About Page
elif page == "ℹ️ About":
    st.markdown("### ℹ️ About Enhanced Knowledge Graph RAG System")
    
    st.markdown("""
    This is an enhanced Knowledge Graph RAG (Retrieval-Augmented Generation) system with beautiful UI:
    
    - **🧠 Smart Entity Extraction**: Identifies people, organizations, locations, and concepts
    - **🔗 Relationship Detection**: Finds connections between entities
    - **💬 Question Answering**: Answers questions based on extracted knowledge
    - **📊 Beautiful Visualizations**: Interactive graph with multiple layouts
    - **🎨 Enhanced UI**: Modern design with gradients and animations
    - **📄 Multiple Formats**: Support for PDF, Word, and text files
    - **📈 Real-time Statistics**: Live metrics and analytics
    
    ### 🎯 Key Features:
    
    - **Document Processing**: Support for PDF, Word, and text files
    - **Entity Recognition**: Automatic extraction of entities and their types
    - **Relationship Building**: Smart detection of relationships between entities
    - **Natural Language Q&A**: Ask questions in plain English
    - **Interactive Visualization**: Beautiful, interactive graph displays
    - **Statistics Dashboard**: Comprehensive graph analytics
    - **Sample Data**: Built-in sample documents for testing
    
    ### 🛠️ Technology Stack:
    
    - **NetworkX**: For graph construction and analysis
    - **spaCy**: For natural language processing
    - **Sentence Transformers**: For semantic embeddings
    - **Plotly**: For interactive visualizations
    - **Streamlit**: For beautiful web interface
    - **NetworkX**: For graph algorithms and analysis
    
    ### 🚀 How to Use:
    
    1. **📊 Build Graph**: Upload documents or use sample data
    2. **💬 Ask Questions**: Get answers from your knowledge graph
    3. **🔍 Explore Graph**: Visualize and analyze relationships
    4. **📈 View Statistics**: Analyze graph structure and metrics
    
    ### 💡 Tips for Best Results:
    
    - **📄 Clear Documents**: Use well-structured text
    - **🔍 Specific Questions**: Ask about specific entities
    - **📊 Multiple Documents**: Process related documents together
    - **🎨 Explore Visualization**: Use different layouts to understand structure
    """)
    
    st.markdown("---")
    st.markdown("### 📋 System Requirements")
    
    st.markdown("""
    - **Python 3.8+**
    - **Required Packages**:
      - streamlit
      - networkx
      - plotly
      - pandas
      - PyPDF2
      - python-docx
      - sentence-transformers
      - spacy
    """)
    
    st.markdown("---")
    st.markdown("### 🎨 UI Features")
    
    st.markdown("""
    - **🌈 Gradient Design**: Beautiful color gradients throughout
    - **🎯 Interactive Elements**: Hover effects and transitions
    - **📊 Metric Cards**: Beautiful statistics displays
    - **🎨 Color Coding**: Entity types with distinct colors
    - **📱 Responsive Design**: Works on all screen sizes
    - **⚡ Smooth Animations**: CSS transitions and hover effects
    - **🎭 Emoji Integration**: Visual indicators for better UX
    """)

# Beautiful footer
st.markdown("---")
st.markdown('<div style="text-align: center; color: #667eea; font-weight: bold;">🎨 Enhanced Knowledge Graph RAG System</div>', unsafe_allow_html=True)
