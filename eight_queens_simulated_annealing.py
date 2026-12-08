import math
import random


def count_conflicts(state):
  """Counts pairs of attacking queens (row and diagonal conflicts)."""
  n = len(state)
  conflicts = 0
  for i in range(n):
    for j in range(i + 1, n):
      if state[i] == state[j] or abs(state[i] - state[j]) == abs(i - j):
        conflicts += 1
  return conflicts


def simulated_annealing_n_queens(
    n=8, initial_temp=100.0, cooling_rate=0.995, max_steps=100000
):
  """Solves N-Queens using Simulated Annealing without random restarts."""
  current = [random.randint(0, n - 1) for _ in range(n)]
  current_cost = count_conflicts(current)
  temperature = initial_temp

  for step in range(1, max_steps + 1):
    if current_cost == 0:
      return current, step

    # Pick a random neighbor by moving one queen in a random column
    neighbor = list(current)
    col = random.randint(0, n - 1)
    new_row = random.randint(0, n - 1)
    while new_row == neighbor[col]:
      new_row = random.randint(0, n - 1)
    neighbor[col] = new_row

    neighbor_cost = count_conflicts(neighbor)
    delta_e = neighbor_cost - current_cost

    # Accept strictly better states, or worse states probabilistically
    if delta_e < 0 or random.random() < math.exp(-delta_e / temperature):
      current = neighbor
      current_cost = neighbor_cost

    # Cool the temperature
    temperature *= cooling_rate
    if temperature < 1e-6:
      temperature = 1e-6

  return None, max_steps


def print_board(state):
  n = len(state)
  for r in range(n):
    print(" ".join("Q" if state[c] == r else "." for c in range(n)))
  print()


if __name__ == "__main__":
  solution, steps = simulated_annealing_n_queens(n=8)
  if solution:
    print(f"8-Queens Solution found in {steps} iterations:")
    print(f"State (row per column): {solution}\n")
    print_board(solution)
  else:
    print("Did not converge within max_steps.")