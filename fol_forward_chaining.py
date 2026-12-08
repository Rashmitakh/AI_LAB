import itertools


# ---------------------------------------------------------
# 1. Unification Helpers (from FOL Unification)
# ---------------------------------------------------------
def is_variable(term):
  """Variables are lowercase strings (e.g., 'x', 'y', 'z')."""
  return isinstance(term, str) and term.islower()


def occurs_check(var, expr, theta):
  if var == expr:
    return True
  elif is_variable(expr) and expr in theta:
    return occurs_check(var, theta[expr], theta)
  elif isinstance(expr, tuple):
    return any(occurs_check(var, sub, theta) for sub in expr)
  return False


def unify_var(var, x, theta):
  if var in theta:
    return unify(theta[var], x, theta)
  elif is_variable(x) and x in theta:
    return unify(var, theta[x], theta)
  elif occurs_check(var, x, theta):
    return None
  else:
    new_theta = theta.copy()
    new_theta[var] = x
    return new_theta


def unify(x, y, theta=None):
  """Returns Most General Unifier (MGU) dict or None."""
  if theta is None:
    theta = {}
  if x == y:
    return theta
  elif is_variable(x):
    return unify_var(x, y, theta)
  elif is_variable(y):
    return unify_var(y, x, theta)
  elif isinstance(x, tuple) and isinstance(y, tuple):
    if len(x) != len(y):
      return None
    for xi, yi in zip(x, y):
      theta = unify(xi, yi, theta)
      if theta is None:
        return None
    return theta
  return None


def substitute(theta, expr):
  """Applies substitution mapping `theta` to a predicate tuple."""
  if is_variable(expr):
    while expr in theta:
      expr = theta[expr]
    return expr
  elif isinstance(expr, tuple):
    return tuple(substitute(theta, sub) for sub in expr)
  return expr


def standardize_variables(rule, counter):
  """Renames variables in a rule to avoid naming collisions across iterations."""
  premises, conclusion = rule
  mapping = {}

  def rename(expr):
    if is_variable(expr):
      if expr not in mapping:
        mapping[expr] = f"{expr}_{counter}"
      return mapping[expr]
    elif isinstance(expr, tuple):
      return tuple(rename(sub) for sub in expr)
    return expr

  new_premises = [rename(p) for p in premises]
  new_conclusion = rename(conclusion)
  return (new_premises, new_conclusion)


# ---------------------------------------------------------
# 2. First-Order Logic Forward Chaining Algorithm
# ---------------------------------------------------------
def fol_fc_ask(kb_facts, kb_rules, query):
  """Proves `query` from `kb_facts` and `kb_rules` using Forward Reasoning.

  Each rule is represented as: ([premise_1, premise_2, ...], conclusion)
  """
  known_facts = list(kb_facts)
  known_set = set(kb_facts)
  step_counter = 0

  # Check if query is already a known fact
  for fact in known_facts:
    theta = unify(fact, query)
    if theta is not None:
      return True, theta, known_facts

  while True:
    new_inferred = []

    for rule_idx, rule in enumerate(kb_rules):
      step_counter += 1
      premises, conclusion = standardize_variables(rule, step_counter)

      # Generate all combinations of known facts matching the number of premises
      for fact_combo in itertools.product(known_facts, repeat=len(premises)):
        theta = {}
        matched_all = True

        for premise, fact in zip(premises, fact_combo):
          theta = unify(premise, fact, theta)
          if theta is None:
            matched_all = False
            break

        if matched_all:
          inferred_fact = substitute(theta, conclusion)

          if inferred_fact not in known_set and inferred_fact not in new_inferred:
            new_inferred.append(inferred_fact)
            print(f"[Inferred] {inferred_fact}  <-- via substitution {theta}")

            # Check if the newly inferred fact satisfies the query
            goal_theta = unify(inferred_fact, query)
            if goal_theta is not None:
              known_facts.extend(new_inferred)
              return True, goal_theta, known_facts

    if not new_inferred:
      # Fixed point reached: no new facts can be derived
      return False, None, known_facts

    known_facts.extend(new_inferred)
    known_set.update(new_inferred)


# ---------------------------------------------------------
# 3. Knowledge Base Setup & Query Execution
# ---------------------------------------------------------
if __name__ == "__main__":
  # Knowledge Base Facts (Ground Atomic Sentences):
  # 1. American(West)
  # 2. Missile(M1)
  # 3. Owns(Nono, M1)
  # 4. Enemy(Nono, America)
  facts = [
      ("American", "West"),
      ("Missile", "M1"),
      ("Owns", "Nono", "M1"),
      ("Enemy", "Nono", "America"),
  ]

  # Knowledge Base Rules (Definite Clauses: Premises => Conclusion):
  # R1: Missile(x) => Weapon(x)
  # R2: Missile(x) ^ Owns(Nono, x) => Sells(West, x, Nono)
  # R3: Enemy(x, America) => Hostile(x)
  # R4: American(x) ^ Weapon(y) ^ Sells(x, y, z) ^ Hostile(z) => Criminal(x)
  rules = [
      ([("Missile", "x")], ("Weapon", "x")),
      (
          [("Missile", "x"), ("Owns", "Nono", "x")],
          ("Sells", "West", "x", "Nono"),
      ),
      ([("Enemy", "x", "America")], ("Hostile", "x")),
      (
          [
              ("American", "x"),
              ("Weapon", "y"),
              ("Sells", "x", "y", "z"),
              ("Hostile", "z"),
          ],
          ("Criminal", "x"),
      ),
  ]

  query = ("Criminal", "West")

  print("Initial Knowledge Base Facts:")
  for f in facts:
    print(f"  {f}")

  print(f"\nQuery to Prove: {query}\n")
  print("--- Starting Forward Chaining ---")

  proved, substitution, all_facts = fol_fc_ask(facts, rules, query)

  print("\n--- Result ---")
  if proved:
    print(f"Query {query} is PROVED! (Substitution: {substitution})")
  else:
    print(f"Query {query} CANNOT be proved from the Knowledge Base.")