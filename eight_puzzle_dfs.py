def get_neighbors(state):
  """Generates all valid next board states by sliding the blank tile (0)."""
  neighbors = []
  zero_idx = state.index(0)
  row, col = divmod(zero_idx, 3)

  # Possible moves: Up, Down, Left, Right
  moves = [
      ("Up", -1, 0),
      ("Down", 1, 0),
      ("Left", 0, -1),
      ("Right", 0, 1),
  ]

  for move_name, dr, dc in moves:
    new_r, new_c = row + dr, col + dc
    if 0 <= new_r < 3 and 0 <= new_c < 3:
      new_idx = new_r * 3 + new_c
      new_state = list(state)
      # Swap blank tile with target tile
      new_state[zero_idx], new_state[new_idx] = (
          new_state[new_idx],
          new_state[zero_idx],
      )
      neighbors.append((tuple(new_state), move_name))

  return neighbors


def dfs_8_puzzle(start_state, goal_state, max_depth=30):
  """Solves the 8-puzzle using Depth-First Search with a depth bound."""
  # Stack holds tuples of: (current_state, path_of_moves, current_depth)
  stack = [(start_state, [], 0)]
  visited = set()

  while stack:
    current_state, path, depth = stack.pop()

    if current_state == goal_state:
      return path

    if current_state not in visited and depth < max_depth:
      visited.add(current_state)

      # Reverse neighbors so the first move ("Up") is popped first from LIFO stack
      for next_state, move in reversed(get_neighbors(current_state)):
        if next_state not in visited:
          stack.append((next_state, path + [move], depth + 1))

  return None


def print_puzzle(state):
  for i in range(0, 9, 3):
    print(" ".join(str(x) if x != 0 else "_" for x in state[i : i + 3]))
  print()


if __name__ == "__main__":
  # 0 represents the empty space
  initial_state = (1, 2, 3, 4, 0, 6, 7, 5, 8)
  goal_state = (1, 2, 3, 4, 5, 6, 7, 8, 0)

  print("Initial State:")
  print_puzzle(initial_state)

  solution_moves = dfs_8_puzzle(initial_state, goal_state, max_depth=25)

  if solution_moves is not None:
    print(f"Goal reached in {len(solution_moves)} moves!")
    print("Moves:", " -> ".join(solution_moves))
  else:
    print("No solution found within the given depth limit.")