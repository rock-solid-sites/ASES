@external(erlang, "effects_ffi", "put_a")
@external(javascript, "./effects_ffi.mjs", "put_a")
fn put_a(x: Int) -> Int
@external(erlang, "effects_ffi", "put_b")
@external(javascript, "./effects_ffi.mjs", "put_b")
fn put_b(x: Int) -> Int
@external(erlang, "effects_ffi", "take_a")
@external(javascript, "./effects_ffi.mjs", "take_a")
fn take_a() -> Int
@external(erlang, "effects_ffi", "take_b")
@external(javascript, "./effects_ffi.mjs", "take_b")
fn take_b() -> Int
@external(erlang, "effects_ffi", "fail_b")
@external(javascript, "./effects_ffi.mjs", "fail_b")
fn fail_b() -> Int
@external(erlang, "effects_ffi", "mystery")
@external(javascript, "./effects_ffi.mjs", "mystery")
fn mystery() -> Int
@external(erlang, "effects_ffi", "observe")
@external(javascript, "./effects_ffi.mjs", "observe")
fn observe(name: String, b: Bool, c: Bool, reverse: Bool, a: Int, z: Int, x: Int, f: fn() -> #(Int, Int)) -> Nil

fn pair(w: fn(Int) -> Int, r: fn() -> Int, x: Int, reverse: Bool) -> #(Int, Int) {
  case reverse {
    False -> {
      let p = w(x)
      let q = r()
      #(p, q)
    }
    True -> {
      let q = r()
      let p = w(x)
      #(p, q)
    }
  }
}
pub fn correlated(b: Bool, _c: Bool, x: Int, reverse: Bool) -> #(Int, Int) {
  let w = case b { True -> put_a False -> put_b }
  let r = case b { True -> take_b False -> take_a }
  pair(w, r, x, reverse)
}
pub fn independent(b: Bool, c: Bool, x: Int, reverse: Bool) -> #(Int, Int) {
  let w = case b { True -> put_a False -> put_b }
  let r = case c { True -> take_b False -> take_a }
  pair(w, r, x, reverse)
}
pub fn same(b: Bool, _c: Bool, x: Int, reverse: Bool) -> #(Int, Int) {
  let w = case b { True -> put_a False -> put_b }
  let r = case b { True -> take_a False -> take_b }
  pair(w, r, x, reverse)
}
pub fn partial(_b: Bool, _c: Bool, x: Int, reverse: Bool) -> #(Int, Int) {
  pair(put_a, fail_b, x, reverse)
}
pub fn unknown(_b: Bool, _c: Bool, x: Int, reverse: Bool) -> #(Int, Int) {
  pair(put_a, mystery, x, reverse)
}
