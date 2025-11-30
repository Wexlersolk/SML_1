import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import customtkinter as ctk
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random
import time

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class GraphDFSVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("DFS Visualizer")

        # Graph data
        self.graph = nx.Graph()
        self.pos = {}
        self.start_node = None
        self.goal_node = None
        self.search_order = []
        self.path = []
        self.visited = set()
        self.stack = []
        self.step_mode = False
        self.directed = False
        self.traversal_order = "ascending"

        # UI
        self.create_widgets()
        self.create_controls()

    def create_widgets(self):
        # Left panel
        self.left_frame = ctk.CTkFrame(self.root, width=200)
        self.left_frame.pack(side="left", fill="y")

        # Right panel (graph)
        self.right_frame = ctk.CTkFrame(self.root)
        self.right_frame.pack(side="right", expand=True, fill="both")

        self.fig, self.ax = plt.subplots(figsize=(7, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas.get_tk_widget().pack(expand=True, fill="both")

        # Results box
        self.result_text = scrolledtext.ScrolledText(
            self.left_frame, height=10, wrap="word"
        )
        self.result_text.pack(fill="x", pady=5)

    def create_controls(self):
        ttk.Button(
            self.left_frame, text="Create Random Graph", command=self.create_random_graph
        ).pack(fill="x", pady=2)
        ttk.Button(
            self.left_frame, text="Set Start Node", command=self.set_start_node
        ).pack(fill="x", pady=2)
        ttk.Button(
            self.left_frame, text="Set Goal Node", command=self.set_goal_node
        ).pack(fill="x", pady=2)
        ttk.Button(
            self.left_frame, text="Run DFS", command=self.run_dfs
        ).pack(fill="x", pady=2)
        ttk.Button(
            self.left_frame, text="Step DFS", command=self.step_dfs
        ).pack(fill="x", pady=2)
        ttk.Button(
            self.left_frame, text="Reset", command=self.reset_search
        ).pack(fill="x", pady=2)
        ttk.Button(
            self.left_frame, text="Swap Start/Goal", command=self.swap_start_goal
        ).pack(fill="x", pady=2)

        # Traversal order selector
        ttk.Label(self.left_frame, text="Traversal Order:").pack(pady=2)
        order_box = ttk.Combobox(
            self.left_frame,
            values=["ascending", "descending", "random"],
            state="readonly",
        )
        order_box.set("ascending")
        order_box.pack(fill="x", pady=2)
        order_box.bind(
            "<<ComboboxSelected>>", lambda e: self.set_traversal_order(order_box.get())
        )

    def create_random_graph(self):
        self.graph.clear()
        n = random.randint(30, 40)
        p = random.uniform(0.05, 0.1)
        self.graph = nx.gnp_random_graph(n, p, directed=self.directed)
        self.pos = nx.spring_layout(self.graph, seed=42)
        self.reset_search()
        self.draw_graph()
        self.result_text.insert("end", f"Created random graph with {n} nodes.\n")
        self.result_text.see("end")

    def set_start_node(self):
        node = self.ask_node("Enter start node:")
        if node is not None and node in self.graph.nodes:
            self.start_node = node
            self.result_text.insert("end", f"Start node set to {node}\n")
            self.result_text.see("end")
            self.draw_graph()

    def set_goal_node(self):
        node = self.ask_node("Enter goal node:")
        if node is not None and node in self.graph.nodes:
            self.goal_node = node
            self.result_text.insert("end", f"Goal node set to {node}\n")
            self.result_text.see("end")
            self.draw_graph()

    def ask_node(self, prompt):
        try:
            node = int(simpledialog.askstring("Input", prompt))
            return node
        except Exception:
            return None

    def reset_search(self):
        self.search_order = []
        self.path = []
        self.visited = set()
        self.stack = []
        self.step_mode = False
        self.draw_graph()
        self.result_text.insert("end", "Search reset.\n")
        self.result_text.see("end")

    def run_dfs(self):
        if self.start_node is None or self.goal_node is None:
            messagebox.showwarning("Warning", "Set both start and goal nodes.")
            return
        self.search_order = []
        self.path = []
        self.visited = set()
        self.stack = [self.start_node]

        while self.stack:
            current = self.stack.pop()
            if current not in self.visited:
                self.visited.add(current)
                self.search_order.append(current)
                self.draw_graph()
                self.root.update()
                time.sleep(0.2)

                if current == self.goal_node:
                    self.path = self.reconstruct_path()
                    break

                neighbors = list(self.graph.neighbors(current))
                neighbors = self.sort_neighbors(neighbors)
                for n in neighbors:
                    if n not in self.visited:
                        self.stack.append(n)

        self.show_results()

    def step_dfs(self):
        if self.start_node is None or self.goal_node is None:
            messagebox.showwarning("Warning", "Set both start and goal nodes.")
            return
        if not self.step_mode:
            self.search_order = []
            self.path = []
            self.visited = set()
            self.stack = [self.start_node]
            self.step_mode = True

        if self.stack:
            current = self.stack.pop()
            if current not in self.visited:
                self.visited.add(current)
                self.search_order.append(current)
                if current == self.goal_node:
                    self.path = self.reconstruct_path()
                    self.step_mode = False
                    self.show_results()
                else:
                    neighbors = list(self.graph.neighbors(current))
                    neighbors = self.sort_neighbors(neighbors)
                    for n in neighbors:
                        if n not in self.visited:
                            self.stack.append(n)
        self.draw_graph()

    def sort_neighbors(self, neighbors):
        if self.traversal_order == "ascending":
            return sorted(neighbors)
        elif self.traversal_order == "descending":
            return sorted(neighbors, reverse=True)
        elif self.traversal_order == "random":
            random.shuffle(neighbors)
            return neighbors
        return neighbors

    def reconstruct_path(self):
        # simple reconstruction based on visited order (not guaranteed shortest)
        if self.goal_node in self.visited:
            return self.search_order
        return []

    def show_results(self):
        self.result_text.insert("end", f"DFS finished.\n")
        self.result_text.insert("end", f"Search order: {self.search_order}\n")
        if self.path:
            self.result_text.insert("end", f"Path found: {self.path}\n")
        else:
            self.result_text.insert("end", "No path found.\n")
        self.result_text.see("end")

    def draw_graph(self):
        self.ax.clear()
        color_map = []
        for node in self.graph.nodes:
            if node == self.start_node:
                color_map.append("green")
            elif node == self.goal_node:
                color_map.append("red")
            elif node in self.path:
                color_map.append("yellow")
            elif node in self.visited:
                color_map.append("lightblue")
            else:
                color_map.append("gray")

        nx.draw(
            self.graph,
            self.pos,
            ax=self.ax,
            with_labels=True,
            node_color=color_map,
            node_size=500,
            font_size=8,
        )
        self.canvas.draw()

    def set_traversal_order(self, order):
        self.traversal_order = order
        self.result_text.insert("end", f"Traversal order set to {order}\n")
        self.result_text.see("end")

    def swap_start_goal(self):
        """Swap start and goal nodes."""
        if self.start_node is None or self.goal_node is None:
            self.result_text.insert(
                "end", "⚠️ Cannot swap: Start or Goal not set.\n"
            )
            self.result_text.see("end")
            return
        self.start_node, self.goal_node = self.goal_node, self.start_node
        self.result_text.insert(
            "end",
            f"🔄 Swapped start and goal: Start={self.start_node}, Goal={self.goal_node}\n",
        )
        self.result_text.see("end")
        self.draw_graph()


def main():
    root = ctk.CTk()
    app = GraphDFSVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    from tkinter import simpledialog  # must import here for dialogs
    main()
