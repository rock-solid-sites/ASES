from pathlib import Path
import shutil
import sys
root=Path(sys.argv[1])/"resource-control"/"src"
p=root/"lib.rs"
s=p.read_text()
# Share original checked arithmetic without changing the baseline query sequence.
start=s.index("        let effective = match (provider_used, watermark) {",s.index("    fn balance("))
end=s.index("        let mut reserved:",start)
s=s[:start]+'''        let after: i64 = match (provider_used, watermark) {
            (Some(_), Some(through)) => tx.query_row(
                "SELECT COALESCE(SUM(amount),0) FROM usage_events WHERE meter_id=?1 AND occurred_at>?2",
                params![id,through], |r| r.get(0))?,
            _ => 0,
        };
'''+s[end:]
start=s.index("        let headroom = as_i64(m.limit",s.index("    fn balance("))
s=s[:start]+'''        Self::balance_from_totals(m,id,at,local,provider_used,watermark,after,reserved)
    }
    fn balance_from_totals(m:Meter,id:&str,at:i64,local:i64,provider_used:Option<i64>,watermark:Option<i64>,after:i64,reserved:i64)->Result<Balance>{
        let effective = match (provider_used,watermark) {
            (Some(reported),Some(_)) => std::cmp::max(local,checked_add(reported,after,"reported+recent usage")?),
            (Some(reported),None) => checked_add(reported,local,"unknown report coverage")?,
            (None,_) => local,
        };
'''+s[start:]
s+='\n#[cfg(test)] mod bulk;\n'
p.write_text(s)
shutil.copyfile(Path(__file__).resolve().parent/"bulk.rs",root/"bulk.rs")
