# ECS Maze Runner

A Python maze solver that uses a **left-hand wall-following algorithm** to explore a maze and find the shortest path from a start position to a goal.

---

## Project Structure

```
.
├── maze.py          # Maze class — wall storage, sensing, movement, exploration
├── runner.py        # Runner module — position, orientation, movement primitives
├── maze_runner.py   # Main program — file I/O, argument parsing, output writing
```

---

## How It Works

### Runner
The runner is represented as a simple dictionary holding its `x`, `y`, and `orientation` (N/E/S/W). It is **immutable** — every movement or turn returns a new runner rather than modifying the existing one.

### Maze Representation
Walls are stored in two sets:
- `_horizontal_walls` — walls on the top/bottom edges of cells
- `_vertical_walls` — walls on the left/right edges of cells

External boundary walls are added automatically on initialisation.

### Exploration Algorithm
The maze is explored using the **left-hand wall-following rule**:

| Priority | Action                          |
|----------|---------------------------------|
| 1st      | Turn left, move forward         |
| 2nd      | Move straight forward           |
| 3rd      | Turn right, move forward        |
| 4th      | Turn around (180°), move forward |

### Shortest Path
After exploration, the recorded path is **cleaned of loops** — any time a position is revisited, the loop between the two visits is removed, leaving the most direct route found.

### Scoring
```
Score = (exploration steps / 4) + path length
```
A lower score is better. Fewer exploration steps and a shorter path both reduce the score.

---

## Maze File Format

Mazes are stored as `.mz` text files using a grid of `#` (walls) and `.` (open space):

```
#.#.#
.....
#.#.#
.....
#.#.#
```

- Lines alternate between **horizontal wall rows** (even lines) and **cell rows** (odd lines)
- `#` at an intersection is required
- `#` between two intersections indicates a wall
- `.` between two intersections indicates an open passage
- The file must have an **odd number of lines**, each of the **same odd length**

---

## Usage

```bash
python maze_runner.py <maze_file> [--starting "x, y"] [--goal "x, y"]
```

### Arguments

| Argument      | Description                   | Default          |
|---------------|-------------------------------|------------------|
| `maze`        | Path to the `.mz` maze file   | Required         |
| `--starting`  | Starting position as `"x, y"` | `"0, 0"`         |
| `--goal`      | Goal position as `"x, y"`    | Top-right corner |

### Examples

```bash
# Run with default start (0,0) and default goal (top-right corner)
python maze_runner.py maze1.mz

# Custom start and goal
python maze_runner.py maze1.mz --starting "0, 0" --goal "4, 4"
```

---

## Output Files

After a successful run, two files are written:

### `exploration.csv`
A log of every step taken during exploration.

| Column       | Description                              |
|--------------|------------------------------------------|
| Step         | Step number                              |
| x-coordinate | x position before the move               |
| y-coordinate | y position before the move               |
| Actions      | Actions taken (e.g. `LF`, `F`, `RF`, `B`) |

### `statistics.txt`
A summary of the run:
```
maze1.mz
42.5          ← score
50            ← exploration steps
[(0,0), ...]  ← shortest path
17            ← path length
```

---

## Action Codes

| Code | Meaning                    |
|------|----------------------------|
| `LF` | Turn left, move forward    |
| `F`  | Move forward               |
| `RF` | Turn right, move forward   |
| `B`  | Turn around, move forward  |

---

## Requirements

- Python 3.8+
- No external dependencies — uses only the standard library
