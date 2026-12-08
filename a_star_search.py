import heapq


def manhattan_distance(a, b):
  """Admissible heuristic estimating remaining distance between (r1, c1) and (r2, c2)."""
  return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star_search(grid, start, goal):
  """Finds the shortest path from start to goal on a 2D grid (0 = open, 1 = wall)."""
  rows, cols = len(grid), len(grid[0])
  open_set = []
  # Priority queue stores: (f_score, g_score, current_position)
  heapq.heappush(open_set, (manhattan_distance(start, goal), 0, start))

  came_from = {}
  g_score = {start: 0}

  # 4-directional movement (Up, Down, Left, Right)
  directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

  while open_set:
    _, current_g, current = heapq.heappop(open_set)

    if current == goal:
      # Reconstruct path from goal back to start
      path = []
      while current in came_from:
        path.append(current)
        current = came_from[current]
      path.append(start)
      return path[::-1], current_g

    # Skip stale heap entries if a cheaper path to `current` was already found
    if current_g > g_score.get(current, float("inf")):
      continue

    for dr, dc in directions:
      nr, nc = current[0] + dr, current[1] + dc
      neighbor = (nr, nc)

      if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
        tentative_g = current_g + 1
        if tentative_g < g_score.get(neighbor, float("inf")):
          came_from[neighbor] = current
          g_score[neighbor] = tentative_g
          f_score = tentative_g + manhattan_distance(neighbor, goal)
          heapq.heappush(open_set, (f_score, tentative_g, neighbor))

  return None, float("inf")


if __name__ == "__main__":
  # 0 = Free path, 1 = Obstacle
  maze = [
      [0, 0, 0, 0, 1],
      [1, 1, 0, 1, 0],
      [0, 0, 0, 0, 0],
      [0, 1, 1, 1, 0],
      [0, 0, 0, 0, 0],
  ]
  start_pos = (0, 0)
  goal_pos = (4, 4)

  path, total_cost = a_star_search(maze, start_pos, goal_pos)

  if path:
    print(f"Shortest Path Found (Cost = {total_cost}):")
    print(" -> ".join(str(step) for step in path))
  else:
    print("No path exists between start and goal.")