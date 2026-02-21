"""
maze.py
Contains the Maze class
"""

from typing import Tuple, List
import runner


class Maze:
    
    def __init__(self, width: int = 5, height: int = 5):
        # initialize maze with given width and height
        self._width = width
        self._height = height
        
        # use sets to store walls
        self._horizontal_walls = set()
        self._vertical_walls = set()
        
        # add external walls
        for x in range(width):
            self._horizontal_walls.add((x, 0))
            self._horizontal_walls.add((x, height))
        
        for y in range(height):
            self._vertical_walls.add((y, 0))
            self._vertical_walls.add((y, width))
    
    @property
    def width(self):
        return self._width
    
    @property
    def height(self):
        return self._height
    
    def add_horizontal_wall(self, x_coordinate: int, horizontal_line: int):
        # add horizontal wall at given position
        self._horizontal_walls.add((x_coordinate, horizontal_line))
    
    def add_vertical_wall(self, y_coordinate: int, vertical_line: int):
        # add vertical wall at given position
        self._vertical_walls.add((y_coordinate, vertical_line))
    
    def get_walls(self, x_coordinate: int, y_coordinate: int) -> Tuple[bool, bool, bool, bool]:
        # returns tuple of walls (north, east, south, west)
        
        # check each direction for walls
        north_wall = False
        if (x_coordinate, y_coordinate + 1) in self._horizontal_walls:
            north_wall = True
        
        east_wall = False
        if (y_coordinate, x_coordinate + 1) in self._vertical_walls:
            east_wall = True
        
        south_wall = False
        if (x_coordinate, y_coordinate) in self._horizontal_walls:
            south_wall = True
        
        west_wall = False
        if (y_coordinate, x_coordinate) in self._vertical_walls:
            west_wall = True
        
        return (north_wall, east_wall, south_wall, west_wall)
    
    def sense_walls(self, rnr) -> Tuple[bool, bool, bool]:
        # returns walls relative to runner (left, front, right)
        x = runner.get_x(rnr)
        y = runner.get_y(rnr)
        orientation = runner.get_orientation(rnr)
        
        # get absolute walls
        north, east, south, west = self.get_walls(x, y)
        
        # convert to relative based on runner orientation
        if orientation == 'N':
            left_wall = west
            front_wall = north
            right_wall = east
        elif orientation == 'E':
            left_wall = north
            front_wall = east
            right_wall = south
        elif orientation == 'S':
            left_wall = east
            front_wall = south
            right_wall = west
        else:
            # facing west
            left_wall = south
            front_wall = west
            right_wall = north
        
        return (left_wall, front_wall, right_wall)
    
    def go_straight(self, rnr):
        # moves runner forward if possible
        left, front, right = self.sense_walls(rnr)
        
        if front:
            raise ValueError("Cannot move forward - wall in front")
        
        return runner.forward(rnr)
    
    def move(self, rnr) -> Tuple:
        # move runner using left hug algorithm
        left, front, right = self.sense_walls(rnr)
        
        # priority: left, straight, right, backwards
        if not left:
            rnr = runner.turn(rnr, "Left")
            rnr = runner.forward(rnr)
            return (rnr, "LF")
        
        if not front:
            rnr = runner.forward(rnr)
            return (rnr, "F")
        
        if not right:
            rnr = runner.turn(rnr, "Right")
            rnr = runner.forward(rnr)
            return (rnr, "RF")
        
        # all sides blocked, go back
        rnr = runner.turn(rnr, "Right")
        rnr = runner.turn(rnr, "Right")
        rnr = runner.forward(rnr)
        return (rnr, "B")
    
    def explore(self, rnr, goal=None):
        # explore maze from runner position to goal
        if goal is None:
            goal = (self._width - 1, self._height - 1)
        
        exploration_path = []
        current_runner = rnr
        
        visited_states = set()
        step_count = 0
        max_steps = self._width * self._height * 10
        
        while True:
            current_x = runner.get_x(current_runner)
            current_y = runner.get_y(current_runner)
            
            # reached goal?
            if (current_x, current_y) == goal:
                break
            
            # safety check
            step_count = step_count + 1
            if step_count > max_steps:
                break
            
            # move runner
            current_runner, actions = self.move(current_runner)
            
            # record step
            exploration_path.append((current_x, current_y, actions))
            
            # track visited states
            new_x = runner.get_x(current_runner)
            new_y = runner.get_y(current_runner)
            new_orient = runner.get_orientation(current_runner)
            visited_states.add((new_x, new_y, new_orient))
        
        return exploration_path
    
    def shortest_path(self, starting=None, goal=None):
        # find shortest path from start to goal
        if starting is None:
            starting = (0, 0)
        if goal is None:
            goal = (self._width - 1, self._height - 1)
        
        # create runner at start
        start_runner = runner.create_runner(starting[0], starting[1], "N")
        
        # explore to get path data
        exploration_data = self.explore(start_runner, goal)
        
        # build path list
        path = []
        path.append(starting)
        
        current_runner = start_runner
        
        # apply each exploration step
        for x, y, actions in exploration_data:
            # do each action
            for action in actions:
                if action == 'L':
                    current_runner = runner.turn(current_runner, "Left")
                elif action == 'R':
                    current_runner = runner.turn(current_runner, "Right")
                elif action == 'F':
                    current_runner = runner.forward(current_runner)
                elif action == 'B':
                    current_runner = runner.turn(current_runner, "Right")
                    current_runner = runner.turn(current_runner, "Right")
                    current_runner = runner.forward(current_runner)
            
            # get new position
            new_x = runner.get_x(current_runner)
            new_y = runner.get_y(current_runner)
            new_pos = (new_x, new_y)
            
            # add if not already in path
            if new_pos not in path:
                path.append(new_pos)
        
        # make sure goal is included
        if goal not in path:
            path.append(goal)
        
        # remove loops from path
        cleaned_path = []
        seen_positions = {}
        
        for pos in path:
            if pos in seen_positions:
                # found loop, remove it
                loop_start = seen_positions[pos]
                cleaned_path = cleaned_path[:loop_start]
                # rebuild position tracker
                seen_positions = {}
                for i in range(len(cleaned_path)):
                    seen_positions[cleaned_path[i]] = i
            
            cleaned_path.append(pos)
            seen_positions[pos] = len(cleaned_path) - 1
        
        return cleaned_path