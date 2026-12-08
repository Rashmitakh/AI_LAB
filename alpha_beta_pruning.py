def alpha_beta_pruning(
    depth, node_index, is_maximizing, leaf_values, alpha, beta, max_depth
):
  """Computes optimal Minimax score while pruning branches where beta <= alpha."""
  # Base case: reached leaf node
  if depth == max_depth:
    return leaf_values[node_index]

  if is_maximizing:
    best = float("-inf")
    # Binary game tree: each node has 2 children (2*i and 2*i + 1)
    for i in range(2):
      val = alpha_beta_pruning(
          depth + 1,
          node_index * 2 + i,
          False,
          leaf_values,
          alpha,
          beta,
          max_depth,
      )
      best = max(best, val)
      alpha = max(alpha, best)

      # Beta cut-off
      if beta <= alpha:
        print(
            f"Pruned remaining children at MAX node (depth={depth},"
            f" index={node_index}) | alpha={alpha}, beta={beta}"
        )
        break
    return best

  else:
    best = float("inf")
    for i in range(2):
      val = alpha_beta_pruning(
          depth + 1,
          node_index * 2 + i,
          True,
          leaf_values,
          alpha,
          beta,
          max_depth,
      )
      best = min(best, val)
      beta = min(beta, best)

      # Alpha cut-off
      if beta <= alpha:
        print(
            f"Pruned remaining children at MIN node (depth={depth},"
            f" index={node_index}) | alpha={alpha}, beta={beta}"
        )
        break
    return best


if __name__ == "__main__":
  # 8 leaf utilities for a binary game tree of depth 3
  leaves = [3, 5, 6, 9, 1, 2, 0, -1]
  tree_depth = 3

  print(f"Leaf Node Values: {leaves}\n")
  optimal_value = alpha_beta_pruning(
      depth=0,
      node_index=0,
      is_maximizing=True,
      leaf_values=leaves,
      alpha=float("-inf"),
      beta=float("inf"),
      max_depth=tree_depth,
  )
  print(f"\nOptimal Value for Root (MAX): {optimal_value}")