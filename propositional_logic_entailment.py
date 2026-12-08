import itertools


# ---------------------------------------------------------
# 1. Propositional Logic Expression Representation
# ---------------------------------------------------------
# Propositional symbols are strings: 'P', 'Q', 'R', etc.
# Compound formulas are represented as nested tuples:
#   ('not', A)        -> ~A
#   ('and', A, B)     -> A ^ B
#   ('or', A, B)      -> A v B
#   ('implies', A, B) -> A => B
#   ('iff', A, B)     -> A <=> B


def evaluate(expr, model):
  """Evaluates a propositional logic formula under a given truth assignment `model`."""
  if isinstance(expr, str):
    return model[expr]

  op = expr[0]
  if op == "not":
    return not evaluate(expr[1], model)
  elif op == "and":
    return evaluate(expr[1], model) and evaluate(expr[2], model)
  elif op == "or":
    return evaluate(expr[1], model) or evaluate(expr[2], model)
  elif op == "implies":
    return (not evaluate(expr[1], model)) or evaluate(expr[2], model)
  elif op == "iff":
    return evaluate(expr[1], model) == evaluate(expr[2], model)
  else:
    raise ValueError(f"Unknown logical operator: {op}")


def extract_symbols(expr):
  """Recursively collects all propositional symbol names from a formula."""
  if isinstance(expr, str):
    return {expr}
  symbols = set()
  for sub in expr[1:]:
    symbols.update(extract_symbols(sub))
  return symbols


def format_expr(expr):
  """Formats nested tuple formulas into readable logical notation."""
  if isinstance(expr, str):
    return expr
  op = expr[0]
  if op == "not":
    return f"~{format_expr(expr[1])}"
  symbols_map = {"and": "^", "or": "v", "implies": "=>", "iff": "<=>"}
  return f"({format_expr(expr[1])} {symbols_map[op]} {format_expr(expr[2])})"


# ---------------------------------------------------------
# 2. Truth Table Entailment Checker (TT-ENTAILS)
# ---------------------------------------------------------
def tt_entails(kb, query):
  """Checks whether Knowledge Base `kb` entails `query` (KB |= query).

  Displays the full truth table for all models where KB is True.
  """
  # Gather all unique propositional variables across KB and Query
  symbols = set()
  for sentence in kb:
    symbols.update(extract_symbols(sentence))
  symbols.update(extract_symbols(query))
  symbols = sorted(symbols)

  header = " | ".join(f"{s:^5}" for s in symbols) + " ||   KB   | Query "
  print(header)
  print("-" * len(header))

  entails = True
  kb_true_models = 0

  # Iterate over all 2^n possible truth assignments
  for values in itertools.product([False, True], repeat=len(symbols)):
    model = dict(zip(symbols, values))
    kb_val = all(evaluate(sentence, model) for sentence in kb)
    query_val = evaluate(query, model)

    row_str = " | ".join(f"{str(model[s]):^5}" for s in symbols)
    print(f"{row_str} || {str(kb_val):^6} | {str(query_val):^6}")

    # Entailment fails if there is any model where KB is True but Query is False
    if kb_val:
      kb_true_models += 1
      if not query_val:
        entails = False

  print("-" * len(header))
  print(f"Total models where KB is True: {kb_true_models}")
  return entails


# ---------------------------------------------------------
# 3. Knowledge Base Setup & Query Verification
# ---------------------------------------------------------
if __name__ == "__main__":
  # Example Scenario:
  # Symbols:
  #   P = "It is raining"
  #   Q = "The ground is wet"
  #   R = "The sprinklers are on"
  #
  # Knowledge Base Statements:
  #   1. (P v R) => Q   (If it is raining or the sprinklers are on, the ground is wet)
  #   2. ~R             (The sprinklers are NOT on)
  #   3. Q              (The ground is wet)
  kb = [
      ("implies", ("or", "P", "R"), "Q"),
      ("not", "R"),
      "Q",
  ]

  print("Knowledge Base (KB):")
  for idx, s in enumerate(kb, 1):
    print(f"  {idx}. {format_expr(s)}")

  # --- Test Case 1: Query = Q ("The ground is wet") -> Should be ENTAILED ---
  query_1 = "Q"
  print(f"\n=== Checking Query 1: {format_expr(query_1)} ===\n")
  result_1 = tt_entails(kb, query_1)
  print(
      f"Verdict: KB {'ENTAILS' if result_1 else 'DOES NOT ENTAIL'} Query"
      f" '{format_expr(query_1)}'\n"
  )

  # --- Test Case 2: Query = P ("It is raining") -> Should NOT be ENTAILED ---
  # (Because Q could be True even if both P and R are False!)
  query_2 = "P"
  print(f"=== Checking Query 2: {format_expr(query_2)} ===\n")
  result_2 = tt_entails(kb, query_2)
  print(
      f"Verdict: KB {'ENTAILS' if result_2 else 'DOES NOT ENTAIL'} Query"
      f" '{format_expr(query_2)}'"
  )