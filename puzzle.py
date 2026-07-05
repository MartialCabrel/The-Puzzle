import random

class Puzzle:
    def __init__(self, size=3):
        self.size = size  # 3 = 8-puzzle (3x3), 4 = 15-puzzle
        self.goal = list(range(1, size * size)) + [0]  # [1,2,3,4,5,6,7,8,0]
        self.state = self.goal[:]
    
    def shuffle(self, moves=100):
        """Shuffle by making random valid moves (guarantees it's solvable)"""
        for _ in range(moves):
            neighbors = self.get_neighbors(self.state)
            self.state = random.choice(neighbors)
    
    def get_blank(self, state):
        return state.index(0)  # find the empty tile
    
    def get_neighbors(self, state):
        """Return all states reachable in 1 move"""
        neighbors = []
        blank = self.get_blank(state)
        row, col = divmod(blank, self.size)
        
        moves = [(-1,0),(1,0),(0,-1),(0,1)]  # up, down, left, right
        for dr, dc in moves:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.size and 0 <= nc < self.size:
                new_state = state[:]
                swap = nr * self.size + nc
                new_state[blank], new_state[swap] = new_state[swap], new_state[blank]
                neighbors.append(new_state)
        return neighbors
    
    def is_goal(self, state):
        return state == self.goal
    
    def display(self, state):
        for i in range(self.size):
            row = state[i*self.size : (i+1)*self.size]
            print([' ' if x==0 else x for x in row])