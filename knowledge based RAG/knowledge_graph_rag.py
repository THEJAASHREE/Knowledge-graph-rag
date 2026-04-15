"""
Original Knowledge Graph RAG System - Enhanced but Simple
No LLM dependency, better UI focused
"""

import re
import networkx as nx
import numpy as np
from typing import List, Dict, Tuple, Optional
from sentence_transformers import SentenceTransformer
import spacy
import os
import json

class KnowledgeGraphRAG:
    """Simplified Knowledge Graph RAG - Enhanced UI Version"""
    
    def __init__(self, use_gpu: bool = False, openai_api_key: Optional[str] = None):
        self.use_gpu = use_gpu
        self.graph = nx.DiGraph()
        self.entity_embeddings = {}
        self.entities = set()
        self.relationships = []
        self.openai_api_key = openai_api_key or os.getenv('OPENAI_API_KEY')
        self.use_llm = bool(self.openai_api_key)
        
        # Initialize models with error handling
        try:
            print("Loading NLP models...")
            self.nlp = spacy.load("en_core_web_sm")
            print("NLP models loaded successfully!")
        except OSError:
            print("Warning: spaCy model not found. Using basic patterns.")
            self.nlp = None
        
        try:
            print("Loading semantic embeddings...")
            # Try to load with error handling for PyTorch issues
            import torch
            self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
            # Test if it works
            test_embedding = self.embedder.encode("test")
            print("Semantic embeddings loaded!")
        except Exception as e:
            print(f"Warning: Could not load sentence transformer: {e}")
            print("Continuing without semantic embeddings...")
            self.embedder = None
        
        # Initialize OpenAI client if API key is available
        if self.use_llm:
            try:
                import openai
                self.openai_client = openai.OpenAI(api_key=self.openai_api_key)
                print("OpenAI client initialized successfully!")
            except ImportError:
                print("Warning: OpenAI library not installed. LLM features will be disabled.")
                self.use_llm = False
                self.openai_client = None
            except Exception as e:
                print(f"Warning: Could not initialize OpenAI client: {e}")
                self.use_llm = False
                self.openai_client = None
        else:
            self.openai_client = None
            print("LLM features disabled. No OpenAI API key provided.")
    
    def extract_entities(self, text: str) -> List[Dict]:
        """Enhanced entity extraction with LLM integration and better classification"""
        entities = []
        
        # First, use traditional NLP methods
        if self.nlp:
            # Use spaCy if available
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ in ['PERSON', 'ORG', 'GPE', 'EVENT', 'PRODUCT', 'WORK_OF_ART', 'LAW', 'LANGUAGE']:
                    entities.append({
                        'text': ent.text,
                        'label': ent.label_,
                        'start': ent.start_char,
                        'end': ent.end_char,
                        'confidence': 0.8,  # spaCy confidence
                        'method': 'spacy'
                    })
        
        # Enhanced fallback patterns with better matching
        patterns = {
            'PERSON': [
                r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',  # Multi-word names
                r'\b(?:Mr|Mrs|Ms|Dr|Prof)\.\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'  # Titles
            ],
            'ORG': [
                r'\b[A-Z][a-z]+(?:\s+(?:Inc|Corp|Company|Corporation|Ltd|LLC|Group|Holdings|Enterprises|Solutions|Technologies|Systems|Industries|International|Global|Worldwide))\b',
                r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:University|College|Institute|Academy|School))\b'  # Educational institutions
            ],
            'GPE': [
                r'\b[A-Z][a-z]+(?:\s+(?:City|State|Country|Province|Region|County|District|Territory|Nation|Republic|Kingdom|Union))\b',
                r'\b(?:United|United States|United Kingdom|New York|Los Angeles|San Francisco|Chicago|Boston|Washington|Seattle|Austin|Denver|Miami|Atlanta|Dallas|Houston|Phoenix|Philadelphia|San Diego)\b'  # Common places
            ],
            'PRODUCT': [
                r'\b[A-Z][a-z]+(?:\s+[0-9]+(?:\s+[A-Za-z]+)*?)\b',  # Version numbers
                r'\b(?:iPhone|iPad|MacBook|Android|Windows|Samsung|Google|Microsoft|Apple|Amazon|Tesla|Toyota|Honda|BMW|Mercedes|Nike|Adidas|Coca-Cola|Pepsi|McDonald|Starbucks)\b'  # Brand products
            ],
            'EVENT': [
                r'\b[A-Z][a-z]+(?:\s+(?:Meeting|Conference|Launch|Release|Update|Announcement|Summit|Workshop|Exhibition|Expo|Festival|Ceremony|Convention|Symposium|Forum|Gala|Awards))\b',
                r'\b(?:Olympics|World Cup|Super Bowl|World Series|NBA Finals|Stanley Cup|Wimbledon|US Open|The Masters|Tour de France|Academy Awards|Grammy Awards|Emmy Awards|Tony Awards|Golden Globes)\b'  # Major events
            ],
            'CONCEPT': [
                r'\b[A-Z][a-z]+(?:\s+(?:System|Platform|Framework|Methodology|Architecture|Standard|Protocol|Specification|Technology|Solution|Infrastructure|Network|Security|Model|Algorithm|Application|Service|Tool|Utility|Device|Component|Interface|Layer|Module|Engine|Core|Library|API|SDK|Database|Software|Hardware|Cloud|AI|Machine Learning|Deep Learning|Neural Network|Blockchain|IoT|Big Data|Analytics|Automation|Robotics|Virtual Reality|Augmented Reality|Quantum Computing|Cybersecurity|Data Science))\b'
            ],
            'DATE': [
                r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b',
                r'\b\d{1,2}/\d{1,2}/\d{4}\b',
                r'\b\d{4}\b'
            ],
            'MONEY': [
                r'\$\d+(?:,\d{3})*(?:\.\d{2})?\b',
                r'\b\d+(?:,\d{3})*(?:\.\d{2})?\s+(?:dollars|USD|euros|EUR|pounds|GBP)\b'
            ]
        }
        
        # Apply enhanced patterns
        for label, pattern_list in patterns.items():
            for pattern in pattern_list:
                matches = re.finditer(pattern, text)
                for match in matches:
                    entity_text = match.group()
                    
                    # Avoid duplicates
                    if not any(entity['text'].lower() == entity_text.lower() for entity in entities):
                        entities.append({
                            'text': entity_text,
                            'label': label,
                            'start': match.start(),
                            'end': match.end(),
                            'confidence': 0.6,  # Pattern confidence
                            'method': 'pattern'
                        })
        
        # Use LLM for enhanced entity extraction if available
        if self.use_llm and self.openai_client:
            llm_entities = self._extract_entities_with_llm(text)
            for llm_entity in llm_entities:
                # Avoid duplicates and merge with existing entities
                existing_entity = next((e for e in entities if e['text'].lower() == llm_entity['text'].lower()), None)
                if existing_entity:
                    # Boost confidence for LLM-confirmed entities
                    existing_entity['confidence'] = max(existing_entity['confidence'], llm_entity['confidence'])
                    existing_entity['method'] = f"{existing_entity['method']}+llm"
                else:
                    entities.append({
                        'text': llm_entity['text'],
                        'label': llm_entity['label'],
                        'start': llm_entity.get('start', 0),
                        'end': llm_entity.get('end', 0),
                        'confidence': llm_entity['confidence'],
                        'method': 'llm'
                    })
        
        # Filter and sort entities by confidence
        filtered_entities = [e for e in entities if e['confidence'] > 0.3]
        filtered_entities.sort(key=lambda x: x['confidence'], reverse=True)
        
        return filtered_entities
    
    def _extract_entities_with_llm(self, text: str) -> List[Dict]:
        """Use LLM to extract entities with better classification"""
        if not self.use_llm or not self.openai_client:
            return []
        
        try:
            # Limit text length for API
            text_sample = text[:2000] if len(text) > 2000 else text
            
            prompt = f"""
Extract important entities from the following text. Focus on people, organizations, locations, products, events, and concepts.

Text: "{text_sample}"

Please extract entities and classify them into these categories:
- PERSON: People's names
- ORG: Organizations, companies, institutions
- GPE: Geographical locations (cities, countries, etc.)
- PRODUCT: Products, services, brands
- EVENT: Events, conferences, meetings
- CONCEPT: Technologies, methodologies, concepts
- DATE: Dates and time periods
- MONEY: Monetary amounts

Respond in JSON format:
{{
    "entities": [
        {{"text": "entity name", "label": "CATEGORY", "confidence": 0.9, "start": 0, "end": 10}}
    ]
}}

Focus on the most important and relevant entities. Be conservative and only extract entities you are confident about.
"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.1
            )
            
            result = json.loads(response.choices[0].message.content)
            return result.get('entities', [])
            
        except Exception as e:
            print(f"LLM entity extraction failed: {e}")
            return []
    
    def extract_relationships(self, text: str, entities: List[Dict]) -> List[Dict]:
        """Simple but effective relationship extraction"""
        relationships = []
        
        # Simple keyword-based patterns
        entity_texts = [ent['text'].lower() for ent in entities]
        
        # Check for common relationship indicators
        text_lower = text.lower()
        
        for i, ent1 in enumerate(entities):
            for j, ent2 in enumerate(entities[i+1:], i+1):
                # Extract text between entities
                start_idx = min(ent1['end'], ent2['start'])
                end_idx = max(ent1['end'], ent2['start'])
                between_text = text[start_idx:end_idx]
                
                if len(between_text) > 50:  # Skip if too far apart
                    continue
                
                # Simple relationship detection
                if any(word in between_text.lower() for word in ['is a', 'is an', 'is the']):
                    relationships.append({
                        'source': ent1['text'],
                        'target': ent2['text'],
                        'relation': 'IS_A',
                        'confidence': 0.7,
                        'method': 'heuristic'
                    })
                elif any(word in between_text.lower() for word in ['works for', 'works at', 'employed by']):
                    relationships.append({
                        'source': ent1['text'],
                        'target': ent2['text'],
                        'relation': 'WORKS_FOR',
                        'confidence': 0.8,
                        'method': 'heuristic'
                    })
                elif any(word in between_text.lower() for word in ['located in', 'based in', 'in']):
                    relationships.append({
                        'source': ent1['text'],
                        'target': ent2['text'],
                        'relation': 'LOCATED_IN',
                        'confidence': 0.8,
                        'method': 'heuristic'
                    })
                elif any(word in between_text.lower() for word in ['founded', 'created', 'started', 'built']):
                    relationships.append({
                        'source': ent1['text'],
                        'target': ent2['text'],
                        'relation': 'FOUNDED',
                        'confidence': 0.9,
                        'method': 'heuristic'
                    })
                elif any(word in between_text.lower() for word in ['uses', 'utilizes', 'relies on']):
                    relationships.append({
                        'source': ent1['text'],
                        'target': ent2['text'],
                        'relation': 'USES',
                        'confidence': 0.7,
                        'method': 'heuristic'
                    })
        
        return relationships
    
    def build_graph(self, documents: List[str]) -> nx.DiGraph:
        """Build knowledge graph from documents"""
        print("\n" + "="*60)
        print("BUILDING KNOWLEDGE GRAPH")
        print("="*60)
        
        all_entities = {}
        all_relationships = []
        
        # Process each document
        for doc_idx, doc in enumerate(documents):
            print(f"\nProcessing document {doc_idx + 1}/{len(documents)}...")
            
            # Extract entities
            entities = self.extract_entities(doc)
            print(f"   Found {len(entities)} entities")
            
            # Extract relationships
            relationships = self.extract_relationships(doc, entities)
            print(f"   Found {len(relationships)} relationships")
            
            # Store entities
            for ent in entities:
                ent_key = ent['text'].lower()
                if ent_key not in all_entities:
                    all_entities[ent_key] = {
                        'text': ent['text'],
                        'type': ent['label'],
                        'occurrences': 1,
                        'documents': [doc_idx]
                    }
                else:
                    all_entities[ent_key]['occurrences'] += 1
                    if doc_idx not in all_entities[ent_key]['documents']:
                        all_entities[ent_key]['documents'].append(doc_idx)
            
            # Store relationships
            for rel in relationships:
                all_relationships.append({
                    **rel,
                    'document': doc_idx
                })
        
        # Build NetworkX graph
        print("\nConstructing graph structure...")
        
        for ent_key, ent_data in all_entities.items():
            self.graph.add_node(
                ent_key,
                text=ent_data['text'],
                type=ent_data['type'],
                occurrences=ent_data['occurrences'],
                documents=ent_data['documents']
            )
        
        # Add edges for relationships
        for rel in all_relationships:
            source = rel['source'].lower()
            target = rel['target'].lower()
            
            if source in self.graph and target in self.graph:
                if self.graph.has_edge(source, target):
                    self.graph[source][target]['weight'] += 1
                else:
                    self.graph.add_edge(
                        source, 
                        target,
                        relation=rel['relation'],
                        confidence=rel['confidence'],
                        weight=1,
                        documents=[rel['document']]
                    )
        
        # Compute embeddings
        print("\nComputing semantic embeddings...")
        if self.embedder:
            self._compute_embeddings()
        
        # Store metadata
        self.entities = set(all_entities.keys())
        self.relationships = all_relationships
        
        print(f"\nGraph built successfully!")
        print(f"   Nodes: {self.graph.number_of_nodes()}")
        print(f"   Edges: {self.graph.number_of_edges()}")
        
        return self.graph
    
    def _compute_embeddings(self):
        """Compute semantic embeddings for all entities"""
        for node in self.graph.nodes():
            node_data = self.graph.nodes[node]
            text = node_data.get('text', node)
            
            try:
                embedding = self.embedder.encode(text)
                self.entity_embeddings[node] = embedding
            except:
                pass
    
    def get_graph_statistics(self) -> Dict:
        """Compute graph statistics"""
        if self.graph.number_of_nodes() == 0:
            return {}
        
        stats = {
            'num_nodes': self.graph.number_of_nodes(),
            'num_edges': self.graph.number_of_edges(),
            'density': nx.density(self.graph),
        }
        
        # Entity type distribution
        entity_types = {}
        for node in self.graph.nodes():
            node_type = self.graph.nodes[node].get('type', 'UNKNOWN')
            entity_types[node_type] = entity_types.get(node_type, 0) + 1
        stats['entity_types'] = entity_types
        
        # Relationship type distribution
        relationship_types = {}
        for edge in self.graph.edges(data=True):
            rel_type = edge[2].get('relation', 'RELATED')
            relationship_types[rel_type] = relationship_types.get(rel_type, 0) + 1
        stats['relationship_types'] = relationship_types
        
        # Most central entities
        try:
            degree_centrality = nx.degree_centrality(self.graph)
            if degree_centrality:
                most_central = max(degree_centrality.items(), key=lambda x: x[1])
                stats['most_central_entity'] = most_central[0]
                stats['most_central_score'] = most_central[1]
        except:
            pass
        
        return stats
    
    def _enhance_question_with_llm(self, question: str) -> Dict:
        """Use LLM to better understand the question and extract entities"""
        if not self.use_llm or not self.openai_client:
            return {'enhanced_question': question, 'entities': [], 'intent': 'general'}
        
        try:
            # Get all entities from the graph for context
            all_entities = []
            for node in self.graph.nodes():
                node_data = self.graph.nodes[node]
                all_entities.append(f"{node_data.get('text', node)} ({node_data.get('type', 'UNKNOWN')})")
            
            entities_context = "\n".join(all_entities[:50])  # Limit to first 50 entities
            
            prompt = f"""
You are helping to analyze a question for a knowledge graph system. 

Available entities in the knowledge graph:
{entities_context}

Question: "{question}"

Please analyze this question and provide:
1. The main intent (what type of information they're looking for)
2. Key entities mentioned in the question
3. Any implied entities or concepts
4. The best way to rephrase this question for better graph searching

Respond in JSON format:
{{
    "intent": "founded_by|located_in|works_for|general|relationship|classification",
    "mentioned_entities": ["entity1", "entity2"],
    "implied_entities": ["entity3", "entity4"],
    "enhanced_question": "rephrased question for graph search",
    "question_type": "direct|indirect|complex"
}}
"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.3
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            print(f"LLM question enhancement failed: {e}")
            return {'enhanced_question': question, 'entities': [], 'intent': 'general'}
    
    def _generate_answer_with_llm(self, question: str, retrieved_content: List[Dict], entity_summary: Dict) -> str:
        """Use LLM to generate a natural language answer from retrieved content"""
        if not self.use_llm or not self.openai_client:
            return None
        
        try:
            # Format retrieved content for LLM
            content_summary = []
            for content in retrieved_content[:10]:  # Limit to top 10
                content_summary.append(
                    f"- {content['source_entity']} ({content['source_type']}) "
                    f"{content['relationship']} {content['target_entity']} ({content['target_type']}) "
                    f"[confidence: {content['confidence']:.1%}]"
                )
            
            # Format entity summary
            entity_info = []
            for entity_key, entity_data in list(entity_summary.items())[:5]:  # Top 5 entities
                entity_info.append(
                    f"- {entity_data['entity_text']} ({entity_data['entity_type']}): "
                    f"{entity_data['total_connections']} connections"
                )
            
            prompt = f"""
You are answering a question based on information retrieved from a knowledge graph.

Original Question: "{question}"

Retrieved Information from Knowledge Graph:
Relationships found:
{chr(10).join(content_summary)}

Key entities:
{chr(10).join(entity_info)}

Please provide a comprehensive, natural language answer to the question based on this information. 
Be helpful and informative. If the information is insufficient, say so clearly.
Focus on the most relevant and high-confidence relationships.

Answer:
"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.5
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"LLM answer generation failed: {e}")
            return None
    
    def answer_question(self, question: str) -> Dict:
        """Enhanced question answering with semantic matching and multi-hop reasoning"""
        if not self.graph.number_of_nodes():
            return {
                'answer': 'No knowledge graph available. Please build a graph first.',
                'confidence': 0.0,
                'hops': 0,
                'context': '',
                'reasoning_path': [],
                'detailed_answer': '',
                'relationships_found': 0,
                'retrieved_contents': [],
                'entity_summary': {}
            }
        
        # Use LLM to enhance question understanding if available
        llm_enhancement = self._enhance_question_with_llm(question)
        enhanced_question = llm_enhancement.get('enhanced_question', question)
        question_intent = llm_enhancement.get('intent', 'general')
        mentioned_entities = llm_enhancement.get('mentioned_entities', [])
        
        question_lower = enhanced_question.lower()
        question_words = [w for w in question_lower.split() if len(w) > 2]
        
        # Enhanced entity matching with semantic similarity
        relevant_entities = []
        entity_scores = {}
        
        # Get question embedding if available
        question_embedding = None
        if self.embedder:
            try:
                question_embedding = self.embedder.encode(question)
            except:
                pass
        
        for node in self.graph.nodes():
            node_text = self.graph.nodes[node].get('text', node).lower()
            node_data = self.graph.nodes[node]
            
            # Calculate relevance score with multiple factors
            score = 0
            
            # Exact word matching
            for word in question_words:
                if word in node_text:
                    score += 3
                elif len(word) > 3 and (word in node_text or node_text.startswith(word)):
                    score += 2
            
            # Semantic similarity if embeddings available
            if question_embedding is not None and node in self.entity_embeddings:
                try:
                    similarity = np.dot(question_embedding, self.entity_embeddings[node]) / (
                        np.linalg.norm(question_embedding) * np.linalg.norm(self.entity_embeddings[node])
                    )
                    score += similarity * 5  # Weight semantic similarity
                except:
                    pass
            
            # Boost score based on entity importance
            occurrences = node_data.get('occurrences', 1)
            score += min(occurrences * 0.1, 1.0)  # Cap the boost
            
            # Type-based scoring for certain question patterns
            node_type = node_data.get('type', 'UNKNOWN')
            if any(word in question_lower for word in ['who', 'person']) and node_type == 'PERSON':
                score += 2
            elif any(word in question_lower for word in ['company', 'organization', 'org']) and node_type == 'ORG':
                score += 2
            elif any(word in question_lower for word in ['where', 'location', 'place']) and node_type == 'GPE':
                score += 2
            
            # LLM-boosted scoring for mentioned entities
            if mentioned_entities:
                for mentioned_entity in mentioned_entities:
                    if mentioned_entity.lower() in node_text:
                        score += 5  # Strong boost for LLM-identified entities
            
            # Intent-based scoring
            if question_intent == 'founded_by' and node_type == 'PERSON':
                score += 1.5
            elif question_intent == 'located_in' and node_type == 'GPE':
                score += 1.5
            elif question_intent == 'works_for' and node_type == 'ORG':
                score += 1.5
            
            if score > 0:
                relevant_entities.append(node)
                entity_scores[node] = score
        
        # Sort by relevance
        relevant_entities.sort(key=lambda x: entity_scores.get(x, 0), reverse=True)
        
        if not relevant_entities:
            return {
                'answer': 'I could not find relevant information in the knowledge graph. Try using different keywords or entity names.',
                'confidence': 0.1,
                'hops': 0,
                'context': '',
                'reasoning_path': [],
                'detailed_answer': '',
                'suggestions': [
                    'Try asking about specific entities mentioned in the documents.',
                    'Use exact entity names from the documents.',
                    'Check the graph visualization to see available entities.'
                ],
                'relationships_found': 0
            }
        
        # Multi-hop reasoning and relationship discovery
        all_relationships = []
        reasoning_path = []
        visited_entities = set()
        max_hops = 3
        
        def explore_entity(entity, current_hop, path, confidence_decay=1.0):
            """Recursively explore entities with multi-hop reasoning"""
            if current_hop > max_hops or entity in visited_entities:
                return
            
            visited_entities.add(entity)
            reasoning_path.append(entity)
            
            # Get all outgoing relationships
            for neighbor in self.graph.neighbors(entity):
                edge_data = self.graph[entity][neighbor]
                relationship_confidence = edge_data.get('confidence', 0.0) * confidence_decay
                
                all_relationships.append({
                    'source': entity,
                    'target': neighbor,
                    'relation': edge_data.get('relation', 'RELATED'),
                    'confidence': relationship_confidence,
                    'depth': current_hop,
                    'path': path.copy() + [neighbor]
                })
                
                # Continue exploration for high-confidence relationships
                if relationship_confidence > 0.5 and current_hop < max_hops:
                    explore_entity(neighbor, current_hop + 1, path + [neighbor], confidence_decay * 0.8)
            
            # Get incoming relationships
            for pred in self.graph.predecessors(entity):
                edge_data = self.graph[pred][entity]
                relationship_confidence = edge_data.get('confidence', 0.0) * confidence_decay
                
                all_relationships.append({
                    'source': pred,
                    'target': entity,
                    'relation': edge_data.get('relation', 'RELATED'),
                    'confidence': relationship_confidence,
                    'depth': current_hop,
                    'path': path.copy()
                })
        
        # Explore top entities with multi-hop reasoning
        for entity in relevant_entities[:3]:
            explore_entity(entity, 0, [entity])
        
        # Remove duplicates and sort by confidence
        seen_relationships = set()
        unique_relationships = []
        for rel in all_relationships:
            rel_key = (rel['source'], rel['target'], rel['relation'])
            if rel_key not in seen_relationships:
                seen_relationships.add(rel_key)
                unique_relationships.append(rel)
        
        unique_relationships.sort(key=lambda x: x['confidence'], reverse=True)
        
        # Generate enhanced retrieved contents
        retrieved_contents = []
        for rel in unique_relationships[:20]:  # Top 20 relationships
            source_node = self.graph.nodes[rel['source']]
            target_node = self.graph.nodes[rel['target']]
            
            content = {
                'source_entity': rel['source'],
                'target_entity': rel['target'],
                'relationship': rel['relation'],
                'confidence': rel['confidence'],
                'depth': rel['depth'],
                'path': rel.get('path', []),
                'source_type': source_node.get('type', 'UNKNOWN'),
                'target_type': target_node.get('type', 'UNKNOWN'),
                'source_occurrences': source_node.get('occurrences', 0),
                'target_occurrences': target_node.get('occurrences', 0),
                'documents': rel.get('documents', [])
            }
            retrieved_contents.append(content)
        
        # Enhanced entity summary with relationship paths
        entity_summary = {}
        for entity in relevant_entities[:5]:
            if self.graph.has_node(entity):
                node_data = self.graph.nodes[entity]
                
                # Get all relationships with path information
                entity_relationships = []
                for neighbor in self.graph.neighbors(entity):
                    edge_data = self.graph[entity][neighbor]
                    entity_relationships.append({
                        'related_entity': neighbor,
                        'relationship': edge_data.get('relation', 'RELATED'),
                        'confidence': edge_data.get('confidence', 0.0),
                        'type': self.graph.nodes[neighbor].get('type', 'UNKNOWN'),
                        'documents': edge_data.get('documents', [])
                    })
                
                # Get incoming relationships
                incoming_relationships = []
                for pred in self.graph.predecessors(entity):
                    edge_data = self.graph[pred][entity]
                    incoming_relationships.append({
                        'related_entity': pred,
                        'relationship': edge_data.get('relation', 'RELATED'),
                        'confidence': edge_data.get('confidence', 0.0),
                        'type': self.graph.nodes[pred].get('type', 'UNKNOWN'),
                        'documents': edge_data.get('documents', [])
                    })
                
                # Find multi-hop paths
                multi_hop_paths = []
                for rel in unique_relationships:
                    if rel['depth'] > 0 and entity in rel.get('path', []):
                        multi_hop_paths.append(rel['path'])
                
                entity_summary[entity] = {
                    'entity_text': node_data.get('text', entity),
                    'entity_type': node_data.get('type', 'UNKNOWN'),
                    'occurrences': node_data.get('occurrences', 0),
                    'documents': node_data.get('documents', []),
                    'outgoing_relationships': entity_relationships,
                    'incoming_relationships': incoming_relationships,
                    'total_connections': len(entity_relationships) + len(incoming_relationships),
                    'related_entities': list(set([rel['related_entity'] for rel in entity_relationships] + 
                                            [rel['related_entity'] for rel in incoming_relationships])),
                    'multi_hop_paths': multi_hop_paths[:3],  # Top 3 paths
                    'relevance_score': entity_scores.get(entity, 0)
                }
        
        # Enhanced answer generation
        if unique_relationships:
            # Group by relationship type for structured answers
            rel_by_type = {}
            for rel in unique_relationships:
                rel_type = rel['relation']
                if rel_type not in rel_by_type:
                    rel_by_type[rel_type] = []
                rel_by_type[rel_type].append(rel)
            
            # Build comprehensive detailed answer
            detailed_parts = []
            summary_parts = []
            
            for rel_type, rels in rel_by_type.items():
                if rel_type == 'FOUNDED':
                    founders = {}
                    for rel in rels:
                        founder = rel['source']
                        company = rel['target']
                        if founder not in founders:
                            founders[founder] = []
                        founders[founder].append(company)
                    
                    for founder, companies in founders.items():
                        detailed_parts.append(f"{founder} founded {', '.join(companies)}")
                        summary_parts.append(f"{founder} → {', '.join(companies)}")
                
                elif rel_type == 'LOCATED_IN':
                    locations = {}
                    for rel in rels:
                        entity = rel['source']
                        location = rel['target']
                        if entity not in locations:
                            locations[entity] = []
                        locations[entity].append(location)
                    
                    for entity, locs in locations.items():
                        detailed_parts.append(f"{entity} is located in {', '.join(locs)}")
                        summary_parts.append(f"{entity} → {', '.join(locs)}")
                
                elif rel_type == 'WORKS_FOR':
                    workers = {}
                    for rel in rels:
                        worker = rel['source']
                        company = rel['target']
                        if worker not in workers:
                            workers[worker] = []
                        workers[worker].append(company)
                    
                    for worker, companies in workers.items():
                        detailed_parts.append(f"{worker} works for {', '.join(companies)}")
                        summary_parts.append(f"{worker} → {', '.join(companies)}")
                
                elif rel_type == 'IS_A':
                    classifications = {}
                    for rel in rels:
                        source = rel['source']
                        target = rel['target']
                        if source not in classifications:
                            classifications[source] = []
                        classifications[source].append(target)
                    
                    for source, targets in classifications.items():
                        detailed_parts.append(f"{source} is a {', '.join(targets)}")
                        summary_parts.append(f"{source} → {', '.join(targets)}")
                
                elif rel_type == 'USES':
                    users = {}
                    for rel in rels:
                        user = rel['source']
                        tool = rel['target']
                        if user not in users:
                            users[user] = []
                        users[user].append(tool)
                    
                    for user, tools in users.items():
                        detailed_parts.append(f"{user} uses {', '.join(tools)}")
                        summary_parts.append(f"{user} → {', '.join(tools)}")
                
                else:
                    for rel in rels[:5]:  # Limit other relationships
                        detailed_parts.append(f"{rel['source']} {rel['relation'].lower()} {rel['target']}")
                        summary_parts.append(f"{rel['source']} → {rel['target']}")
            
            detailed_answer = '. '.join(detailed_parts) + '.'
            
            # Try to generate enhanced answer with LLM
            llm_answer = self._generate_answer_with_llm(question, retrieved_contents, entity_summary)
            
            if llm_answer:
                answer = llm_answer
                # Boost confidence for LLM-generated answers
                llm_confidence_boost = 0.2
            else:
                # Fallback to rule-based answer
                if summary_parts:
                    answer = f"Based on the knowledge graph, I found {len(unique_relationships)} relevant relationships: {'. '.join(summary_parts[:3])}."
                else:
                    answer = f"Based on the knowledge graph, I found {len(unique_relationships)} relevant relationships."
                llm_confidence_boost = 0
            
            # Calculate confidence based on multiple factors
            avg_confidence = np.mean([rel['confidence'] for rel in unique_relationships[:10]])
            semantic_boost = len([rel for rel in unique_relationships if rel['depth'] > 0]) * 0.1
            confidence = min(0.95, avg_confidence + semantic_boost + llm_confidence_boost)
            
            max_depth = max([rel['depth'] for rel in unique_relationships]) if unique_relationships else 0
            
        else:
            # Fallback answer when no relationships found
            top_entity = relevant_entities[0]
            entity_data = self.graph.nodes[top_entity]
            answer = f"I found the entity '{entity_data.get('text', top_entity)}' ({entity_data.get('type', 'UNKNOWN')}) but no specific relationships were identified."
            detailed_answer = f"The entity '{entity_data.get('text', top_entity)}' appears {entity_data.get('occurrences', 0)} times in the documents but no clear relationships were found."
            confidence = 0.3
            max_depth = 0
        
        return {
            'answer': answer,
            'confidence': confidence,
            'hops': max_depth,
            'context': str(relevant_entities[:5]),
            'reasoning_path': list(dict.fromkeys(reasoning_path))[:15],  # Remove duplicates, limit to 15
            'detailed_answer': detailed_answer,
            'relationships_found': len(unique_relationships),
            'top_entities': relevant_entities[:5],
            'retrieved_contents': retrieved_contents,
            'entity_summary': entity_summary,
            'multi_hop_paths_found': len([rel for rel in unique_relationships if rel['depth'] > 0]),
            'llm_enhanced': self.use_llm and llm_answer is not None,
            'question_intent': question_intent,
            'enhanced_question': enhanced_question
        }

# Test the system
if __name__ == "__main__":
    print("Testing Enhanced Knowledge Graph RAG System...")
    
    try:
        rag = KnowledgeGraphRAG(use_gpu=False)
        
        sample_docs = [
            "Elon Musk founded SpaceX. SpaceX is located in California.",
            "Steve Jobs founded Apple. Apple is based in Cupertino.",
            "Machine learning is a subset of artificial intelligence.",
            "The system uses advanced algorithms for data processing."
        ]
        
        rag.build_graph(sample_docs)
        
        # Test question answering
        result = rag.answer_question("What did Elon Musk found?")
        print(f"\nQuestion: What did Elon Musk found?")
        print(f"Answer: {result['answer']}")
        print(f"Confidence: {result['confidence']:.1%}")
        print(f"Detailed Answer: {result['detailed_answer']}")
        print(f"Relationships Found: {result['relationships_found']}")
        
        print("\nEnhanced system working successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
