from pathlib import Path
import sys
src=Path(sys.argv[1])/"resource-control"/"src"
p=src/"lib.rs"
s=p.read_text()
a=s.index("    pub fn balances(&mut self, at: i64) -> Result<Vec<Balance>> {")
b=s.index("    fn validate_proposal(",a)
s=s[:a]+'''    pub fn balances(&mut self, at: i64) -> Result<Vec<Balance>> {
        bulk_candidate::bulk(self,at,bulk_candidate::BULK)
    }
'''+s[b:]
s=s.replace("#[cfg(test)] mod bulk;","mod bulk_candidate;")
p.write_text(s)
code=(Path(__file__).resolve().parent/"bulk.rs").read_text().split("const T:i64=",1)[0]
assert code.count("const BULK:")==1 and code.count("fn bulk(")==1
code=code.replace("use std::time::Instant;\n","").replace("const BULK:","pub(super) const BULK:").replace("fn bulk(","pub(super) fn bulk(")
(src/"bulk_candidate.rs").write_text(code)
