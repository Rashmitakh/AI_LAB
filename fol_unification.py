def is_variable(term):
  """Variables are lowercase single-token strings (e.g., 'x', 'y')."""
  return isinstance(term, str) and term.islower()


def occurs_check(var, expr, theta):
  """Checks if variable `var` appears anywhere inside `expr` under substitution `theta`."""
  if var == expr:
    return True
  elif is_variable(expr) and expr in theta:
    return occurs_check(var, theta[expr], theta)
  elif isinstance(expr, tuple):
    return any(occurs_check(var, sub_expr, theta) for sub_expr in expr)
  return False


def unify_var(var, x, theta):
  """Unifies a variable `var` with expression `x`."""
  if var in theta:
    return unify(theta[var], x, theta)
  elif is_variable(x) and x in theta:
    return unify(var, theta[x], theta)
  elif occurs_check(var, x, theta):
    return None  # Failure due to circular reference
  else:
    new_theta = theta.copy()
    new_theta[var] = x
    return new_theta


def unify(x, y, theta=None):
  """Returns the Most General Unifier (MGU) dictionary for expressions x and y, or None."""
  if theta is None:
    theta = {}

  if theta is None:
    return None
  elif x == y:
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
  else:
    return None


if __name__ == "__main__":
  # Example 1: Knows(John, x) and Knows(y, Mother(y))
  expr1 = ("Knows", "John", "x")
  expr2 = ("Knows", "y", ("Mother", "y"))
  print(f"Expr 1: {expr1}")
  print(f"Expr 2: {expr2}")
  print(f"MGU   : {unify(expr1, expr2)}\n")

  # Example 2: Unification failure (Predicate/Constant mismatch)
  expr3 = ("Knows", "John", "x")
  expr4 = ("Knows", "Mary", "z")
  print(f"Expr 3: {expr3}")
  print(f"Expr 4: {expr4}")
  print(f"MGU   : {unify(expr3, expr4)}")