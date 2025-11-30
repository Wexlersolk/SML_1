import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random
import time

class GraphDFSVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Graph Depth-First Search Visualizer")
        self.root.geometry("1200x800")
        
        # Graph data
        self.graph = nx.Graph()
        self.pos = None  # Node positions
        self.start_node = None
        self.goal_node = None
        self.search_order = []  # Order of node exploration
        self.path = []  # Found path
        self.explored_nodes = 0
        
        # Create GUI elements
        self.create_controls()
        self.create_graph_area()
        
        # Initialize with a default graph
        self.create_default_graph()
        
    def create_controls(self):
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(side=tk.TOP, fill=tk.X)
        
        ttk.Label(control_frame, text="Graph Controls:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Button(control_frame, text="Create Default Graph", 
                  command=self.create_default_graph).grid(row=1, column=0, padx=5, pady=2)
        ttk.Button(control_frame, text="Create Random Graph", 
                  command=self.create_random_graph).grid(row=1, column=1, padx=5, pady=2)
        ttk.Button(control_frame, text="Clear Graph", 
                  command=self.clear_graph).grid(row=1, column=2, padx=5, pady=2)
        
        ttk.Button(control_frame, text="Add Node", command=self.add_node).grid(row=2, column=0, padx=5, pady=2)
        ttk.Button(control_frame, text="Add Edge", command=self.add_edge).grid(row=2, column=1, padx=5, pady=2)
        ttk.Button(control_frame, text="Convert Edge to Directed", command=self.convert_edge_directed).grid(row=2, column=2, padx=5, pady=2)
        ttk.Button(control_frame, text="Convert Edge to Undirected", command=self.convert_edge_undirected).grid(row=2, column=3, padx=5, pady=2)
        
        ttk.Label(control_frame, text="Search Controls:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Button(control_frame, text="Set Start Node", command=self.set_start_node).grid(row=4, column=0, padx=5, pady=2)
        ttk.Button(control_frame, text="Set Goal Node", command=self.set_goal_node).grid(row=4, column=1, padx=5, pady=2)
        ttk.Button(control_frame, text="Run DFS", command=self.run_dfs).grid(row=4, column=2, padx=5, pady=2)
        ttk.Button(control_frame, text="Step DFS", command=self.step_dfs).grid(row=4, column=3, padx=5, pady=2)
        ttk.Button(control_frame, text="Reset Search", command=self.reset_search).grid(row=4, column=4, padx=5, pady=2)
        
        ttk.Label(control_frame, text="Traversal Order:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.order_var = tk.StringVar(value="Ascending")
        ttk.Radiobutton(control_frame, text="Ascending", variable=self.order_var, value="Ascending").grid(row=5, column=1, padx=5)
        ttk.Radiobutton(control_frame, text="Descending", variable=self.order_var, value="Descending").grid(row=5, column=2, padx=5)
        ttk.Radiobutton(control_frame, text="Random", variable=self.order_var, value="Random").grid(row=5, column=3, padx=5)
        
        ttk.Label(control_frame, text="Results:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.result_text = tk.Text(control_frame, height=4, width=80)
        self.result_text.grid(row=7, column=0, columnspan=5, padx=5, pady=2)
        
        ttk.Label(control_frame, text="Research Experiments:").grid(row=8, column=0, sticky=tk.W, pady=5)
        ttk.Button(control_frame, text="Compare Traversal Orders", command=self.compare_traversal_orders).grid(row=9, column=0, padx=5, pady=2)
        ttk.Button(control_frame, text="Swap Start/Goal", command=self.swap_start_goal).grid(row=9, column=1, padx=5, pady=2)
        ttk.Button(control_frame, text="Tree vs Graph", command=self.compare_tree_vs_graph).grid(row=9, column=2, padx=5, pady=2)
        ttk.Button(control_frame, text="Directed vs Undirected", command=self.compare_directed_vs_undirected).grid(row=9, column=3, padx=5, pady=2)
    
    def create_graph_area(self):
        graph_frame = ttk.Frame(self.root)
        graph_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.fig, self.ax = plt.subplots(figsize=(10, 8))
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_default_graph(self):
        self.graph.clear()
        for i in range(30):
            self.graph.add_node(i)
        for i in range(29):
            self.graph.add_edge(i, i+1)
        branches = [(0, 30), (5, 31), (10, 32), (15, 33), (20, 34), (25, 35)]
        for branch in branches:
            self.graph.add_edge(*branch)
        extra_edges = [(2, 7), (8, 13), (12, 18), (17, 22), (21, 27), (3, 28)]
        for edge in extra_edges:
            self.graph.add_edge(*edge)
        self.pos = nx.spring_layout(self.graph, seed=42)
        self.draw_graph()
        self.reset_search()
    
    def create_random_graph(self):
        self.graph.clear()
        n_nodes = random.randint(30, 40)
        n_edges = random.randint(30, 40)
        self.graph = nx.connected_watts_strogatz_graph(n_nodes, 3, 0.5)
        while self.graph.number_of_edges() < n_edges:
            u = random.randint(0, n_nodes-1)
            v = random.randint(0, n_nodes-1)
            if u != v and not self.graph.has_edge(u, v):
                self.graph.add_edge(u, v)
        self.pos = nx.spring_layout(self.graph, seed=random.randint(0, 100))
        self.draw_graph()
        self.reset_search()
    
    def clear_graph(self):
        self.graph.clear()
        self.pos = None
        self.reset_search()
        self.ax.clear()
        self.canvas.draw()
    
    def add_node(self):
        node_id = len(self.graph.nodes())
        self.graph.add_node(node_id)
        if self.pos is None:
            self.pos = {}
        self.pos[node_id] = (random.random(), random.random())
        self.draw_graph()
    
    def add_edge(self):
        try:
            u = simpledialog.askinteger("Add Edge", "Enter first node:")
            v = simpledialog.askinteger("Add Edge", "Enter second node:")
            if u is not None and v is not None and u != v:
                self.graph.add_edge(u, v)
                self.draw_graph()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add edge: {e}")
    
    def convert_edge_directed(self):
        try:
            u = simpledialog.askinteger("Convert Edge", "Enter first node:")
            v = simpledialog.askinteger("Convert Edge", "Enter second node:")
            if u is not None and v is not None and self.graph.has_edge(u, v):
                if not self.graph.is_directed():
                    self.graph = self.graph.to_directed()
                self.graph.remove_edge(u, v)
                self.graph.add_edge(u, v)
                self.draw_graph()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to convert edge: {e}")
    
    def convert_edge_undirected(self):
        try:
            u = simpledialog.askinteger("Convert Edge", "Enter first node:")
            v = simpledialog.askinteger("Convert Edge", "Enter second node:")
            if u is not None and v is not None and (self.graph.has_edge(u, v) or self.graph.has_edge(v, u)):
                if self.graph.is_directed():
                    self.graph = self.graph.to_undirected()
                if not self.graph.has_edge(u, v):
                    self.graph.add_edge(u, v)
                self.draw_graph()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to convert edge: {e}")
    
    def set_start_node(self):
        try:
            node = simpledialog.askinteger("Set Start Node", "Enter start node:")
            if node is not None and node in self.graph.nodes():
                self.start_node = node
                self.draw_graph()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to set start node: {e}")
    
    def set_goal_node(self):
        try:
            node = simpledialog.askinteger("Set Goal Node", "Enter goal node:")
            if node is not None and node in self.graph.nodes():
                self.goal_node = node
                self.draw_graph()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to set goal node: {e}")
    
    def run_dfs(self):
        if self.start_node is None or self.goal_node is None:
            messagebox.showwarning("Warning", "Please set both start and goal nodes.")
            return
        self.reset_search()
        visited = set()
        stack = [(self.start_node, [self.start_node])]
        while stack:
            current, path = stack.pop()
            if current == self.goal_node:
                self.path = path
                self.explored_nodes = len(visited)
                self.draw_graph()
                self.show_results()
                return
            if current not in visited:
                visited.add(current)
                self.search_order.append(current)
                neighbors = list(self.graph.neighbors(current))
                if self.order_var.get() == "Ascending":
                    neighbors.sort()
                elif self.order_var.get() == "Descending":
                    neighbors.sort(reverse=True)
                elif self.order_var.get() == "Random":
                    random.shuffle(neighbors)
                for neighbor in neighbors:
                    if neighbor not in visited:
                        stack.append((neighbor, path + [neighbor]))
                self.draw_graph()
                self.canvas.draw()
                self.root.update()
                time.sleep(0.5)
        self.explored_nodes = len(visited)
        self.draw_graph()
        self.show_results()
        messagebox.showinfo("Search Complete", "No path found from start to goal.")
    
    def step_dfs(self):
        if self.start_node is None or self.goal_node is None:
            messagebox.showwarning("Warning", "Please set both start and goal nodes.")
            return
        if not hasattr(self, 'dfs_visited'):
            self.dfs_visited = set()
            self.dfs_stack = [(self.start_node, [self.start_node])]
            self.search_order = []
        if self.dfs_stack:
            current, path = self.dfs_stack.pop()
            if current == self.goal_node:
                self.path = path
                self.explored_nodes = len(self.dfs_visited)
                self.draw_graph()
                self.show_results()
                messagebox.showinfo("Search Complete", "Path found!")
                delattr(self, 'dfs_visited')
                delattr(self, 'dfs_stack')
                return
            if current not in self.dfs_visited:
                self.dfs_visited.add(current)
                self.search_order.append(current)
                neighbors = list(self.graph.neighbors(current))
                if self.order_var.get() == "Ascending":
                    neighbors.sort()
                elif self.order_var.get() == "Descending":
                    neighbors.sort(reverse=True)
                elif self.order_var.get() == "Random":
                    random.shuffle(neighbors)
                for neighbor in neighbors:
                    if neighbor not in self.dfs_visited:
                        self.dfs_stack.append((neighbor, path + [neighbor]))
            self.draw_graph()
        else:
            self.explored_nodes = len(self.dfs_visited)
            self.draw_graph()
            self.show_results()
            messagebox.showinfo("Search Complete", "No path found from start to goal.")
            delattr(self, 'dfs_visited')
            delattr(self, 'dfs_stack')
    
    def reset_search(self):
        self.search_order = []
        self.path = []
        self.explored_nodes = 0
        if hasattr(self, 'dfs_visited'):
            delattr(self, 'dfs_visited')
        if hasattr(self, 'dfs_stack'):
            delattr(self, 'dfs_stack')
        self.draw_graph()
    
    def draw_graph(self):
        self.ax.clear()
        if self.graph.number_of_nodes() == 0:
            self.canvas.draw()
            return
        if self.graph.is_directed():
            nx.draw_networkx_edges(self.graph, self.pos, ax=self.ax, arrows=True, arrowsize=20, arrowstyle='->')
        else:
            nx.draw_networkx_edges(self.graph, self.pos, ax=self.ax)
        node_colors = []
        for node in self.graph.nodes():
            if node == self.start_node:
                node_colors.append('green')
            elif node == self.goal_node:
                node_colors.append('red')
            elif node in self.path:
                node_colors.append('yellow')
            elif node in self.search_order:
                node_colors.append('lightblue')
            else:
                node_colors.append('lightgray')
        nx.draw_networkx_nodes(self.graph, self.pos, ax=self.ax, node_color=node_colors, node_size=500)
        nx.draw_networkx_labels(self.graph, self.pos, ax=self.ax)
        self.ax.set_title("Graph Visualization")
        self.ax.axis('off')
        self.canvas.draw()
    
    def show_results(self):
        result = f"Start: {self.start_node}, Goal: {self.goal_node}\n"
        result += f"Traversal Order: {self.order_var.get()}\n"
        result += f"Explored Nodes: {self.explored_nodes}\n"
        if self.path:
            result += f"Path Found: {' -> '.join(map(str, self.path))}\n"
            result += f"Path Length: {len(self.path)-1}\n"
        else:
            result += "No path found.\n"
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, result)
    
    def compare_traversal_orders(self):
        if self.start_node is None or self.goal_node is None:
            messagebox.showwarning("Warning", "Please set both start and goal nodes.")
            return
        results = []
        orders = ["Ascending", "Descending", "Random"]
        for order in orders:
            self.reset_search()
            self.order_var.set(order)
            visited = set()
            stack = [(self.start_node, [self.start_node])]
            path_found = False
            explored_count = 0
            while stack:
                current, path = stack.pop()
                if current == self.goal_node:
                    path_found = True
                    explored_count = len(visited) + 1
                    break
                if current not in visited:
                    visited.add(current)
                    neighbors = list(self.graph.neighbors(current))
                    if order == "Ascending":
                        neighbors.sort()
                    elif order == "Descending":
                        neighbors.sort(reverse=True)
                    elif order == "Random":
                        random.shuffle(neighbors)
                    for neighbor in neighbors:
                        if neighbor not in visited:
                            stack.append((neighbor, path + [neighbor]))
            if not path_found:
                explored_count = len(visited)
            results.append(f"{order}: Explored {explored_count} nodes, Path {'Found' if path_found else 'Not Found'}")
        messagebox.showinfo("Traversal Order Comparison", "\n".join(results))
    
    def swap_start_goal(self):
        if self.start_node is not None and self.goal_node is not None:
            self.start_node, self.goal_node = self.goal_node, self.start_node
            self.reset_search()
            self.draw_graph()
    
    # --- Updated Tree vs Graph ---
    def compare_tree_vs_graph(self):
        if self.start_node is None or self.goal_node is None:
            messagebox.showwarning("Warning", "Please set both start and goal nodes.")
            return

        tree = nx.bfs_tree(self.graph, list(self.graph.nodes())[0])
        tree_search_order, tree_path = self.dfs_traverse(tree)
        graph_search_order, graph_path = self.dfs_traverse(self.graph)

        self.draw_tree_traversal(tree, tree_search_order, tree_path)

        messagebox.showinfo("Tree vs Graph Comparison",
                            f"Tree DFS: Explored {len(tree_search_order)} nodes, "
                            f"Path {'Found' if tree_path else 'Not Found'}\n"
                            f"Graph DFS: Explored {len(graph_search_order)} nodes, "
                            f"Path {'Found' if graph_path else 'Not Found'}")

    def dfs_traverse(self, graph):
        visited = set()
        stack = [(self.start_node, [self.start_node])]
        search_order = []
        path = []
        while stack:
            current, cur_path = stack.pop()
            if current == self.goal_node:
                path = cur_path
                search_order.append(current)
                break
            if current not in visited:
                visited.add(current)
                search_order.append(current)
                neighbors = list(graph.neighbors(current))
                neighbors.sort()
                for neighbor in neighbors:
                    if neighbor not in visited:
                        stack.append((neighbor, cur_path + [neighbor]))
        return search_order, path

    def draw_tree_traversal(self, tree, search_order, path):
        self.ax.clear()
        pos = nx.spring_layout(tree, seed=42)
        nx.draw(tree, pos, ax=self.ax, with_labels=True, node_color='lightgray', node_size=500)
        nx.draw_networkx_nodes(tree, pos, nodelist=search_order, node_color='lightblue', ax=self.ax, node_size=500)
        if path:
            nx.draw_networkx_nodes(tree, pos, nodelist=path, node_color='yellow', ax=self.ax, node_size=500)
        if self.start_node in tree.nodes():
            nx.draw_networkx_nodes(tree, pos, nodelist=[self.start_node], node_color='green', ax=self.ax, node_size=500)
        if self.goal_node in tree.nodes():
            nx.draw_networkx_nodes(tree, pos, nodelist=[self.goal_node], node_color='red', ax=self.ax, node_size=500)
        self.ax.set_title("Tree DFS Traversal Visualization")
        self.ax.axis('off')
        self.canvas.draw()

    def compare_directed_vs_undirected(self):
        undirected = self.graph.to_undirected()
        directed = self.graph.to_directed()
        undirected_order, undirected_path = self.dfs_traverse(undirected)
        directed_order, directed_path = self.dfs_traverse(directed)
        messagebox.showinfo("Directed vs Undirected Comparison",
                            f"Undirected DFS: Explored {len(undirected_order)} nodes, "
                            f"Path {'Found' if undirected_path else 'Not Found'}\n"
                            f"Directed DFS: Explored {len(directed_order)} nodes, "
                            f"Path {'Found' if directed_path else 'Not Found'}")

if __name__ == "__main__":
    root = tk.Tk()
    app = GraphDFSVisualizer(root)
    root.mainloop()
