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
from collections import Counter
from string import punctuation
import re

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
    page_title="Pro Knowledge RAG",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Helper Functions ---

def generate_summary(text, limit=3):
    """Extractive summarization logic"""
    try:
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) <= limit:
            return " ".join(sentences)
        
        # Simple keyword-based scoring
        words = text.lower().split()
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their'}
        
        # Score sentences based on keyword frequency
        sentence_scores = []
        for sentence in sentences:
            words_in_sentence = [w.lower().strip(punctuation) for w in sentence.split()]
            score = sum(1 for w in words_in_sentence if w not in stop_words and len(w) > 2)
            sentence_scores.append((sentence, score))
        
        # Get top sentences
        top_sentences = sorted(sentence_scores, key=lambda x: x[1], reverse=True)[:limit]
        return ". ".join([s[0] for s in top_sentences]) + "."
        
    except Exception as e:
        return f"Summary generation failed: {str(e)}"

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
        return ""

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
        return ""

def visualize_graph(rag_system, show_labels=True, layout_algorithm="Spring", node_size=20):
    """Create beautiful graph visualization"""
    if not rag_system or not rag_system.graph.number_of_nodes():
        st.warning("No graph to visualize")
        return
    
    # Convert to undirected for visualization
    G = rag_system.graph.to_undirected()
    
    # Layout selection
    if layout_algorithm == "Spring":
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    elif layout_algorithm == "Circular":
        pos = nx.circular_layout(G)
    else:  # Random
        pos = nx.random_layout(G, seed=42)
    
    # Color mapping
    color_map = {
        'PERSON': '#FF6B6B',
        'ORG': '#4ECDC4', 
        'GPE': '#45B7D1',
        'PRODUCT': '#FFEAA7',
        'EVENT': '#FD79A8',
        'CONCEPT': '#96CEB4',
        'UNKNOWN': '#95A5A6'
    }
    
    # Edges
    edge_x = []
    edge_y = []
    edge_info = []
    
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        
        # Get edge info
        edge_data = rag_system.graph[edge[0]][edge[1]]
        relation = edge_data.get('relation', 'RELATED')
        confidence = edge_data.get('confidence', 0.0)
        edge_info.append(f"{edge[0]} -> {edge[1]}<br>Relation: {relation}<br>Confidence: {confidence:.1%}")
    
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=3, color='#667eea'),
        hoverinfo='none',
        mode='lines'
    )
    
    # Nodes
    node_x = []
    node_y = []
    node_text = []
    node_info = []
    node_colors = []
    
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
        node_info.append(f"Entity: {display_text}<br>Type: {node_type}<br>Occurrences: {occurrences}")
        node_colors.append(color_map.get(node_type, '#95A5A6'))
    
    # Determine mode based on show_labels
    mode = 'markers+text' if show_labels else 'markers'
    
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode=mode,
        text=node_text if show_labels else None,
        textposition="top center",
        textfont=dict(color='black', size=12, family='Arial'),
        hoverinfo='text',
        hovertext=node_info,
        marker=dict(
            size=node_size,
            color=node_colors,
            line=dict(width=3, color='white'),
            symbol='circle'
        )
    )
    
    # Create figure
    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        title={
            'text': "Interactive Knowledge Graph Visualization",
            'x': 0.5,
            'xanchor': 'center',
            'y': 0.95,
            'yanchor': 'top',
            'font': {'size': 24, 'color': '#667eea'}
        },
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20, l=5, r=5, t=80),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=700,
        plot_bgcolor='rgba(248, 249, 250, 0.8)',
        paper_bgcolor='white'
    )
    
    st.plotly_chart(fig, use_container_width=True)

# --- UI Styling ---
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
    }
    .metric-card { 
        background: linear-gradient(135deg, #f0f2f6 0%, #e8eaf6 100%); 
        padding: 1.5rem; 
        border-radius: 15px; 
        border-left: 5px solid #764ba2;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin: 0.5rem 0;
    }
    .summary-box { 
        background: linear-gradient(135deg, #eef2ff 0%, #e6f3ff 100%); 
        padding: 1.5rem; 
        border-radius: 15px; 
        border: 2px solid #6366f1; 
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        border: none;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        transform: translateY(-2px);
        box-shadow: 0 8px 12px rgba(0, 0, 0, 0.15);
    }
</style>
""", unsafe_allow_html=True)

# --- State Initialization ---
if 'rag_system' not in st.session_state:
    st.session_state.rag_system = KnowledgeGraphRAG(use_gpu=False)
if 'full_text' not in st.session_state:
    st.session_state.full_text = ""
if 'graph_built' not in st.session_state:
    st.session_state.graph_built = False

st.markdown('<div class="main-header">Pro Knowledge Graph RAG</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("Settings")
    
    # System status
    if st.session_state.graph_built:
        st.markdown('<div class="metric-card">Graph Built</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="metric-card">Ready to Build</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    page = st.radio("Navigation", ["Build & Summary", "Smart Q&A", "Analytics & Graph"])

# --- PAGE 1: Build & Summary ---
if page == "Build & Summary":
    st.subheader("Document Processing & Executive Summary")
    
    upload_col, data_col = st.columns([1, 1])
    
    with upload_col:
        input_method = st.radio("Input Method", ["Text Input", "File Upload", "Sample Documents"])
        documents = []
        
        if input_method == "Text Input":
            text_input = st.text_area("Paste Text", height=200, placeholder="Paste your documents here...")
            if st.button("Process Text"):
                if text_input.strip():
                    documents = [text_input.strip()]
                else:
                    st.warning("Please enter some text.")
        elif input_method == "File Upload":
            files = st.file_uploader("Upload Files", type=['pdf', 'docx', 'txt'], accept_multiple_files=True)
            if st.button("Process Files") and files:
                for f in files:
                    try:
                        if f.type == "text/plain": 
                            documents.append(f.getvalue().decode())
                        elif f.type == "application/pdf": 
                            documents.append(read_pdf(f))
                        elif f.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                            documents.append(read_word(f))
                    except Exception as e:
                        st.error(f"Error processing file {f.name}: {e}")
            else:
                st.warning("Please upload files first.")
        else:  # Sample Documents
            sample_docs = [
                "Elon Musk founded SpaceX in 2002. SpaceX is a private aerospace manufacturer and space transport services company headquartered in Hawthorne, California.",
                "Steve Jobs co-founded Apple Computer in 1976. Apple is headquartered in Cupertino, California and designs consumer electronics.",
                "Machine learning is a subset of artificial intelligence that enables systems to learn from data without being explicitly programmed.",
                "The Internet is a global network of interconnected computer networks that use the Internet protocol suite to communicate."
            ]
            if st.button("Load Sample Documents"):
                documents = sample_docs

        if documents:
            with st.spinner("Building Graph..."):
                try:
                    st.session_state.rag_system.build_graph(documents)
                    st.session_state.full_text = " ".join(documents)
                    st.session_state.graph_built = True
                    st.success("Graph Built Successfully!")
                except Exception as e:
                    st.error(f"Error building graph: {e}")

    with data_col:
        if st.session_state.full_text:
            st.markdown('<div class="summary-box">', unsafe_allow_html=True)
            st.markdown("### Executive Summary")
            summary = generate_summary(st.session_state.full_text)
            st.write(summary)
            st.markdown('</div>', unsafe_allow_html=True)
            
            stats = st.session_state.rag_system.get_graph_statistics()
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                st.metric("Total Entities", stats.get('num_nodes', 0))
                st.markdown('</div>', unsafe_allow_html=True)
            with col2:
                st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                st.metric("Relationships", stats.get('num_edges', 0))
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("Process documents to see summary and statistics.")

# --- PAGE 2: Smart Q&A ---
elif page == "Smart Q&A":
    st.subheader("Insights-Driven Question Answering")
    
    if not st.session_state.graph_built:
        st.warning("Please build a graph first!")
        st.info("Go to 'Build & Summary' page to process documents.")
    else:
        question = st.text_input("What would you like to know?", placeholder="Ask about entities, relationships, or concepts...")
        
        col1, col2 = st.columns([1, 3])
        with col1:
            ask_button = st.button("Get Insight", type="primary")
        with col2:
            clear_button = st.button("Clear")
        
        if clear_button:
            st.session_state.question_input = ""
            st.rerun()
        
        if ask_button and question:
            with st.spinner("Processing your question..."):
                try:
                    res = st.session_state.rag_system.answer_question(question)
                    
                    # Answer display
                    confidence = res.get('confidence', 0.0)
                    if confidence >= 0.7:
                        confidence_color = "green"
                    elif confidence >= 0.4:
                        confidence_color = "orange"
                    else:
                        confidence_color = "red"
                    
                    st.info(f"**Answer:** {res['answer']}")
                    st.markdown(f"**Confidence:** <span style='color:{confidence_color}'>{confidence:.1%}</span>", unsafe_allow_html=True)
                    
                    # Retrieved Contents
                    if res.get('retrieved_contents'):
                        with st.expander("Retrieved Contents"):
                            for i, content in enumerate(res['retrieved_contents'][:5], 1):
                                st.markdown(f"""
                                **{i}. {content['source_entity']}** ({content['source_type']}) 
                                **{content['relationship']}** 
                                **{content['target_entity']}** ({content['target_type']})
                                - Confidence: {content['confidence']:.1%}
                                """)
                    
                    # Entity Summary
                    if res.get('entity_summary'):
                        with st.expander("Entity Summary"):
                            for entity_key, entity_data in res['entity_summary'].items():
                                st.markdown(f"""
                                **{entity_data['entity_text']}** ({entity_data['entity_type']})
                                - Occurrences: {entity_data['occurrences']}
                                - Connections: {entity_data['total_connections']}
                                - Related: {', '.join(entity_data['related_entities'][:3])}
                                """)
                    
                    # Connection Path Insight
                    st.markdown("#### Connection Insights")
                    nodes = [n for n in st.session_state.rag_system.graph.nodes() if n.lower() in question.lower()]
                    if len(nodes) >= 2:
                        try:
                            path = nx.shortest_path(st.session_state.rag_system.graph, nodes[0], nodes[1])
                            st.success(f"**Discovery Path:** {' -> '.join(path)}")
                        except:
                            st.warning("These entities exist but aren't directly linked.")
                    elif len(nodes) == 1:
                        st.info(f"Found entity: {nodes[0]}. Ask about another entity to see their connection.")
                    else:
                        st.info("Ask about specific entities (e.g., 'Apple and Steve Jobs') to see their connection path.")
                        
                except Exception as e:
                    st.error(f"Error processing question: {e}")

# --- PAGE 3: Analytics & Graph ---
elif page == "Analytics & Graph":
    st.subheader("Data Visualization")
    
    if not st.session_state.graph_built:
        st.warning("Please build a graph first!")
        st.info("Go to 'Build & Summary' page to process documents.")
    else:
        stats = st.session_state.rag_system.get_graph_statistics()
        
        if stats.get('entity_types'):
            chart_choice = st.selectbox("Choose Visualization Type", ["Pie Chart", "Bar Chart", "Network Graph"])
            
            df = pd.DataFrame(list(stats['entity_types'].items()), columns=['Type', 'Count'])
            
            if chart_choice == "Pie Chart":
                fig = px.pie(df, values='Count', names='Type', hole=0.3, title="Entity Distribution")
                st.plotly_chart(fig, use_container_width=True)
            elif chart_choice == "Bar Chart":
                fig = px.bar(df, x='Type', y='Count', color='Type', title="Entity Frequency")
                st.plotly_chart(fig, use_container_width=True)
            else:
                # Graph visualization
                st.markdown("#### Interactive Graph")
                col1, col2, col3 = st.columns(3)
                with col1:
                    show_labels = st.checkbox("Show Labels", value=True)
                with col2:
                    layout_algorithm = st.selectbox("Layout", ["Spring", "Circular", "Random"])
                with col3:
                    node_size = st.slider("Node Size", 10, 50, 20)
                
                visualize_graph(st.session_state.rag_system, show_labels, layout_algorithm, node_size)
                
                # Graph statistics
                st.markdown("#### Graph Statistics")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Nodes", stats.get('num_nodes', 0))
                with col2:
                    st.metric("Edges", stats.get('num_edges', 0))
                with col3:
                    st.metric("Density", f"{stats.get('density', 0):.3f}")
                with col4:
                    if stats.get('most_central_entity'):
                        st.metric("Most Central", stats.get('most_central_entity', 'N/A')[:15] + "...")
        else:
            st.warning("No entity data available for visualization.")

# Footer
st.markdown("---")
st.markdown('<div style="text-align: center; color: #667eea; font-weight: bold;">Pro Knowledge Graph RAG System</div>', unsafe_allow_html=True)
