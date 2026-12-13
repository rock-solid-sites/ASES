pub fn left(x: Int) -> Int { x + 10 }
pub fn right(x: Int) -> Int { x + 20 }
pub fn branch_two(b: Bool, x: Int) -> Int {
  let g = case b { True -> left False -> right }
  g(x)
}
pub fn branch_same(b: Bool, x: Int) -> Int {
  let g = case b { True -> left False -> left }
  g(x)
}
pub fn shadow(x: Int) -> Int {
  let g = left
  let g = right
  g(x)
}
pub fn capture(b: Bool, x: Int) -> Int {
  let g = case b { True -> left False -> right }
  let h = fn(y) { g(y) }
  let g = right
  h(x) + g(x) - right(x)
}
pub fn unknown(f: fn(Int) -> Int, x: Int) -> Int { f(x) }
pub fn branch_unknown(b: Bool, f: fn(Int) -> Int, x: Int) -> Int {
  let g = case b { True -> left False -> f }
  g(x)
}
fn invoke(f: fn(Int) -> Int, x: Int) -> Int { f(x) }
pub fn forward(b: Bool, x: Int) -> Int {
  let g = case b { True -> left False -> right }
  invoke(g, x)
}
fn choose(b: Bool) -> fn(Int) -> Int { case b { True -> left False -> right } }
pub fn returned(b: Bool, x: Int) -> Int {
  let g = choose(b)
  g(x)
}
pub fn main() {
  let assert 11 = branch_two(True, 1)
  let assert 21 = branch_two(False, 1)
  let assert 11 = branch_same(True, 1)
  let assert 11 = branch_same(False, 1)
  let assert 21 = shadow(1)
  let assert 11 = capture(True, 1)
  let assert 21 = capture(False, 1)
  let assert 100 = unknown(fn(x) { x + 99 }, 1)
  let assert 11 = branch_unknown(True, fn(x) { x + 99 }, 1)
  let assert 100 = branch_unknown(False, fn(x) { x + 99 }, 1)
  let assert 11 = forward(True, 1)
  let assert 21 = forward(False, 1)
  let assert 11 = returned(True, 1)
  let assert 21 = returned(False, 1)
  Nil
}
