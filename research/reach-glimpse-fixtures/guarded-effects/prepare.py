import pathlib,sys,shutil,itertools,hashlib,json
src,root,out=map(pathlib.Path,sys.argv[1:]);(root/"src").mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
for f in ("effects_ffi.erl","effects_ffi.mjs"):shutil.copyfile(src/f,root/"src"/f)
# Exercise both orders for every Boolean assignment and all small integer states.
# Identical runtime observations across actual Erlang and JS implementations.
source=(src/"fixture.gleam").read_text()+"\npub fn main() {\n"
for name,b,c,r,a,z,x in itertools.product(("correlated","independent","same","partial","unknown"),("True","False"),("True","False"),("True","False"),(-1,0,2),(-1,0,2),(-1,0,2)):
    source+=f'  observe("{name}", {b}, {c}, {r}, {a}, {z}, {x}, fn() {{ {name}({b}, {c}, {x}, {r}) }})\n'
source+="  Nil\n}\n"
(root/"src/fixture.gleam").write_text(source)
(root/"gleam.toml").write_text('name = "fixture"\nversion = "0.0.0"\n')
for p in (root/"src").iterdir():shutil.copyfile(p,out/p.name)
(out/"inventory.json").write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/"src").iterdir()},indent=2))
