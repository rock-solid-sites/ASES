# Thin role views over existing assignment, Observer and original process-note facts.
# Scope selection is a projection, not authentication/authorization. Prepare on the
# trusted caller side; deliver only the selected output to the receiving agent.
def id_ok: type=="string" and length>0;
def unique_ids: all(.[];type=="object" and (.id|id_ok)) and (map(.id)|length== (unique|length));
def valid_notes:
  type=="array" and all(.[]; type=="object" and (.assignment_id|id_ok) and (.ref|id_ok) and (.role|id_ok) and (.body|type=="string" and test("\\S")))
  and (map([.assignment_id,.ref])|length==(unique|length));
def known_time: type=="number" and .>=0 and floor==.;
def valid:
  type=="object" and
  (.assignments|type=="array" and unique_ids) and
  (.snapshot|type=="object" and (.as_of|known_time) and (.rows|type=="array" and unique_ids)) and
  (.notes|valid_notes);
def view($s;$now;$ttl):
  . as $a | ($s.rows|map(select(.id==$a.id))|first // null) as $r
  | {assignment:$a,observation:{
      snapshot_at:$s.as_of,
      evaluated_at:$now,
      ttl_seconds:$ttl,
      row_present:($r!=null),
      availability:(if $s.as_of>$now then "future" elif ($now-$s.as_of)>=$ttl then "stale" elif $r==null then "missing" else "supplied" end),
      facts:$r
    }};
if $role!="builder" and $role!="coordinator" then error("unknown role")
elif $role=="coordinator" and $target!="" then error("coordinator target must be empty; supply the authorized scope")
elif ($now|known_time|not) or ($ttl|known_time|not) or $ttl<=0 then error("invalid observation clock")
elif (valid|not) then error("invalid/duplicate supplied identities")
else . as $input
  | (if $role=="builder" then [.assignments[]|select(.id==$target)] else .assignments end) as $selected
  | if $role=="builder" and ($selected|length)!=1 then error("unknown assignment") else
      {role:$role,
       assignments:[$selected[]|view($input.snapshot;$now;$ttl)],
       original_process_notes:[$input.notes[]|. as $n|select(any($selected[];.id==$n.assignment_id))|select($role=="coordinator" or .role=="builder")],
       authority:"not-granted-by-console"}
      + (if $role=="coordinator" then
           {input_diagnostics:{unbound_note_count:([$input.notes[]|. as $n|select(any($selected[];.id==$n.assignment_id)|not)]|length),
              unbound_observation_count:([$input.snapshot.rows[]|. as $r|select(any($selected[];.id==$r.id)|not)]|length)}}
         else {} end)
    end
end
