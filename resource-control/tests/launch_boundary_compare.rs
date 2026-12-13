use ases_resource_control::{Claim, Environment, Meter, Proposal, Store, BeginLaunchResult};
use ases_resource_control::catalog::Account;
const T:i64=1_800_000_000;
fn account(id:&str,provider:&str,ttl:i64)->Account {
    Account{id:id.into(),provider:provider.into(),payer_ref:format!("payer-{id}"),
    registration_status:"verified".into(),credential_status:"working".into(),entitlement_status:"active".into(),
    allowed_projects:vec!["project".into()],source:"synthetic".into(),observed_at:T,ttl_seconds:ttl}
}
fn meter(id:&str,acct:&str,provider:&str)->Meter {
    Meter{id:id.into(),account:acct.into(),provider:provider.into(),product:"compute".into(),period:"fixture".into(),unit:"core_minutes".into(),
    limit:100,guard:0,observed_at:T,ttl_seconds:2000,source:"synthetic".into(),
    period_start:None,period_end:None,price_per_unit_micros:0,price_currency:None,chargeable:false}
}
fn setup(account_ttl:i64,m:Meter)->(tempfile::TempDir,Store,Proposal) {
    let d=tempfile::tempdir().unwrap();
    let mut s=Store::open(&d.path().join("ledger.sqlite")).unwrap();
    s.register_account(&account("a","github",account_ttl)).unwrap();
    s.register_meter(&m).unwrap();
    s.register_environment(&Environment{id:"env".into(),account:"a".into(),provider:"github".into(),max_parallel:2,observed_at:T,ttl_seconds:2000,source:"synthetic".into()}).unwrap();
    let p=Proposal{job_id:"j".into(),account_id:"a".into(),project_id:"project".into(),environment_id:"env".into(),
        estimated_wall_seconds:60,claims:vec![Claim{meter_id:m.id,amount:40}],
        paid_spend_cap_micros:None,paid_spend_cap_currency:None,forecast_context:None, attempt_id: None, request_fingerprint: None, discovery_fingerprint: None};
    (d,s,p)
}
fn authorize(s:&mut Store,p:&Proposal)->i64 {
    let rev=s.catalog_version().unwrap();
    assert!(s.quote(p,T).unwrap().eligible);
    s.reserve(p,rev,T).unwrap();
    s.acknowledge(&p.job_id,"ack",rev,T).unwrap();
    rev
}
fn assert_refused(s:&mut Store,rev:i64,at:i64,mock:bool) {
    let before=s.job("j").unwrap();
    let events=s.event_log(Some("j")).unwrap();
    let denied=if mock {s.launch_mock("j","l",at).is_err()} else {s.begin_launch("j","l",rev,at).is_err()};
    assert!(denied,"launch unexpectedly accepted");
    assert_eq!(before,s.job("j").unwrap());
    assert_eq!(events,s.event_log(Some("j")).unwrap());
    assert_eq!(s.balances(at).unwrap()[0].active_reserved_remaining,40);
}
#[test]
fn ttl_exact_boundary() {
    let mut m=meter("core","a","github");m.ttl_seconds=10;
    let (_d,mut s,p)=setup(2000,m);
    assert!(s.quote(&p,T+9).unwrap().eligible);
    assert!(!s.quote(&p,T+10).unwrap().eligible,"exact TTL accepted");
}
#[test]
fn reservation_exact_expiry() {
    for mock in [true,false] {
        let (_d,mut s,p)=setup(2000,meter("core","a","github"));
        let rev=authorize(&mut s,&p);
        assert_refused(&mut s,rev,T+900,mock);
        assert_eq!(s.expire_unlaunched(T+900).unwrap(),1);
    }
}
#[test]
fn account_expiry_mock_parity() {
    for mock in [false,true] {
        let (_d,mut s,p)=setup(10,meter("core","a","github"));
        let rev=authorize(&mut s,&p);
        assert_refused(&mut s,rev,T+11,mock);
    }
}
#[test]
fn shifted_forecast_mock_parity() {
    for mock in [false,true] {
        let mut m=meter("core","a","github");m.period_end=Some(T+60);
        let (_d,mut s,p)=setup(2000,m);
        let rev=authorize(&mut s,&p);
        assert_refused(&mut s,rev,T+1,mock);
    }
}
#[test]
fn future_observation_rejected() {
    let mut m=meter("core","a","github");m.observed_at=T+1;
    let (_d,mut s,p)=setup(2000,m);
    assert!(!s.quote(&p,T).unwrap().eligible);
    assert!(s.quote(&p,T+1).unwrap().eligible);
}
#[test]
fn catalog_shrink_or_price_change_refused() {
    for mock in [true,false] {
        for change in [0,1,2] {
            let mut m=meter("core","a","github");
            let (_d,mut s,p)=setup(2000,m.clone());
            let rev=authorize(&mut s,&p);
            if change==0 {m.limit=39;}
            else if change==1 {m.chargeable=true;m.price_per_unit_micros=1;m.price_currency=Some("USD".into());}
            else {m.chargeable=true;assert!(s.register_meter(&m).is_err());continue;}
            s.register_meter(&m).unwrap();
            assert_refused(&mut s,rev,T+1,mock);
        }
    }
}
#[test]
fn late_debit_refused() {
    for mock in [true,false] {
        let (_d,mut s,p)=setup(2000,meter("core","a","github"));
        let rev=authorize(&mut s,&p);
        s.provider_report("external","core",61,None,T+1,"synthetic").unwrap();
        assert_refused(&mut s,rev,T+1,mock);
    }
}
#[test]
fn positive_neighbor_and_replay() {
    let (_d,mut s,p)=setup(2000,meter("core","a","github"));
    let rev=authorize(&mut s,&p);
    assert!(matches!(s.begin_launch("j","l",rev,T+1).unwrap(),BeginLaunchResult::DispatchGranted(_)));
    assert!(matches!(s.begin_launch("j","l",rev,T+2).unwrap(),BeginLaunchResult::PendingObservation{..}));
    assert_eq!(s.balances(T+2).unwrap()[0].active_reserved_remaining,40);
    let (_d,mut s,p)=setup(2000,meter("core","a","github"));
    authorize(&mut s,&p);
    assert_eq!(s.launch_mock("j","l",T+1).unwrap(),"MOCK_RUNNING");
}
#[test]
fn cross_account_claim_refused_atomically() {
    let (_d,mut s,mut p)=setup(2000,meter("core","a","github"));
    s.register_account(&account("b","phoenix-grove",2000)).unwrap();
    s.register_meter(&meter("model","b","phoenix-grove")).unwrap();
    p.claims.push(Claim{meter_id:"model".into(),amount:20});
    let rev=s.catalog_version().unwrap();
    assert!(!s.quote(&p,T).unwrap().eligible);
    assert!(s.reserve(&p,rev,T).is_err());
    assert!(s.job("j").is_err());
    assert!(s.balances(T).unwrap().iter().all(|b|b.available==100 && b.active_reserved_remaining==0));
    p.claims.pop();
    assert!(s.reserve(&p,rev,T).is_ok());
}
