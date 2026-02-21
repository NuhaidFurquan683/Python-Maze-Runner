"""
runner.py
Handles runner movement in the maze
"""

def create_runner(x: int = 0, y: int = 0, orientation: str = "N"):
    # creates a runner at position x,y facing orientation
    runner_dict = {
        'x': x,
        'y': y,
        'orientation': orientation
    }
    return runner_dict


def get_x(runner):
    # returns x coordinate
    return runner['x']


def get_y(runner):
    # returns y coordinate
    return runner['y']


def get_orientation(runner):
    # returns which direction runner is facing
    return runner['orientation']


def turn(runner, direction: str):
    # turns the runner left or right
    current_orientation = runner['orientation']
    x = runner['x']
    y = runner['y']
    
    # work out new orientation after turn
    if direction == "Left":
        if current_orientation == 'N':
            new_orientation = 'W'
        elif current_orientation == 'W':
            new_orientation = 'S'
        elif current_orientation == 'S':
            new_orientation = 'E'
        elif current_orientation == 'E':
            new_orientation = 'N'
    else:
        # turn right
        if current_orientation == 'N':
            new_orientation = 'E'
        elif current_orientation == 'E':
            new_orientation = 'S'
        elif current_orientation == 'S':
            new_orientation = 'W'
        elif current_orientation == 'W':
            new_orientation = 'N'
    
    # create new runner with updated orientation
    return create_runner(x, y, new_orientation)


def forward(runner):
    # moves runner forward one step
    x = runner['x']
    y = runner['y']
    orientation = runner['orientation']
    
    # change position based on direction
    if orientation == 'N':
        y = y + 1
    elif orientation == 'E':
        x = x + 1
    elif orientation == 'S':
        y = y - 1
    elif orientation == 'W':
        x = x - 1
    
    return create_runner(x, y, orientation)