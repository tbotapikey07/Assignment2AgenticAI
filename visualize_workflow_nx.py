import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
from typing import List, Optional, Dict, Any

# Track the active path during execution
active_path: List[str] = []

def update_active_path(node: str):
    """Update the active path for visualization"""
    global active_path
    active_path.append(node)

def reset_active_path():
    """Reset the active path"""
    global active_path
    active_path = []

def generate_workflow_graph(active_node: str = None):
    """Generate and display the workflow graph using NetworkX and Matplotlib"""
    # Create a directed graph
    G = nx.DiGraph()
    
    # Add nodes with their types
    nodes = [
        ('Start', {'type': 'start'}),
        ('Classify Query', {'type': 'process'}),
        ('Handle General', {'type': 'process'}),
        ('Fetch News', {'type': 'process'}),
        ('End', {'type': 'end'})
    ]
    
    # Add edges with labels
    edges = [
        ('Start', 'Classify Query', {'label': 'query'}),
        ('Classify Query', 'Handle General', {'label': 'general', 'color': 'green'}),
        ('Classify Query', 'Fetch News', {'label': 'news', 'color': 'blue'}),
        ('Handle General', 'End', {'label': 'response'}),
        ('Fetch News', 'End', {'label': 'response'})
    ]
    
    G.add_nodes_from(nodes)
    G.add_edges_from([(u, v) for u, v, _ in edges])
    
    # Set up the plot
    plt.figure(figsize=(10, 8))
    pos = nx.spring_layout(G, seed=42)  # For consistent layout
    
    # Draw nodes with different styles based on active state
    node_colors = []
    node_sizes = []
    for node in G.nodes():
        # Set node size
        node_sizes.append(2500 if node == active_node else 2000)
        
        # Set node color based on state
        if node == active_node:
            node_colors.append('#FFC107')  # Yellow for active node
        elif node == 'Start':
            node_colors.append('#4CAF50')  # Green
        elif node == 'End':
            node_colors.append('#F44336')  # Red
        else:
            node_colors.append('#2196F3')  # Blue
    
    # Draw the graph
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=2000, alpha=0.8)
    nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold')
    
    # Highlight active path
    active_edges = []
    if active_path:
        for i in range(len(active_path) - 1):
            if G.has_edge(active_path[i], active_path[i+1]):
                active_edges.append((active_path[i], active_path[i+1]))
    
    # Draw edges with labels and arrows
    for u, v, data in edges:
        # Determine edge style based on active path
        is_active = (u, v) in active_edges
        edge_color = '#FF9800' if is_active else data.get('color', 'gray')
        edge_width = 4 if is_active else 2
        edge_alpha = 1.0 if is_active else 0.7
        
        # Draw the edge
        nx.draw_networkx_edges(G, pos, edgelist=[(u, v)], 
                              width=edge_width, alpha=edge_alpha, 
                              edge_color=edge_color, arrowsize=20, 
                              connectionstyle=f'arc3,rad=0.1')
        
        # Add edge labels with highlight if active
        x = (pos[u][0] + pos[v][0]) / 2
        y = (pos[u][1] + pos[v][1]) / 2
        bbox_props = dict(
            boxstyle="round,pad=0.3",
            facecolor='#FFF9C4' if is_active else 'white',
            edgecolor='#FFC107' if is_active else 'none',
            alpha=0.9
        )
        plt.text(x, y, data['label'], 
                 bbox=bbox_props,
                 ha='center', va='center', 
                 fontsize=8, fontweight='bold' if is_active else 'normal')
    
    plt.title("NewsGenie Workflow")
    plt.axis('off')
    
    # Display the plot in Streamlit
    st.pyplot(plt.gcf())
    plt.close()

def show_workflow_info(active_node: str = None):
    """Display workflow information and controls"""
    st.title("📊 NewsGenie Workflow Visualization")
    
    # Add description with status
    status = ""
    if active_node:
        status = f"🟢 **Current Status**: Processing at '{active_node}'"
    
    st.markdown(f"""
    ## Workflow Overview
    {status}
    
    This interactive visualization shows how NewsGenie processes different types of queries:
    - 🟢 **Start**: Entry point for all queries
    - 🔵 **Classify Query**: Determines if the query is news-related or general
    - 🟠 **Handle General**: Processes general queries using LLM
    - 🟣 **Fetch News**: Retrieves news based on the specified category
    - 🔴 **End**: Returns the response to the user
    
    *The active path is highlighted in orange.*
    """)
    
    # Add interactive controls
    # if st.button("🔄 Regenerate Workflow"):
    #     # st.experimental_rerun()
    
    # Display the graph with current active node
    st.markdown("### Workflow Diagram")
    generate_workflow_graph(active_node)
    
    # Add some styling
    st.markdown("""
    <style>
        .stButton>button {
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        .stButton>button:hover {
            background-color: #45a049;
        }
    </style>
    """, unsafe_allow_html=True)

def demo_workflow():
    """Demo the workflow with animated steps"""
    import time
    
    # Show each step with a delay
    steps = ['Start', 'Classify Query', 'Handle General', 'End']
    
    placeholder = st.empty()
    
    for step in steps:
        with placeholder.container():
            show_workflow_info(step)
            time.sleep(1.5)
    
    # Show completion
    with placeholder.container():
        show_workflow_info()
        st.success("✅ Workflow completed successfully!")

if __name__ == "__main__":
    # For demo purposes, show the animated workflow
    # In actual usage, pass the current node from app.py
    demo_workflow()
