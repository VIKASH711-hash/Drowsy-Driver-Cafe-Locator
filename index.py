import streamlit as st
import osmnx as ox
import networkx as nx
import folium
from streamlit_folium import st_folium
from geopy.geocoders import Nominatim

st.set_page_config(page_title="Cafe Locator AI")
st.title("☕ Drowsy Driver Cafe Locator")

# Inputs for real-world integration
start_addr = st.text_input("Current Location", "KIIT University, Bhubaneswar")

if st.button("Find Nearest Cafe"):
    with st.spinner("Analyzing real-time map data..."):
        geolocator = Nominatim(user_agent="kiit_ai_lab_project")
        
        # 1. Geocoding: Convert text address to map coordinates
        loc = geolocator.geocode(start_addr)
        if loc:
            start_point = (loc.latitude, loc.longitude)
            
            # 2. Load the map graph (Assignment 2: Navigation Problem)
            # Fetching road data within a 2.5km radius
            G = ox.graph_from_point(start_point, dist=2500, network_type='drive')
            
            # 3. Find Real Cafes (Assignment 3: Search for Treasure)
            # We treat cafes as our "treasure" nodes
            cafes = ox.features_from_point(start_point, tags={"amenity": "cafe"}, dist=3000)
            
            if not cafes.empty:
                # Find the nearest cafe coordinate
                cafe_geom = cafes.geometry.iloc[0].centroid
                cafe_point = (cafe_geom.y, cafe_geom.x)
                
                # 4. Map coordinates to graph nodes for the search algorithm
                start_node = ox.distance.nearest_nodes(G, X=start_point[1], Y=start_point[0])
                cafe_node = ox.distance.nearest_nodes(G, X=cafe_point[1], Y=cafe_point[0])
                
                # 5. A* Algorithm (Assignment 6: Path Planning)
                # Using 'length' as g(n) and Euclidean distance as h(n)
                route_astar = nx.astar_path(G, start_node, cafe_node, weight='length')
                
                # 6. BFS for Comparative Study (Assignment 10)
                # BFS explores nodes layer-by-layer regardless of distance
                route_bfs = nx.shortest_path(G, start_node, cafe_node) 
                
                st.success("Optimal Route Found using A* Search!")
                
                # 7. Visualization (Assignment 6 Task)
                m = ox.plot_route_folium(G, route_astar, route_color="blue")
                st_folium(m, width=700)
                
                # 8. Performance Comparison Table (Assignment 10)
                st.subheader("Algorithm Performance Comparison")
                st.table({
                    "Metric": ["Nodes in Path", "Search Type", "Optimality"],
                    "A* Search": [len(route_astar), "Heuristic-guided", "Optimal (Weighted)"],
                    "BFS": [len(route_bfs), "Uninformed", "Optimal (Unweighted)"]
                })
            else:
                st.error("No cafes found nearby. Try a different location.")