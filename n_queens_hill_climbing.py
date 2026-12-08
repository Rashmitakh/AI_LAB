import random


def calculate_conflicts(state):
  """Counts the number of pairs of queens attacking each other."""
  n = len(state)
  conflicts = 0
  for i in range(n):
    for j in range(i + 1, n):
      # Same row conflict or diagonal conflict
      if state[i] == state[j] or abs(state[i] - state[j]) == abs(i - j):
        conflicts += 1
  return conflicts


def get_best_neighbor(state):
  """Finds the single-queen column move that minimizes attacking pairs."""
  n = len(state)
  best_state = list(state)
  best_conflicts = calculate_conflicts(state)

  for col in range(n):
    original_row = state[col]
    for row in range(n):
      if row == original_row:
        continue
      neighbor = list(state)
      neighbor[col] = row
      conflicts = calculate_conflicts(neighbor)

      if conflicts < best_conflicts:
        best_conflicts = conflicts
        best_state = neighbor

  return best_state, best_conflicts


def hill_climbing_n_queens(n, max_restarts=100):
  """Solves N-Queens using Steepest-Ascent Hill Climbing with random restarts."""
  for restart in range(max_restarts):
    # Random initial state: one queen per column
    current = [random.randint(0, n - 1) for _ in range(n)]
    current_conflicts = calculate_conflicts(current)

    while True:
      if current_conflicts == 0:
        return current, restart

      next_state, next_conflicts = get_best_neighbor(current)

      # Stop if no neighbor strictly improves the heuristic (local minimum/plateau)
      if next_conflicts >= current_conflicts:
        break

      current, current_conflicts = next_state, next_conflicts

  return None, max_restarts


def print_chessboard(state):
  n = len(state)
  for r in range(n):
    row_str = " ".join("Q" if state[c] == r else "." for c in range(n))
    print(row_str)
  print()


if __name__ == "__main__":
  N = 8
  solution, restarts_used = hill_climbing_n_queens(N)

  if solution:
    print(f"Solution for {N}-Queens found after {restarts_used} restart(s):")
    print(f"Column-to-Row Positions: {solution}\n")
    print_chessboard(solution)
  else:
    print(f"Failed to find a solution within {restarts_used} restarts.")