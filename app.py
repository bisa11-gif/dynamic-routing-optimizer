import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt

# Page Configuration
st.set_page_config(page_title="Dynamic Routing Optimizer", layout="wide")

st.title("🌐 Dynamic Routing Optimization Simulator")
st.markdown("Simulating adaptive data packet routing in dynamic network topologies.")

# Initialize Default Network Graph in Session State safely
if 'graph' not in st.session_state:
    G = nx.Graph()
    initial_edges = [
        ('Router_A', 'Router_B', 10),
        ('Router_A', 'Router_C', 15),
        ('Router_B', 'Router_D', 12),
        ('Router_C', 'Router_D', 10),
        ('Router_B', 'Router_E', 25),
        ('Router_D', 'Router_E', 5),
        ('Router_E', 'Router_F', 8)
    ]
    for u, v, w in initial_edges:
        G.add_edge(u, v, weight=w, status="Active")
    st.session_state.graph = G

G = st.session_state.graph

# Sidebar Controls for Dynamic Simulation
st.sidebar.header("🛠️ Network Control Panel")

# Source and Destination Selection
nodes = list(G.nodes())
source = st.sidebar.selectbox("Select Source Router:", nodes, index=0)
target = st.sidebar.selectbox("Select Destination Router:", nodes, index=len(nodes)-1)

st.sidebar.markdown("---")
st.sidebar.subheader("⚡ Simulate Network Changes")

# Control Edge Status and Latency dynamically
edges_list = list(G.edges())
selected_edge = st.sidebar.selectbox("Select Connection (Edge):", edges_list)

col1, col2 = st.sidebar.columns(2)
with col1:
    current_weight = int(G[selected_edge[0]][selected_edge[1]]['weight'])
    new_latency = st.number_input("Adjust Delay (ms):", min_value=1, max_value=200, value=current_weight)
with col2:
    is_active = G[selected_edge[0]][selected_edge[1]]['status'] == "Active"
    link_active = st.checkbox("Link Active", value=is_active)

# Update Graph Parameters
G[selected_edge[0]][selected_edge[1]]['weight'] = new_latency
G[selected_edge[0]][selected_edge[1]]['status'] = "Active" if link_active else "Broken"

# Dynamic Routing Calculation (Dijkstra's Algorithm)
active_subgraph = nx.Graph()
for u, v, d in G.edges(data=True):
    if d['status'] == "Active":
        active_subgraph.add_edge(u, v, weight=d['weight'])

try:
    path = nx.dijkstra_path(active_subgraph, source=source, target=target, weight='weight')
    path_length = nx.dijkstra_path_length(active_subgraph, source=source, target=target, weight='weight')
    path_found = True
except (nx.NetworkXNoPath, nx.NodeNotFound):
    path_found = False
    path = []
    path_length = 0

# Display Metrics
m1, m2, m3 = st.columns(3)
m1.metric("Selected Route Status", "Optimal Path Found" if path_found else "Destination Unreachable")
m2.metric("Total Latency (ms)", f"{path_length} ms" if path_found else "N/A")
m3.metric("Hops Count", f"{len(path)-1}" if path_found else "N/A")

st.markdown("---")

# Visual Network Graph
fig, ax = plt.subplots(figsize=(10, 6))
pos = nx.spring_layout(G, seed=42)

edge_colors = []
edge_widths = []

path_edges = list(zip(path[:-1], path[1:])) if path_found else []

for u, v, d in G.edges(data=True):
    if d['status'] == "Broken":
        edge_colors.append("red")
        edge_widths.append(1.5)
    elif (u, v) in path_edges or (v, u) in path_edges:
        edge_colors.append("limegreen")
        edge_widths.append(4.0)
    else:
        edge_colors.append("gray")
        edge_widths.append(1.5)

nx.draw_networkx_nodes(G, pos, node_color='skyblue', node_size=1200, ax=ax)
nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold', ax=ax)
nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=edge_widths, ax=ax)

# Edge Labels (Latency Weights)
edge_labels = {(u, v): f"{d['weight']}ms" if d['status'] == "Active" else "OFFLINE" for u, v, d in G.edges(data=True)}
nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8, ax=ax)

plt.title("Real-Time Topology Map", fontsize=14)
st.pyplot(fig)

# Table showing Current Active Route
if path_found:
    st.success(f"**Current Optimal Route:** {' ➔ '.join(path)}")
else:
    st.error("⚠️ Network Disconnected: No active path exists between selected source and destination.")