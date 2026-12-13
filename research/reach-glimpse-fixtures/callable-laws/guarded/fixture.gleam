pub fn left(x: Int) -> Int { x + 10 }
pub fn right(x: Int) -> Int { x + 20 }
pub fn correlated(b: Bool, x: Int) -> Int {
  let g = case b { True -> left False -> right }
  let h = case b { True -> right False -> left }
  g(x) * 100 + h(x)
}
pub fn independent(b: Bool, c: Bool, x: Int) -> Int {
  let g = case b { True -> left False -> right }
  let h = case c { True -> right False -> left }
  g(x) * 100 + h(x)
}
pub fn conditional(b: Bool, x: Int) -> Int {
  let g = left
  case b { True -> g(x) False -> x }
}
pub fn main() {
  let assert 1121 = correlated(True, 1)
  let assert 2111 = correlated(False, 1)
  let assert 1121 = independent(True, True, 1)
  let assert 1111 = independent(True, False, 1)
  let assert 2121 = independent(False, True, 1)
  let assert 2111 = independent(False, False, 1)
  let assert 11 = conditional(True, 1)
  let assert 1 = conditional(False, 1)
  Nil
}
