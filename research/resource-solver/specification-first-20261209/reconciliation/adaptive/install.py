from pathlib import Path
import shutil,sys
src=Path(sys.argv[1])/"resource-control"/"src"
with (src/"affected.rs").open("a") as f:f.write('\n#[path="adaptive.rs"] mod adaptive;\n')
shutil.copyfile(Path(__file__).resolve().parent/"adaptive.rs",src/"adaptive.rs")
