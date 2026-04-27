import tkinter as tk
from tkinter import messagebox
import time
import math
from queue import PriorityQueue, Queue

# Constants
WIDTH = 800
ROWS = 40
SQUARE_SIZE = WIDTH // ROWS

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
HOSPITAL_COLOR = "orange"
EMERGENCY_COLOR = "purple"
VISITED_COLOR = "light blue"
OPEN_COLOR = "light green"
PATH_ASTAR = "red"
PATH_BFS = "blue"
PATH_DFS = "green"
HOME_COLOR = "cyan"
TREE_COLOR = "dark green"
ZAIN_COLOR = "pink"

class Node:
    def __init__(self, row, col, canvas):
        self.row = row
        self.col = col
        self.x = row * SQUARE_SIZE
        self.y = col * SQUARE_SIZE
        self.color = "white"
        self.neighbors = []
        self.canvas = canvas
        self.rect_id = self.canvas.create_rectangle(self.x, self.y, self.x + SQUARE_SIZE, self.y + SQUARE_SIZE, fill=self.color, outline="gray")

    def get_pos(self):
        return self.row, self.col

    def is_closed(self):
        return self.color == VISITED_COLOR

    def is_open(self):
        return self.color == OPEN_COLOR

    def is_wall(self):
        return self.color in ["black", HOME_COLOR, TREE_COLOR, ZAIN_COLOR]

    def is_start(self):
        return self.color == HOSPITAL_COLOR

    def is_end(self):
        return self.color == EMERGENCY_COLOR

    def change_color(self, color):
        if self.color != color:
            self.color = color
            self.canvas.itemconfig(self.rect_id, fill=self.color)

    def reset(self):
        self.change_color("white")

    def make_start(self):
        self.change_color(HOSPITAL_COLOR)

    def make_closed(self):
        self.change_color(VISITED_COLOR)

    def make_open(self):
        self.change_color(OPEN_COLOR)

    def make_wall(self):
        self.change_color("black")

    def make_end(self):
        self.change_color(EMERGENCY_COLOR)

    def make_path(self, color):
        self.change_color(color)

    def draw(self, canvas):
        pass # No longer needed, handled by itemconfig

    def update_neighbors(self, grid):
        self.neighbors = []
        if self.row < ROWS - 1 and not grid[self.row + 1][self.col].is_wall(): # DOWN
            self.neighbors.append(grid[self.row + 1][self.col])
        if self.row > 0 and not grid[self.row - 1][self.col].is_wall(): # UP
            self.neighbors.append(grid[self.row - 1][self.col])
        if self.col < ROWS - 1 and not grid[self.row][self.col + 1].is_wall(): # RIGHT
            self.neighbors.append(grid[self.row][self.col + 1])
        if self.col > 0 and not grid[self.row][self.col - 1].is_wall(): # LEFT
            self.neighbors.append(grid[self.row][self.col - 1])

def h(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    return abs(x1 - x2) + abs(y1 - y2)

class PathFinderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Path Finding Visualizer")
        
        self.start_node = None
        self.end_node = None
        
        self.canvas = tk.Canvas(root, width=WIDTH, height=WIDTH, bg="white")
        self.canvas.pack(side=tk.LEFT)
        
        self.grid = [[Node(i, j, self.canvas) for j in range(ROWS)] for i in range(ROWS)]
        
        self.canvas.bind("<B1-Motion>", self.handle_click)
        self.canvas.bind("<Button-1>", self.handle_click)
        self.canvas.bind("<B3-Motion>", self.handle_right_click)
        self.canvas.bind("<Button-3>", self.handle_right_click)

        self.control_frame = tk.Frame(root, padx=25, pady=20, bg="#ecf0f1", relief=tk.RIDGE, borderwidth=2)
        self.control_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(self.control_frame, text="PATH FINDING VISUALIZER", font=("Segoe UI", 18, "bold"), bg="#ecf0f1", fg="#2c3e50").pack(pady=(0, 20))
        
        lbl_opts = {"font": ("Segoe UI", 13, "bold"), "bg": "#ecf0f1", "fg": "#34495e"}
        radio_opts = {"font": ("Segoe UI", 11, "bold"), "bg": "#ecf0f1", "fg": "#2c3e50", "activebackground": "#ecf0f1", "selectcolor": "#bdc3c7", "cursor": "hand2"}
        btn_opts = {"font": ("Segoe UI", 11, "bold"), "width": 19, "relief": tk.RAISED, "bd": 3, "cursor": "hand2"}

        self.mode_var = tk.StringVar(value="START")
        tk.Label(self.control_frame, text="🔧 TOOLS", **lbl_opts).pack(pady=(5, 5), anchor=tk.W)
        tk.Radiobutton(self.control_frame, text="📍 Place Start", variable=self.mode_var, value="START", **radio_opts).pack(anchor=tk.W)
        tk.Radiobutton(self.control_frame, text="🏁 Place End", variable=self.mode_var, value="END", **radio_opts).pack(anchor=tk.W)
        tk.Radiobutton(self.control_frame, text="🧱 Place Wall", variable=self.mode_var, value="WALL", **radio_opts).pack(anchor=tk.W)
        tk.Radiobutton(self.control_frame, text="🧼 Erase", variable=self.mode_var, value="ERASE", **radio_opts).pack(anchor=tk.W)

        tk.Label(self.control_frame, text="⚙️ ALGORITHMS", **lbl_opts).pack(pady=(20, 5), anchor=tk.W)
        self.algo_var = tk.StringVar(value="A*")
        tk.Radiobutton(self.control_frame, text="A* Search", variable=self.algo_var, value="A*", **radio_opts).pack(anchor=tk.W)
        tk.Radiobutton(self.control_frame, text="BFS", variable=self.algo_var, value="BFS", **radio_opts).pack(anchor=tk.W)
        tk.Radiobutton(self.control_frame, text="DFS", variable=self.algo_var, value="DFS", **radio_opts).pack(anchor=tk.W)

        tk.Button(self.control_frame, text="▶ RUN ALGORITHM", command=self.run_algo, bg="#2ecc71", fg="white", activebackground="#27ae60", activeforeground="white", **btn_opts).pack(pady=(25, 8))
        tk.Button(self.control_frame, text="🔄 COMPARE ALL", command=self.compare_all, bg="#f1c40f", fg="black", activebackground="#f39c12", **btn_opts).pack(pady=8)
        tk.Button(self.control_frame, text="🧹 CLEAR PATH", command=self.clear_path, bg="#3498db", fg="white", activebackground="#2980b9", activeforeground="white", **btn_opts).pack(pady=8)
        tk.Button(self.control_frame, text="💣 CLEAR BOARD", command=self.clear_board, bg="#e74c3c", fg="white", activebackground="#c0392b", activeforeground="white", **btn_opts).pack(pady=8)
        
        self.stats_label = tk.Label(self.control_frame, text="", justify=tk.LEFT, font=("Consolas", 11, "bold"), bg="#ecf0f1", fg="#2c3e50")
        self.stats_label.pack(pady=20)

        self.draw_grid()

    def get_clicked_pos(self, event):
        row = event.x // SQUARE_SIZE
        col = event.y // SQUARE_SIZE
        if row >= ROWS: row = ROWS - 1
        if col >= ROWS: col = ROWS - 1
        if row < 0: row = 0
        if col < 0: col = 0
        return row, col

    def handle_click(self, event):
        row, col = self.get_clicked_pos(event)
        node = self.grid[row][col]
        mode = self.mode_var.get()

        if mode == "START":
            if self.start_node:
                self.start_node.reset()
            self.start_node = node
            self.start_node.make_start()
            if self.end_node == node:
                self.end_node = None
        elif mode == "END":
            if self.end_node:
                self.end_node.reset()
            self.end_node = node
            self.end_node.make_end()
            if self.start_node == node:
                self.start_node = None
        elif mode == "WALL":
            if node != self.start_node and node != self.end_node:
                node.make_wall()
        elif mode == "ERASE":
            node.reset()
            if node == self.start_node:
                self.start_node = None
            elif node == self.end_node:
                self.end_node = None

        self.draw_grid()

    def handle_right_click(self, event):
        row, col = self.get_clicked_pos(event)
        node = self.grid[row][col]
        node.reset()
        if node == self.start_node:
            self.start_node = None
        elif node == self.end_node:
            self.end_node = None
        self.draw_grid()

    def draw_grid(self):
        self.root.update_idletasks()

    def clear_path(self):
        for row in self.grid:
            for node in row:
                if not node.is_wall() and not node.is_start() and not node.is_end():
                    node.reset()
        self.draw_grid()

    def clear_board(self):
        self.start_node = None
        self.end_node = None
        for row in self.grid:
            for node in row:
                node.reset()
        self.draw_grid()
        self.stats_label.config(text="")

    def reconstruct_path(self, came_from, current, color):
        path_len = 0
        while current in came_from:
            current = came_from[current]
            if current != self.start_node:
                current.make_path(color)
            path_len += 1
            self.draw_grid()
        return path_len

    def update_all_neighbors(self):
        for row in self.grid:
            for node in row:
                node.update_neighbors(self.grid)

    def run_astar(self, draw=True, path_color=PATH_ASTAR):
        count = 0
        open_set = PriorityQueue()
        open_set.put((0, count, self.start_node))
        came_from = {}
        g_score = {node: float("inf") for row in self.grid for node in row}
        g_score[self.start_node] = 0
        f_score = {node: float("inf") for row in self.grid for node in row}
        f_score[self.start_node] = h(self.start_node.get_pos(), self.end_node.get_pos())
        
        open_set_hash = {self.start_node}
        visited_nodes = 0
        start_time = time.time()

        while not open_set.empty():
            current = open_set.get()[2]
            open_set_hash.remove(current)

            if current == self.end_node:
                path_len = self.reconstruct_path(came_from, self.end_node, path_color) if draw else self.get_path_len(came_from, self.end_node)
                self.end_node.make_end()
                return visited_nodes, path_len, time.time() - start_time

            for neighbor in current.neighbors:
                temp_g_score = g_score[current] + 1
                if temp_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = temp_g_score
                    f_score[neighbor] = temp_g_score + h(neighbor.get_pos(), self.end_node.get_pos())
                    if neighbor not in open_set_hash:
                        count += 1
                        open_set.put((f_score[neighbor], count, neighbor))
                        open_set_hash.add(neighbor)
                        if neighbor != self.end_node and neighbor != self.start_node:
                            neighbor.make_open()
            
            if draw and current != self.start_node:
                current.make_closed()
                self.draw_grid()
            visited_nodes += 1
            
        return visited_nodes, 0, time.time() - start_time

    def run_bfs(self, draw=True, path_color=PATH_BFS):
        queue = Queue()
        queue.put(self.start_node)
        came_from = {}
        visited = {self.start_node}
        visited_nodes = 0
        start_time = time.time()

        while not queue.empty():
            current = queue.get()

            if current == self.end_node:
                path_len = self.reconstruct_path(came_from, self.end_node, path_color) if draw else self.get_path_len(came_from, self.end_node)
                self.end_node.make_end()
                return visited_nodes, path_len, time.time() - start_time

            for neighbor in current.neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    queue.put(neighbor)
                    if neighbor != self.end_node and neighbor != self.start_node:
                        neighbor.make_open()

            if draw and current != self.start_node:
                current.make_closed()
                self.draw_grid()
            visited_nodes += 1

        return visited_nodes, 0, time.time() - start_time

    def run_dfs(self, draw=True, path_color=PATH_DFS):
        stack = [self.start_node]
        came_from = {}
        visited = {self.start_node}
        visited_nodes = 0
        start_time = time.time()

        while stack:
            current = stack.pop()

            if current == self.end_node:
                path_len = self.reconstruct_path(came_from, self.end_node, path_color) if draw else self.get_path_len(came_from, self.end_node)
                self.end_node.make_end()
                return visited_nodes, path_len, time.time() - start_time

            for neighbor in current.neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    stack.append(neighbor)
                    if neighbor != self.end_node and neighbor != self.start_node:
                        neighbor.make_open()
            
            if draw and current != self.start_node:
                current.make_closed()
                self.draw_grid()
            visited_nodes += 1

        return visited_nodes, 0, time.time() - start_time

    def get_path_len(self, came_from, current):
        path_len = 0
        while current in came_from:
            current = came_from[current]
            path_len += 1
        return path_len

    def run_algo(self):
        if not self.start_node or not self.end_node:
            messagebox.showwarning("Warning", "Please place both Start and End nodes.")
            return

        self.clear_path()
        self.update_all_neighbors()
        
        algo = self.algo_var.get()
        if algo == "A*":
            v_nodes, path_len, t = self.run_astar(draw=True, path_color=PATH_ASTAR)
        elif algo == "BFS":
            v_nodes, path_len, t = self.run_bfs(draw=True, path_color=PATH_BFS)
        elif algo == "DFS":
            v_nodes, path_len, t = self.run_dfs(draw=True, path_color=PATH_DFS)
            
        self.stats_label.config(text=f"{algo} Stats:\nVisited: {v_nodes}\nPath Length: {path_len}\nTime: {t:.4f}s")
        self.draw_grid()

    def compare_all(self):
        if not self.start_node or not self.end_node:
            messagebox.showwarning("Warning", "Please place both Start and End nodes.")
            return

        self.update_all_neighbors()
        
        # Run blindly to gather stats
        self.clear_path()
        v_a, p_a, t_a = self.run_astar(draw=False)
        self.clear_path()
        v_b, p_b, t_b = self.run_bfs(draw=False)
        self.clear_path()
        v_d, p_d, t_d = self.run_dfs(draw=False)
        
        self.clear_path()
        
        # Redraw paths over each other
        if p_d > 0: self.run_dfs(draw=False, path_color=PATH_DFS)
        if p_b > 0: self.run_bfs(draw=False, path_color=PATH_BFS)
        if p_a > 0: self.run_astar(draw=False, path_color=PATH_ASTAR)
        
        self.draw_grid()

        stats = (
            f"Comparison Stats:\n\n"
            f"A*:\nVisited: {v_a}\nPath Length: {p_a}\nTime: {t_a:.4f}s\n\n"
            f"BFS:\nVisited: {v_b}\nPath Length: {p_b}\nTime: {t_b:.4f}s\n\n"
            f"DFS:\nVisited: {v_d}\nPath Length: {p_d}\nTime: {t_d:.4f}s"
        )
        self.stats_label.config(text=stats)


if __name__ == "__main__":
    root = tk.Tk()
    app = PathFinderApp(root)
    root.mainloop()
