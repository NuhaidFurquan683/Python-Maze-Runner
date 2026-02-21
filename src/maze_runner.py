"""
maze_runner.py
Main program
"""

import argparse
import sys
import csv
from typing import Tuple
import runner
from maze import Maze


def maze_reader(maze_file: str) -> Maze:
    # reads maze from file
    try:
        file = open(maze_file, 'r')
        lines = file.readlines()
        file.close()
    except FileNotFoundError:
        raise IOError(f"Could not find file: {maze_file}")
    except:
        raise IOError("Error reading file")
    
    # clean up lines
    clean_lines = []
    for line in lines:
        clean_lines.append(line.rstrip('\n'))
    lines = clean_lines
    
    if len(lines) == 0:
        raise ValueError("File is empty")
    
    # check format
    if len(lines) % 2 == 0:
        raise ValueError("Invalid maze format: must have odd number of lines")
    
    # calculate dimensions
    height = (len(lines) - 1) // 2
    first_line = lines[0]
    
    if len(first_line) % 2 == 0:
        raise ValueError("Invalid maze format: horizontal lines must have odd length")
    
    width = (len(first_line) - 1) // 2
    
    # verify all lines same length
    for line in lines:
        if len(line) != len(first_line):
            raise ValueError("Invalid maze format: all lines must have same length")
    
    # create maze
    maze = Maze(width, height)
    
    # parse file and add walls
    line_num = 0
    for line in lines:
        if line_num % 2 == 0:
            # horizontal line
            h_line = height - (line_num // 2)
            
            char_pos = 0
            for char in line:
                if char_pos % 2 == 0:
                    # intersection
                    if char != '#':
                        raise ValueError("Invalid maze: expected '#' at intersection")
                else:
                    # potential wall
                    x = (char_pos - 1) // 2
                    if char == '#':
                        if h_line != 0 and h_line != height:
                            maze.add_horizontal_wall(x, h_line)
                    elif char != '.':
                        raise ValueError(f"Invalid character '{char}'")
                
                char_pos = char_pos + 1
        
        else:
            # cell row
            y = height - 1 - (line_num // 2)
            
            char_pos = 0
            for char in line:
                if char_pos % 2 == 0:
                    # potential vertical wall
                    v_line = char_pos // 2
                    if char == '#':
                        if v_line != 0 and v_line != width:
                            maze.add_vertical_wall(y, v_line)
                    elif char != '.':
                        raise ValueError(f"Invalid character '{char}'")
                else:
                    # cell interior
                    if char != '.':
                        raise ValueError(f"Invalid character in cell")
                
                char_pos = char_pos + 1
        
        line_num = line_num + 1
    
    return maze


def parse_position(pos_str: str, maze: Maze) -> Tuple[int, int]:
    # parse position string like "2, 1"
    try:
        parts = pos_str.split(',')
        
        if len(parts) != 2:
            raise ValueError("Position must be in format 'x, y'")
        
        x = int(parts[0].strip())
        y = int(parts[1].strip())
        
        # validate bounds
        if x < 0 or x >= maze.width:
            raise ValueError(f"x coordinate {x} out of bounds")
        if y < 0 or y >= maze.height:
            raise ValueError(f"y coordinate {y} out of bounds")
        
        return (x, y)
    except ValueError as e:
        raise ValueError(f"Invalid position: {e}")


def write_exploration_log(filename: str, exploration_data):
    # write exploration to CSV
    file = open(filename, 'w', newline='')
    writer = csv.writer(file)
    
    writer.writerow(['Step', 'x-coordinate', 'y-coordinate', 'Actions'])
    
    step = 1
    for x, y, actions in exploration_data:
        writer.writerow([step, x, y, actions])
        step = step + 1
    
    file.close()


def write_statistics(filename: str, maze_file: str, exploration_data, path):
    # write statistics to file
    exploration_steps = len(exploration_data)
    path_length = len(path)
    score = exploration_steps / 4 + path_length
    
    file = open(filename, 'w')
    file.write(f"{maze_file}\n")
    file.write(f"{score}\n")
    file.write(f"{exploration_steps}\n")
    file.write(f"{path}\n")
    file.write(f"{path_length}\n")
    file.close()


def main():
    parser = argparse.ArgumentParser(description='ECS Maze Runner')
    
    parser.add_argument('maze', help='The name of the maze file, e.g., maze1.mz')
    parser.add_argument('--starting', help='The starting position, e.g., "2, 1"')
    parser.add_argument('--goal', help='The goal position, e.g., "4, 5"')
    
    args = parser.parse_args()
    
    try:
        # read maze
        maze = maze_reader(args.maze)
        print(f"Maze loaded: {maze.width}x{maze.height}")
        
        # get positions
        if args.starting:
            starting = parse_position(args.starting, maze)
        else:
            starting = (0, 0)
        
        if args.goal:
            goal = parse_position(args.goal, maze)
        else:
            goal = (maze.width - 1, maze.height - 1)
        
        print(f"Starting: {starting}")
        print(f"Goal: {goal}")
        
        # explore
        rnr = runner.create_runner(starting[0], starting[1], "N")
        exploration_data = maze.explore(rnr, goal)
        print(f"Exploration completed: {len(exploration_data)} steps")
        
        # find path
        path = maze.shortest_path(starting, goal)
        print(f"Shortest path found: {len(path)} positions")
        
        # write files
        write_exploration_log('exploration.csv', exploration_data)
        print("Written: exploration.csv")
        
        write_statistics('statistics.txt', args.maze, exploration_data, path)
        print("Written: statistics.txt")
        
        score = len(exploration_data) / 4 + len(path)
        print(f"\nScore: {score}")
        
    except IOError as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()