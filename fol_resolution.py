# ---------------------------------------------------------
# 1. Unification & Substitution Engine
# ---------------------------------------------------------
def is_variable(term):
  """Variables are lowercase strings (e.g., 'x', 'y', 'x_1')."""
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
  """Applies substitution mapping `theta` to a term or literal."""
  if is_variable(expr):
    while expr in theta:
      expr = theta[expr]
    return expr
  elif isinstance(expr, tuple):
    return tuple(substitute(theta, sub) for sub in expr)
  return expr


# ---------------------------------------------------------
# 2. Literal & Clause Representation
# ---------------------------------------------------------
# A literal is represented as: (is_positive: bool, predicate_tuple)
# Example:
#   Cat(x)      -> (True,  ('Cat', 'x'))
#   ~Loves(x,y) -> (False, ('Loves', 'x', 'y'))


def format_literal(lit):
  is_pos, pred = lit
  prefix = "" if is_pos else "~"
  name = pred[0]
  args = ", ".join(str(a) for a in pred[1:])
  return f"{prefix}{name}({args})"


def format_clause(clause):
  if not clause:
    return "EMPTY CLAUSE [] (Contradiction)"
  return " v ".join(format_literal(lit) for lit in clause)


def standardize_clause(clause, counter):
  """Renames all variables in a clause so clauses share no variable names."""
  mapping = {}

  def rename(expr):
    if is_variable(expr):
      if expr not in mapping:
        mapping[expr] = f"{expr}_{counter}"
      return mapping[expr]
    elif isinstance(expr, tuple):
      return tuple(rename(sub) for sub in expr)
    return expr

  return [(is_pos, rename(pred)) for is_pos, pred in clause]


def apply_sub_to_clause(theta, clause):
  """Applies MGU substitution to all literals in a clause and removes duplicates."""
  result = []
  for is_pos, pred in clause:
    new_lit = (is_pos, substitute(theta, pred))
    if new_lit not in result:
      result.append(new_lit)
  return result


# ---------------------------------------------------------
# 3. Binary Resolution Rule
# ---------------------------------------------------------
def resolve(clause_a, clause_b):
  """Resolves two clauses if one has a positive literal and the other has a

  complementary negative literal that unifies.
  """
  resolvents = []

  for i, (pos_a, pred_a) in enumerate(clause_a):
    for j, (pos_b, pred_b) in enumerate(clause_b):
      # Literals must have opposite signs (one True, one False)
      if pos_a != pos_b:
        theta = unify(pred_a, pred_b)
        if theta is not None:
          # Combine remaining literals from both clauses
          remaining_a = clause_a[:i] + clause_a[i + 1 :]
          remaining_b = clause_b[:j] + clause_b[j + 1 :]
          combined = remaining_a + remaining_b

          resolvent = apply_sub_to_clause(theta, combined)
          resolvents.append((resolvent, theta))

  return resolvents


# ---------------------------------------------------------
# 4. FOL Resolution Refutation Algorithm
# ---------------------------------------------------------
def fol_resolution_prove(kb_clauses, negated_query_clause, max_iterations=100):
  """Proves a query by refutation: adds ~Query to KB and searches for []."""
  clauses = []
  step = 0

  # Standardize initial KB clauses
  for c in kb_clauses:
    step += 1
    clauses.append(standardize_clause(c, step))

  # Add negated query clause
  step += 1
  neg_q = standardize_clause(negated_query_clause, step)
  clauses.append(neg_q)

  print("Initial CNF Clauses (KB + Negated Query):")
  for idx, c in enumerate(clauses, 1):
    print(f"  C{idx}: {format_clause(c)}")
  print("\n--- Starting Resolution Steps ---")

  seen_signatures = {tuple(sorted(c, key=str)) for c in clauses}

  for iteration in range(1, max_iterations + 1):
    new_clauses = []
    n = len(clauses)

    for i in range(n):
      for j in range(i + 1, n):
        resolvents = resolve(clauses[i], clauses[j])

        for resolvent, theta in resolvents:
          sig = tuple(sorted(resolvent, key=str))

          if not resolvent:
            print(
                f"\n[Step {iteration}] Resolved C{i+1} and C{j+1} (MGU={theta})"
            )
            print(f"  --> Derived: {format_clause(resolvent)}")
            return True

          if sig not in seen_signatures:
            seen_signatures.add(sig)
            step += 1
            std_resolvent = standardize_clause(resolvent, step)
            new_clauses.append(std_resolvent)
            print(
                f"[Step {iteration}] C{i+1} + C{j+1} (MGU={theta}) =>"
                f" C{len(clauses) + len(new_clauses)}:"
                f" {format_clause(std_resolvent)}"
            )

    if not new_clauses:
      return False

    clauses.extend(new_clauses)

  return False


# ---------------------------------------------------------
# 5. Knowledge Base Setup & Query Proof
# ---------------------------------------------------------
if __name__ == "__main__":
  # Problem Statement (First-Order Logic):
  # 1. Everyone who loves all animals is loved by someone:
  #      ∀x [∀y Animal(y) => Loves(x, y)] => [∃y Loves(y, x)]
  # 2. Anyone who kills an animal is loved by no one:
  #      ∀x [∃z Animal(z) ^ Kills(x, z)] => [∀y ~Loves(y, x)]
  # 3. Jack loves all animals:
  #      ∀x Animal(x) => Loves(Jack, x)
  # 4. Either Jack or Curiosity killed the cat, who is named Tuna:
  #      Kills(Jack, Tuna) v Kills(Curiosity, Tuna)
  # 5. Tuna is a cat:
  #      Cat(Tuna)
  # 6. All cats are animals:
  #      ∀x Cat(x) => Animal(x)
  #
  # Query to Prove: Kills(Curiosity, Tuna)

  # Converted into Conjunctive Normal Form (CNF) Clauses:
  # (Skolem functions F(x) and G(x) replace existential quantifiers)
  kb_cnf = [
      # From 1a: Animal(F(x)) v Loves(G(x), x)
      [(True, ("Animal", ("F", "x"))), (True, ("Loves", ("G", "x"), "x"))],
      # From 1b: ~Loves(x, F(x)) v Loves(G(x), x)
      [(False, ("Loves", "x", ("F", "x"))), (True, ("Loves", ("G", "x"), "x"))],
      # From 2: ~Loves(y, x) v ~Animal(z) v ~Kills(x, z)
      [
          (False, ("Loves", "y", "x")),
          (False, ("Animal", "z")),
          (False, ("Kills", "x", "z")),
      ],
      # From 3: ~Animal(x) v Loves(Jack, x)
      [(False, ("Animal", "x")), (True, ("Loves", "Jack", "x"))],
      # From 4: Kills(Jack, Tuna) v Kills(Curiosity, Tuna)
      [(True, ("Kills", "Jack", "Tuna")), (True, ("Kills", "Curiosity", "Tuna"))],
      # From 5: Cat(Tuna)
      [(True, ("Cat", "Tuna"))],
      # From 6: ~Cat(x) v Animal(x)
      [(False, ("Cat", "x")), (True, ("Animal", "x"))],
  ]

  # Negated Query: ~Kills(Curiosity, Tuna)
  negated_query = [(False, ("Kills", "Curiosity", "Tuna"))]

  print("Query to Prove: Kills(Curiosity, Tuna)\n")
  proved = fol_resolution_prove(kb_cnf, negated_query)

  print("\n--- Final Verdict ---")
  if proved:
    print("Query Kills(Curiosity, Tuna) is PROVED by Resolution Refutation!")
  else:
    print("Query could NOT be proved.")