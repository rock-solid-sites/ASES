use ases_resource_control::{access::{Grant,Policy}, now, Claim, Environment, Meter, Proposal, Store};
use ases_resource_control::catalog::Account;
use serde_json::{json,Value};
use std::fs;
use std::io::{Read,Write};
use std::os::unix::net::UnixStream;
use std::path::Path;
use std::process::{Command,Stdio};
use std::thread;
use std::time::Duration;

fn policy(uid:u32)->Policy {
    Policy{bindings:vec![],administrators:vec![],callers:vec![Grant{
        uid,role:"orchestrator".into(),accounts:vec!["acct-a".into()],egresses:vec![],
        projects:vec!["project-a".into()
    ]}]}
}
fn bootstrap(db:&Path){
    let mut s=Store::open(db).unwrap();
    s.register_account(&Account{
        id:"acct-a".into(),provider:"github".into(),payer_ref:"payer-a".into(),
        registration_status:"verified".into(),credential_status:"working".into(),
        entitlement_status:"active".into(),allowed_projects:vec!["project-a".into()],
        source:"synthetic".into(),observed_at:now(),ttl_seconds:3600,
    }).unwrap();
    s.register_meter(&Meter{
        id:"core".into(),account:"acct-a".into(),provider:"github".into(),
        product:"codespaces".into(),period:"2026-11".into(),unit:"core_minutes".into(),
        limit:100,guard:0,observed_at:now(),ttl_seconds:3600,
        source:"synthetic".into(),period_start:None,period_end:None,price_per_unit_micros:0,price_currency:None,chargeable:false
    }).unwrap();
    s.register_environment(&Environment{
        id:"codespace".into(),account:"acct-a".into(),provider:"github".into(),
        max_parallel:2,observed_at:now(),ttl_seconds:3600,source:"synthetic".into(),
    }).unwrap();
}
fn p(id:&str)->Proposal{
    Proposal{job_id:id.into(),account_id:"acct-a".into(),project_id:"project-a".into(),
        environment_id:"codespace".into(),estimated_wall_seconds:60,
        claims:vec![Claim{meter_id:"core".into(),amount:10}],
        paid_spend_cap_micros:None,paid_spend_cap_currency:None,forecast_context:None, attempt_id: None, request_fingerprint: None, discovery_fingerprint: None}
}
fn route_evaluation_request(at: i64) -> Value {
    let identity = json!({
        "provider_id": "provider-x", "account_or_egress_id": "acct-a",
        "route_id": "included-route", "model_id": "model-x", "effort": "standard"
    });
    let evidence = |value: Value| json!({
        "value": value, "source": "synthetic-qualified-observation",
        "observed_at": at, "ttl_seconds": 3600
    });
    json!({
        "op": "evaluate_route",
        "request": {
            "requirements": {
                "project_id": "project-a", "role": "builder",
                "expected_identity": identity.clone(), "data_class": "synthetic",
                "required_capabilities": [], "independent_family_required": false,
                "reference_family": null, "fallback_declared": false, "claim": null
            },
            "route": {
                "identity": identity,
                "qualified": evidence(json!(true)),
                "family": evidence(json!({"state": "known", "family": "family-a"})),
                "funding": evidence(json!("included")),
                "entitlement": evidence(json!("active")),
                "allowed_data": evidence(json!(["synthetic"])),
                "capabilities": evidence(json!(["write_environment", "test_environment"])),
                "allowance": {
                    "measurement": evidence(json!({"kind": "percentage_only", "remaining_percent": 42})),
                    "resets_at": at + 1800, "expires_at": at + 3600
                }
            }
        }
    })
}
fn codex_route_evaluation_request() -> Value {
    let identity = json!({
        "provider_id": "openai",
        "account_or_egress_id": "existing-codex-chatgpt",
        "route_id": "luna",
        "model_id": "",
        "effort": ""
    });
    let unevidenced = |value: Value| json!({
        "value": value,
        "source": "existing operator execution policy",
        "observed_at": null,
        "ttl_seconds": null
    });
    let unknown = unevidenced(Value::Null);
    json!({
        "op": "evaluate_route",
        "request": {
            "requirements": {
                "project_id": "project-a",
                "role": "builder",
                "expected_identity": identity.clone(),
                "data_class": "synthetic",
                "required_capabilities": [],
                "independent_family_required": false,
                "reference_family": null,
                "fallback_declared": false,
                "claim": null
            },
            "route": {
                "identity": identity,
                "qualified": unevidenced(json!(true)),
                "family": unknown.clone(),
                "funding": unevidenced(json!("included")),
                "entitlement": unknown.clone(),
                "allowed_data": unknown.clone(),
                "capabilities": unknown,
                "allowance": {
                    "measurement": unevidenced(json!({
                        "kind": "unknown",
                        "reason": "current allowance not observed"
                    })),
                    "resets_at": null,
                    "expires_at": null
                }
            }
        }
    })
}

#[test]
fn role_and_project_scope_are_enforced_on_actual_controller_state(){
    let d=tempfile::tempdir().unwrap();
    let db=d.path().join("state.db");
    bootstrap(&db);
    let mut s=Store::open(&db).unwrap();
    let uid=1001;
    let policy=policy(uid);
    assert!(policy.authorize(uid,&json!({"op":"quote","proposal":p("a")}),&s).is_ok());
    assert!(policy.authorize(uid,&json!({"op":"register_meter"}),&s).is_err());
    assert!(policy.authorize(uid,&json!({"op":"provider_report"}),&s).is_err());
    assert!(policy.authorize(7777,&json!({"op":"snapshot"}),&s).is_err());
    let mut changed=p("b");changed.project_id="other-project".into();
    assert!(policy.authorize(uid,&json!({"op":"reserve","proposal":changed}),&s).is_err());
    assert!(policy.authorize(uid,&json!({"op":"events","job_id":null}),&s).is_err());
    let rev=s.catalog_version().unwrap();
    s.reserve(&p("job-owned"),rev,now()).unwrap();
    assert!(policy.authorize(uid,&json!({"op":"launch_mock","job_id":"job-owned"}),&s).is_ok());
    assert!(policy.authorize(uid,&json!({"op":"job","job_id":"unrelated"}),&s).is_err());
}
#[test]
fn route_evaluation_account_scope_is_exact_and_egress_requires_an_explicit_grant() {
    let d=tempfile::tempdir().unwrap();
    let db=d.path().join("state.db");
    bootstrap(&db);
    let s=Store::open(&db).unwrap();
    let uid=1001;
    let policy=policy(uid);

    let in_account=route_evaluation_request(now());
    assert!(policy.authorize(uid,&in_account,&s).is_ok());

    let mut out_of_account=route_evaluation_request(now());
    out_of_account["request"]["route"]["identity"]["account_or_egress_id"]=json!("acct-b");
    out_of_account["request"]["requirements"]["expected_identity"]["account_or_egress_id"]=json!("acct-b");
    let denied=policy.authorize(uid,&out_of_account,&s).unwrap_err();
    assert!(denied.to_string().contains("route account/egress outside caller scope"));

    let mut foreign_requested_account=route_evaluation_request(now());
    foreign_requested_account["request"]["requirements"]["expected_identity"]["account_or_egress_id"]=json!("acct-b");
    let denied=policy.authorize(uid,&foreign_requested_account,&s).unwrap_err();
    assert!(denied.to_string().contains("route account/egress outside caller scope"));

    let mut egress_route=route_evaluation_request(now());
    egress_route["request"]["route"]["identity"]["account_or_egress_id"]=json!("203.0.113.8");
    egress_route["request"]["requirements"]["expected_identity"]["account_or_egress_id"]=json!("203.0.113.8");
    assert!(policy.authorize(uid,&egress_route,&s).is_err());

    let explicit_egress=Policy {
        bindings:vec![],
        administrators:vec![],
        callers:vec![Grant {
            uid,
            role:"orchestrator".into(),
            accounts:vec!["acct-a".into()],
            egresses:vec!["203.0.113.8".into()],
            projects:vec!["project-a".into()],
        }],
    };
    assert!(explicit_egress.authorize(uid,&egress_route,&s).is_ok());
}

#[test]
fn existing_codex_included_route_facts_are_visible_but_never_claim_reservation() {
    let d=tempfile::tempdir().unwrap();
    let db=d.path().join("state.db");
    bootstrap(&db);
    let input=codex_route_evaluation_request();

    let output=Command::new(env!("CARGO_BIN_EXE_ases-resource-control"))
        .arg(&db).arg("request").arg(input.to_string()).output().unwrap();
    assert!(output.status.success(),"{}",String::from_utf8_lossy(&output.stderr));
    let reply:Value=serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(reply["ok"],true);
    assert_eq!(reply["result"]["identity"]["provider_id"],"openai");
    assert_eq!(reply["result"]["identity"]["route_id"],"luna");
    assert_eq!(reply["result"]["role_suitability"],"unknown");
    assert_eq!(reply["result"]["reservability"],"unknown");
    assert_eq!(reply["result"]["reservation_created"],false);
    assert_eq!(reply["result"]["allocation_authorized"],false);
    assert_eq!(reply["result"]["dispatch_authorized"],false);
    assert!(reply["result"]["reasons"].as_array().unwrap().iter()
        .any(|reason|reason.as_str().unwrap().contains("current allowance not observed")));

    let s=Store::open(&db).unwrap();
    let unbound=policy(1001).authorize(1001,&input,&s).unwrap_err();
    assert!(unbound.to_string().contains("route account/egress outside caller scope"));
}

#[test]
fn administrative_privileges_are_explicit_and_unscoped(){
    let d=tempfile::tempdir().unwrap();
    let db=d.path().join("state.db");
    bootstrap(&db);
    let s=Store::open(&db).unwrap();
    let p=Policy{bindings:vec![],administrators:vec![555],callers:vec![]};
    assert_eq!(p.authorize(555,&json!({"op":"register_account"}),&s).unwrap().role,"admin");
    assert!(p.authorize(556,&json!({"op":"snapshot"}),&s).is_err());
}
#[test]
fn unix_gateway_refuses_admin_operations_from_orchestrator_uid(){
    let d=tempfile::tempdir().unwrap();
    let db=d.path().join("state.db");
    let socket=d.path().join("gate.sock");
    let config=d.path().join("policy.json");
    bootstrap(&db);
    // The policy is administered out of band. This test deliberately grants
    // the test process only orchestrator, not admin, capability.
    let uid=unsafe { libc::geteuid() };
    fs::write(&config,serde_json::to_vec(&policy(uid)).unwrap()).unwrap();
    let gateway=env!("CARGO_BIN_EXE_resource-gateway");
    let controller=env!("CARGO_BIN_EXE_ases-resource-control");
    let mut child=Command::new(gateway)
        .arg(&db).arg(&socket).arg(&config).arg(controller)
        .stdout(Stdio::null()).stderr(Stdio::piped()).spawn().unwrap();
    for _ in 0..100{
        if socket.exists(){break;}
        thread::sleep(Duration::from_millis(15));
    }
    assert!(socket.exists(),"gateway failed to create Unix socket");
    let send=|message:serde_json::Value|{
        let mut stream=UnixStream::connect(&socket).unwrap();
        stream.write_all(serde_json::to_string(&message).unwrap().as_bytes()).unwrap();
        stream.shutdown(std::net::Shutdown::Write).unwrap();
        let mut out=String::new();stream.read_to_string(&mut out).unwrap();
        serde_json::from_str::<serde_json::Value>(&out).unwrap()
    };
    let denial=send(json!({"op":"register_meter","meter":{"id":"unauthorized"}}));
    assert_eq!(denial["ok"],false);
    assert!(denial["error"].as_str().unwrap().contains("prohibited"));
    let allowed=send(json!({"op":"quote","proposal":p("socket-job")}));
    assert_eq!(allowed["ok"],true);
    assert_eq!(allowed["result"]["eligible"],true);
    let evaluation=send(route_evaluation_request(now()));
    assert_eq!(evaluation["ok"],true,"{evaluation}");
    assert_eq!(evaluation["result"]["role_suitability"],"eligible");
    assert_eq!(evaluation["result"]["reservability"],"unreservable");
    assert_eq!(evaluation["result"]["reservation_created"],false);
    assert_eq!(evaluation["result"]["dispatch_authorized"],false);
    let mut store=Store::open(&db).unwrap();
    let revision=store.catalog_version().unwrap();
    store.reserve(&p("socket-job"),revision,now()).unwrap();
    store.acknowledge("socket-job","socket-ack",revision,now()).unwrap();
    drop(store);
    let first=send(json!({"op":"begin_launch","job_id":"socket-job","launch_id":"socket-launch",
        "identity":null,"expected_catalog":revision}));
    assert_eq!(first["ok"],true);
    assert_eq!(first["result"]["status"],"DispatchGranted");
    let replay=send(json!({"op":"begin_launch","job_id":"socket-job","launch_id":"socket-launch",
        "identity":null,"expected_catalog":revision}));
    assert_eq!(replay["result"]["status"],"PendingObservation");
    let snapshot=send(json!({"op":"snapshot"}));
    assert_eq!(snapshot["ok"],true);
    assert_eq!(snapshot["result"]["balances"].as_array().unwrap().len(),1);
    child.kill().unwrap();
    child.wait().unwrap();
    fs::remove_file(&socket).unwrap();
    let collector_policy=Policy{bindings:vec![],administrators:vec![],callers:vec![Grant{
        uid,role:"collector".into(),accounts:vec!["acct-a".into()],egresses:vec![],projects:vec!["project-a".into()]}]};
    fs::write(&config,serde_json::to_vec(&collector_policy).unwrap()).unwrap();
    let mut collector=Command::new(gateway).arg(&db).arg(&socket).arg(&config).arg(controller)
        .stdout(Stdio::null()).stderr(Stdio::piped()).spawn().unwrap();
    for _ in 0..100 { if socket.exists(){break;} thread::sleep(Duration::from_millis(15)); }
    assert!(socket.exists(),"collector gateway failed to create Unix socket");
    let observe=|message:serde_json::Value|{
        let mut stream=UnixStream::connect(&socket).unwrap();
        stream.write_all(serde_json::to_string(&message).unwrap().as_bytes()).unwrap();
        stream.shutdown(std::net::Shutdown::Write).unwrap();
        let mut out=String::new();stream.read_to_string(&mut out).unwrap();
        serde_json::from_str::<serde_json::Value>(&out).unwrap()
    };
    let denied_evaluation=observe(route_evaluation_request(now()));
    assert_eq!(denied_evaluation["ok"],false);
    let process=json!({"pid":1234,"start_token":"gateway-test-start"});
    let started=observe(json!({"op":"observe_launch","job_id":"socket-job","launch_id":"socket-launch",
        "observation":{"result":"started","process":process.clone()}}));
    assert_eq!(started["ok"],true);
    let exited=observe(json!({"op":"observe_launch_exit","job_id":"socket-job","launch_id":"socket-launch",
        "observation":{"process":process,"status":{"kind":"code","code":0}}}));
    assert_eq!(exited["ok"],true);
    collector.kill().unwrap();
    collector.wait().unwrap();
}
