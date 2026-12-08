def depth_limited_search(graph, current, goal, limit, path):
  """Performs recursive Depth-Limited Search up to `limit`."""
  if current == goal:
    return path

  if limit <= 0:
    return None

  for neighbor in graph.get(current, []):
    if neighbor not in path:  # Avoid cycles along the current branch
      result = depth_limited_search(
          graph, neighbor, goal, limit - 1, path + [neighbor]
      )
      if result is not None:
        return result

  return None


def iterative_deepening_search(graph, start, goal, max_depth=10):
  """Runs Depth-Limited Search iteratively from depth 0 up to max_depth."""
  for depth in range(max_depth + 1):
    print(f"Searching at depth limit: {depth}")
    result = depth_limited_search(graph, start, goal, depth, [start])
    if result is not None:
      return result

  return None


if __name__ == "__main__":
  # Sample unweighted directed graph
  sample_graph = {
      "A": ["B", "C"],
      "B": ["D", "E"],
      "C": ["F", "G"],
      "D": ["H"],
      "E": ["I"],
      "F": [],
      "G": ["J"],
      "H": [],
      "I": [],
      "J": [],
  }

  start_node = "A"
  goal_node = "G"

  print(f"Running IDS from '{start_node}' to '{goal_node}':\n")
  found_path = iterative_deepening_search(
      sample_graph, start_node, goal_node, max_depth=5
  )

  if found_path:
    print(f"\nGoal '{goal_node}' found! Shortest Path: {' -> '.join(found_path)}")
  else:
    print(f"\nGoal '{goal_node}' not reachable within max depth.")