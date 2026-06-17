import random

# Symbols used in the grid
EMPTY = "."
WALL = "#"
AGENT = "A"
GOAL = "G"
KEY = "K"
DOOR = "D"

class World:
    def __init__(self, width=8, height=8):
        self.width = width
        self.height = height
        self.grid = []
        self.agent_pos = (0, 0)
        self.goal_pos = (7, 7)
        self.key_pos = (3, 2)
        self.door_pos = (5, 5)
        self.has_key = False
        self.door_open = False
        self.steps = 0
        self.max_steps = 60
        self._build_world()

    def _build_world(self):
        # Fill with empty space
        self.grid = [[EMPTY for _ in range(self.width)] for _ in range(self.height)]

        # Add some walls to make it interesting
        walls = [
            (2, 0), (2, 1), (2, 2), (2, 3),
            (4, 4), (4, 5), (4, 6),
            (6, 2), (6, 3), (6, 4),
        ]
        for (r, c) in walls:
            self.grid[r][c] = WALL

        # Place key, door, agent, goal
        self.grid[self.key_pos[0]][self.key_pos[1]] = KEY
        self.grid[self.door_pos[0]][self.door_pos[1]] = DOOR
        self.grid[self.agent_pos[0]][self.agent_pos[1]] = AGENT
        self.grid[self.goal_pos[0]][self.goal_pos[1]] = GOAL

    def get_observation(self):
        """Return a text description of what the agent currently sees."""
        row, col = self.agent_pos

        # What's in each direction
        def look(dr, dc):
            r, c = row + dr, col + dc
            if 0 <= r < self.height and 0 <= c < self.width:
                cell = self.grid[r][c]
                names = {EMPTY: "empty space", WALL: "a wall", GOAL: "the GOAL",
                         KEY: "a KEY", DOOR: "a DOOR", AGENT: "yourself"}
                return names.get(cell, "unknown")
            return "the boundary (wall)"

        obs = f"""
--- OBSERVATION (Step {self.steps}/{self.max_steps}) ---
Your position: row {row}, col {col}
Carrying key: {self.has_key}
Door open: {self.door_open}

What you see around you:
  North (up):    {look(-1, 0)}
  South (down):  {look(1, 0)}
  West  (left):  {look(0, -1)}
  East  (right): {look(0, 1)}

Known object locations:
  Key:  row {self.key_pos[0]}, col {self.key_pos[1]} {"(COLLECTED)" if self.has_key else ""}
  Door: row {self.door_pos[0]}, col {self.door_pos[1]} {"(OPEN)" if self.door_open else "(LOCKED - need key)"}
  Goal: row {self.goal_pos[0]}, col {self.goal_pos[1]}

Grid map (A=you, G=goal, K=key, D=door, #=wall, .=empty):
{self._render_grid()}
"""
        return obs.strip()

    def _render_grid(self):
        lines = []
        for r in range(self.height):
            row_str = "  " + " ".join(self.grid[r])
            lines.append(row_str)
        return "\n".join(lines)

    def step(self, action):
        """Execute an action and return (observation, reward, done, message)."""
        self.steps += 1
        row, col = self.agent_pos
        message = ""
        done = False

        action = action.strip().lower()

        if action == "move_north":
            new_pos = (row - 1, col)
        elif action == "move_south":
            new_pos = (row + 1, col)
        elif action == "move_west":
            new_pos = (row, col - 1)
        elif action == "move_east":
            new_pos = (row, col + 1)
        elif action == "pick_up_key":
            if self.agent_pos == self.key_pos and not self.has_key:
                self.has_key = True
                self.grid[self.key_pos[0]][self.key_pos[1]] = EMPTY
                message = "You picked up the key!"
            else:
                message = "No key here to pick up."
            return self.get_observation(), False, message
        elif action == "open_door":
            if self.agent_pos == self.door_pos:
                if self.has_key:
                    self.door_open = True
                    self.grid[self.door_pos[0]][self.door_pos[1]] = EMPTY
                    message = "You used the key to open the door!"
                else:
                    message = "The door is locked. You need the key first."
            else:
                message = "There is no door here."
            return self.get_observation(), False, message
        else:
            message = f"Unknown action: {action}"
            return self.get_observation(), False, message

        # Validate movement
        new_row, new_col = new_pos
        if not (0 <= new_row < self.height and 0 <= new_col < self.width):
            message = "You can't move that way — boundary of the world."
            return self.get_observation(), False, message

        cell = self.grid[new_row][new_col]
        if cell == WALL:
            message = "Blocked by a wall."
            return self.get_observation(), False, message
        if cell == DOOR and not self.door_open:
            message = "The door is locked. Find the key and use open_door."
            return self.get_observation(), False, message

        # Move agent
        self.grid[row][col] = EMPTY
        self.agent_pos = (new_row, new_col)
        self.grid[new_row][new_col] = AGENT
        message = f"Moved to row {new_row}, col {new_col}."

        # Check win condition
        if self.agent_pos == self.goal_pos:
            message = "🎉 GOAL REACHED! Task complete!"
            done = True

        # Check step limit
        if self.steps >= self.max_steps and not done:
            message = "❌ Ran out of steps."
            done = True

        return self.get_observation(), done, message
