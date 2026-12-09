from pathlib import Path
import shutil,sys
src=Path(sys.argv[1])/"resource-control"/"src"
p=src/"bulk.rs"
with p.open("a") as f:f.write('\n#[path="affected.rs"] mod affected;\n')
shutil.copyfile(Path(__file__).resolve().parent/"affected.rs",src/"affected.rs")
