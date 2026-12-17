use ases_resource_control::{
    access::{Grant,Policy,RouteBinding}, archive::verify_archive, now, BeginLaunchResult,
    Claim, Environment, LaunchExitObservation, LaunchIdentity, LaunchObservation, Meter,
    ProcessExitStatus, ProcessIdentity, Proposal, ReceiptBinding, Store, UsageReceipt,
};
use ases_resource_control::catalog::Account;
use serde_json::json;
use tempfile::TempDir;

fn account(id:&str,provider:&str,at:i64)->Account{
    Account{id:id.into(),provider:provider.into(),payer_ref:format!("payer-{id}"),
        registration_status:"verified".into(),credential_status:"working".into(),
        entitlement_status:"active".into(),allowed_projects:vec!["project".into()],
        source:"synthetic-functional-fixture".into(),observed_at:at,ttl_seconds:3600}
}
fn meter(id:&str,owner:&str,provider:&str,product:&str,unit:&str,limit:u64,at:i64)->Meter{
    Meter{id:id.into(),account:owner.into(),provider:provider.into(),product:product.into(),
        period:"period-1".into(),unit:unit.into(),limit,guard:0,observed_at:at,ttl_seconds:3600,
        source:"synthetic-functional-fixture".into(),period_start:None,period_end:None,
        price_per_unit_micros:0,price_currency:None,chargeable:false}
}
fn proposal(job:&str)->Proposal{
    Proposal{job_id:job.into(),account_id:"account-a".into(),project_id:"project".into(),
        environment_id:"environment-a".into(),estimated_wall_seconds:60,
        claims:vec![Claim{meter_id:"meter-a".into(),amount:40},
            Claim{meter_id:"meter-b".into(),amount:20},Claim{meter_id:"meter-c".into(),amount:100}],
        paid_spend_cap_micros:None,paid_spend_cap_currency:None,forecast_context:None,
        attempt_id:Some("attempt-a".into()),request_fingerprint:Some("a".repeat(64)),
        discovery_fingerprint:Some("b".repeat(64))}
}
fn route_bindings()->Vec<RouteBinding>{
    [
        ("meter-a","account-a","payer-account-a","provider-a","product-a","unit-a"),
        ("meter-b","account-b","payer-account-b","provider-b","product-b","unit-b"),
        ("meter-c","account-c","payer-account-c","provider-c","product-c","unit-c"),
    ].into_iter().map(|(meter_id,owner,payer_ref,provider,product,unit)|RouteBinding{
        attempt_id:"attempt-a".into(),meter_id:meter_id.into(),owner:owner.into(),payer_ref:payer_ref.into(),
        provider:provider.into(),product:product.into(),period:"period-1".into(),unit:unit.into(),
        route_id:"symbolic-route".into(),funding_kind:"free-only".into(),
    }).collect()
}
fn policy(uid:u32,role:&str,accounts:&[&str])->Policy{
    Policy{administrators:vec![],callers:vec![Grant{uid,role:role.into(),
        accounts:accounts.iter().map(|a|(*a).into()).collect(),egresses:vec![],projects:vec!["project".into()]}],
        bindings:route_bindings()}
}
fn fixture()->(TempDir,Store,Proposal,Policy,i64,i64){
    let dir=tempfile::tempdir().unwrap();
    let mut store=Store::open(dir.path().join("resource.sqlite")).unwrap();
    let at=now();
    for (id,provider) in [("account-a","provider-a"),("account-b","provider-b"),("account-c","provider-c")]{
        store.register_account(&account(id,provider,at)).unwrap();
    }
    for m in [meter("meter-a","account-a","provider-a","product-a","unit-a",100,at),
              meter("meter-b","account-b","provider-b","product-b","unit-b",50,at),
              meter("meter-c","account-c","provider-c","product-c","unit-c",1000,at)]{
        store.register_meter(&m).unwrap();
    }
    store.register_environment(&Environment{id:"environment-a".into(),account:"account-a".into(),
        provider:"provider-a".into(),max_parallel:3,observed_at:at,ttl_seconds:3600,
        source:"synthetic-functional-fixture".into()}).unwrap();
    let revision=store.catalog_version().unwrap();
    let p=proposal("functional-job");
    let policy=policy(7001,"orchestrator",&["account-a","account-b","account-c"]);
    (dir,store,p,policy,at,revision)
}
fn identity(p:&Proposal)->LaunchIdentity{p.launch_identity().unwrap()}
fn balances(store:&mut Store,at:i64)->Vec<i64>{
    let mut values:Vec<_>=store.balances(at).unwrap().into_iter().map(|b|(b.meter_id,b.available)).collect();
    values.sort_by(|a,b|a.0.cmp(&b.0));values.into_iter().map(|(_,n)|n).collect()
}
fn receipt(p:&Proposal,at:i64,amount:u64)->UsageReceipt{
    UsageReceipt{id:"receipt-b-1".into(),job_id:p.job_id.clone(),attempt_id:p.attempt_id.clone().unwrap(),
        binding:ReceiptBinding{meter_id:"meter-b".into(),owner:"account-b".into(),payer_ref:"payer-account-b".into(),
            provider:"provider-b".into(),product:"product-b".into(),period:"period-1".into(),unit:"unit-b".into()},
        amount,occurred_at:at,received_at:at+1,source:"synthetic:provider-b".into()}
}

#[test]
fn mixed_account_admission_is_all_or_nothing_and_full_view_requires_every_owner(){
    let (_dir,mut store,p,all_policy,at,revision)=fixture();
    let request=json!({"op":"reserve","proposal":p});
    assert!(all_policy.authorize(7001,&request,&store).is_ok());
    store.reserve(&p,revision,at).unwrap();
    assert_eq!(balances(&mut store,at),vec![60,30,900]);

    let before=balances(&mut store,at);
    let missing_b=policy(7002,"orchestrator",&["account-a","account-c"]);
    let refused=proposal("missing-b-owner");
    assert!(missing_b.authorize(7002,&json!({"op":"reserve","proposal":refused}),&store).is_err());
    assert!(store.job("missing-b-owner").is_err());
    assert!(store.event_log(Some("missing-b-owner")).unwrap().is_empty());
    assert_eq!(balances(&mut store,at),before);

    let viewer=policy(7003,"viewer",&["account-a"]);
    assert!(viewer.authorize(7003,&json!({"op":"job","job_id":"functional-job"}),&store).is_err());
    let collector=policy(7004,"collector",&["account-b"]);
    let b_receipt=receipt(&p,at+2,1);
    assert!(collector.authorize(7004,&json!({"op":"observe_receipt","receipt":b_receipt}),&store).is_ok());
    assert!(collector.authorize(7004,&json!({"op":"job","job_id":"functional-job"}),&store).is_err());
}

#[test]
fn b_receipt_is_attempt_bound_replay_safe_and_preserves_overrun_and_local_archive(){
    let (dir,mut store,p,all_policy,at,revision)=fixture();
    all_policy.authorize(7001,&json!({"op":"reserve","proposal":p}),&store).unwrap();
    store.reserve(&p,revision,at).unwrap();
    store.acknowledge(&p.job_id,"ack-1",revision,at).unwrap();
    assert!(matches!(store.begin_launch_with_identity(&p.job_id,"attempt-a",Some(&identity(&p)),revision,at+1).unwrap(),BeginLaunchResult::DispatchGranted(_)));
    let process=ProcessIdentity{pid:77,start_token:"synthetic-start".into()};
    store.observe_launch(&p.job_id,"attempt-a",&LaunchObservation::Started{process:process.clone()},at+2).unwrap();
    store.observe_launch_exit(&p.job_id,"attempt-a",&LaunchExitObservation{process,status:ProcessExitStatus::Code{code:0}},at+3).unwrap();
    assert_eq!(store.balances(at+3).unwrap().into_iter().find(|b|b.meter_id=="meter-b").unwrap().active_reserved_remaining,20);

    let collector=policy(7004,"collector",&["account-b"]);
    let r=receipt(&p,at+4,60);
    collector.authorize(7004,&json!({"op":"observe_receipt","receipt":r}),&store).unwrap();
    assert_eq!(store.observe_usage_receipt(&r).unwrap(),"USAGE_RECORDED");
    assert_eq!(store.observe_usage_receipt(&r).unwrap(),"USAGE_REPLAY");
    let mut wrong_attempt=r.clone();wrong_attempt.id="receipt-wrong-attempt".into();wrong_attempt.attempt_id="attempt-wrong".into();
    assert!(collector.authorize(7004,&json!({"op":"observe_receipt","receipt":wrong_attempt}),&store).is_err());
    let mut wrong_envelope=r.clone();wrong_envelope.id="receipt-wrong-envelope".into();wrong_envelope.binding.payer_ref="payer-other".into();
    assert!(store.observe_usage_receipt(&wrong_envelope).is_err());

    assert_eq!(store.observe_usage("external-b",None,"meter-b",3,at+5,"synthetic:provider-b").unwrap(),"USAGE_RECORDED");
    assert_eq!(store.observe_usage("external-b",None,"meter-b",3,at+5,"synthetic:provider-b").unwrap(),"USAGE_REPLAY");
    store.finalize(&p.job_id,"completed",at+6).unwrap();
    let after=store.balances(at+6).unwrap().into_iter().find(|b|b.meter_id=="meter-b").unwrap();
    assert_eq!(after.active_reserved_remaining,0);
    assert_eq!(after.local_observed,63);
    assert_eq!(after.available,-13);
    let reconciliation=store.reconcile(at+6).unwrap();
    assert_eq!(reconciliation["settlement"],"NOT_ESTABLISHED_BY_LOCAL_LEDGER");
    assert!(reconciliation["deficits"].as_array().unwrap().iter().any(|d|d["meter"]=="meter-b"));

    let archive=dir.path().join("composed-session.jsonl.gz");
    let manifest=store.export_session(&p.job_id,&archive).unwrap();
    let (_restore_dir,mut restored,_p,_policy,_restore_at,_restore_revision)=fixture();
    assert_eq!(restored.restore_session(&archive,&manifest.sha256,manifest.records).unwrap(),manifest.records);
    assert_eq!(restored.job(&p.job_id).unwrap(),store.job(&p.job_id).unwrap());
    assert_eq!(restored.event_log(Some(&p.job_id)).unwrap(),store.event_log(Some(&p.job_id)).unwrap());
    let mut bytes=std::fs::read(&archive).unwrap();bytes[0]^=1;std::fs::write(&archive,bytes).unwrap();
    assert!(verify_archive(&archive,&manifest.sha256,manifest.records).is_err());
}

#[test]
fn post_ack_entitlement_change_holds_reservation_until_fresh_acknowledgement(){
    let (_dir,mut store,p,_policy,at,revision)=fixture();
    store.reserve(&p,revision,at).unwrap();
    store.acknowledge(&p.job_id,"ack-1",revision,at).unwrap();
    let before_job=store.job(&p.job_id).unwrap();
    let before_events=store.event_log(Some(&p.job_id)).unwrap();
    let before_balances=balances(&mut store,at+1);
    let mut inactive=account("account-b","provider-b",at+1);inactive.entitlement_status="expired".into();
    store.register_account(&inactive).unwrap();
    let changed_revision=store.catalog_version().unwrap();
    assert!(store.begin_launch_with_identity(&p.job_id,"attempt-a",Some(&identity(&p)),revision,at+2).is_err());
    assert_eq!(store.job(&p.job_id).unwrap(),before_job);
    assert_eq!(store.event_log(Some(&p.job_id)).unwrap(),before_events);
    assert_eq!(balances(&mut store,at+2),before_balances);
    let restored=account("account-b","provider-b",at+3);
    store.register_account(&restored).unwrap();
    let latest=store.catalog_version().unwrap();
    assert!(latest>changed_revision);
    assert_eq!(store.acknowledge(&p.job_id,"ack-2",latest,at+4).unwrap(),"AUTHORIZED_REVALIDATED");
    assert!(matches!(store.begin_launch_with_identity(&p.job_id,"attempt-a",Some(&identity(&p)),latest,at+5).unwrap(),BeginLaunchResult::DispatchGranted(_)));
}

#[test]
fn provider_usage_without_watermark_is_added_to_local_usage_not_zeroed(){
    let (_dir,mut store,_p,_policy,at,_revision)=fixture();
    store.provider_report("report-b","meter-b",15,None,at,"synthetic:provider-b").unwrap();
    store.observe_usage("local-b",None,"meter-b",10,at+1,"synthetic:provider-b").unwrap();
    let balance=store.balances(at+1).unwrap().into_iter().find(|b|b.meter_id=="meter-b").unwrap();
    assert_eq!(balance.effective_consumed,25);
    assert_eq!(balance.available,25);
}

// Restart the Store and use a new trusted policy, not caller JSON. Verify
// no job, event or balance changes from a denied effect; restored authority
// can still complete the same reserved operation.
#[test]
fn revoked_binding_after_reserve_denies_acknowledge() {
    let (dir,mut store,p,policy,at,rev)=fixture();
    policy.authorize(7001,&json!({"op":"reserve","proposal":p}),&store).unwrap();
    store.reserve(&p,rev,at).unwrap();
    let job=store.job(&p.job_id).unwrap();
    let events=store.event_log(Some(&p.job_id)).unwrap();
    let before=balances(&mut store,at);
    drop(store);
    let mut store=Store::open(dir.path().join("resource.sqlite")).unwrap();
    let mut revoked=policy.clone();
    revoked.bindings.retain(|b|b.meter_id!="meter-b");
    let req=json!({"op":"acknowledge","job_id":p.job_id,
                   "acknowledgement_id":"ack-1","expected_catalog":rev});
    assert!(revoked.authorize(7001,&req,&store).is_err(),"revoked binding admitted acknowledgement");
    assert_eq!(store.job(&p.job_id).unwrap(),job);
    assert_eq!(store.event_log(Some(&p.job_id)).unwrap(),events);
    assert_eq!(balances(&mut store,at),before);
    policy.authorize(7001,&req,&store).unwrap();
    assert_eq!(store.acknowledge(&p.job_id,"ack-1",rev,at).unwrap(),"AUTHORIZED");
}

#[test]
fn revoked_binding_after_ack_denies_mock_and_native_launch() {
    let (dir,mut store,p,policy,at,rev)=fixture();
    policy.authorize(7001,&json!({"op":"reserve","proposal":p}),&store).unwrap();
    store.reserve(&p,rev,at).unwrap();
    policy.authorize(7001,&json!({"op":"acknowledge","job_id":p.job_id,
                    "acknowledgement_id":"ack-1","expected_catalog":rev}),&store).unwrap();
    store.acknowledge(&p.job_id,"ack-1",rev,at).unwrap();
    let job=store.job(&p.job_id).unwrap();
    let events=store.event_log(Some(&p.job_id)).unwrap();
    let before=balances(&mut store,at);
    drop(store);
    let mut store=Store::open(dir.path().join("resource.sqlite")).unwrap();
    let mut revoked=policy.clone();
    revoked.bindings.retain(|b|b.meter_id!="meter-b");
    let mock=json!({"op":"launch_mock","job_id":p.job_id,"launch_id":"attempt-a"});
    let native=json!({"op":"begin_launch","job_id":p.job_id,"launch_id":"attempt-a",
                       "identity":identity(&p),"expected_catalog":rev});
    assert!(revoked.authorize(7001,&native,&store).is_err());
    assert!(revoked.authorize(7001,&mock,&store).is_err(),"revoked binding admitted mock launch");
    assert_eq!(store.job(&p.job_id).unwrap(),job);
    assert_eq!(store.event_log(Some(&p.job_id)).unwrap(),events);
    assert_eq!(balances(&mut store,at),before);
    policy.authorize(7001,&mock,&store).unwrap();
    assert_eq!(store.launch_mock(&p.job_id,"attempt-a",at+1).unwrap(),"MOCK_RUNNING");
}

#[test]
fn bound_mock_launch_rejects_wrong_attempt_without_effect() {
    let (_dir,mut store,p,policy,at,rev)=fixture();
    policy.authorize(7001,&json!({"op":"reserve","proposal":p}),&store).unwrap();
    store.reserve(&p,rev,at).unwrap();
    store.acknowledge(&p.job_id,"ack-1",rev,at).unwrap();
    let job=store.job(&p.job_id).unwrap();
    let events=store.event_log(Some(&p.job_id)).unwrap();
    let before=balances(&mut store,at);
    let denied=json!({"op":"launch_mock","job_id":p.job_id,"launch_id":"other-attempt"});
    assert!(policy.authorize(7001,&denied,&store).is_err(),"gateway accepted wrong mock attempt");
    assert!(store.launch_mock(&p.job_id,"other-attempt",at+1).is_err(),"store accepted wrong mock attempt");
    assert_eq!(store.job(&p.job_id).unwrap(),job);
    assert_eq!(store.event_log(Some(&p.job_id)).unwrap(),events);
    assert_eq!(balances(&mut store,at),before);
    assert_eq!(store.launch_mock(&p.job_id,"attempt-a",at+1).unwrap(),"MOCK_RUNNING");
}

#[test]
fn bound_mock_direct_store_rejects_wrong_attempt() {
    let (_dir,mut store,p,_policy,at,rev)=fixture();
    store.reserve(&p,rev,at).unwrap();
    store.acknowledge(&p.job_id,"ack-1",rev,at).unwrap();
    let job=store.job(&p.job_id).unwrap();
    let events=store.event_log(Some(&p.job_id)).unwrap();
    assert!(store.launch_mock(&p.job_id,"other-attempt",at+1).is_err(),"store accepted wrong mock attempt");
    assert_eq!(store.job(&p.job_id).unwrap(),job);
    assert_eq!(store.event_log(Some(&p.job_id)).unwrap(),events);
    assert_eq!(store.launch_mock(&p.job_id,"attempt-a",at+1).unwrap(),"MOCK_RUNNING");
}

#[test]
fn exact_unlaunched_cancel_releases_claims_after_revocation_and_replays(){
    let (_d,mut s,p,mut policy,at,rev)=fixture();
    s.reserve(&p,rev,at).unwrap();
    s.acknowledge(&p.job_id,"ack",rev,at).unwrap();
    s.observe_usage("incidental",Some(&p.job_id),"meter-a",5,at,"fixture").unwrap();
    let i=identity(&p);
    policy.bindings.clear();
    let request=json!({"op":"cancel_unlaunched","job_id":p.job_id,"identity":i});
    assert!(policy.authorize(7001,&request,&s).is_ok());
    let wrong=LaunchIdentity{request_fingerprint:"f".repeat(64),..i.clone()};
    assert!(policy.authorize(7001,&json!({"op":"cancel_unlaunched","job_id":p.job_id,"identity":wrong}),&s).is_err());
    assert!(s.cancel_unlaunched(&p.job_id,&wrong,at).is_err());
    assert_eq!(balances(&mut s,at),vec![60,30,900]);
    assert_eq!(s.cancel_unlaunched(&p.job_id,&i,at).unwrap(),"CLOSED");
    assert_eq!(balances(&mut s,at),vec![95,50,1000]);
    assert_eq!(s.cancel_unlaunched(&p.job_id,&i,at+1).unwrap(),"CLOSED_REPLAY");
    assert!(s.begin_launch_with_identity(&p.job_id,&i.attempt_id,Some(&i),rev,at+1).is_err());
    assert_eq!(s.event_log(Some(&p.job_id)).unwrap().iter().filter(|e|e["kind"]=="FINALIZED").count(),1);
    assert!(s.resume_view(&p.job_id).is_ok());
}

#[test]
fn exact_unlaunched_cancel_never_finalizes_granted_or_started_attempt(){
    let (_d,mut s,p,_policy,at,rev)=fixture();
    let i=identity(&p);
    s.reserve(&p,rev,at).unwrap();
    s.acknowledge(&p.job_id,"ack",rev,at).unwrap();
    s.begin_launch_with_identity(&p.job_id,&i.attempt_id,Some(&i),rev,at).unwrap();
    assert!(s.cancel_unlaunched(&p.job_id,&i,at).is_err());
    let process=ProcessIdentity{pid:42,start_token:"fixture".into()};
    s.observe_launch(&p.job_id,&i.attempt_id,&LaunchObservation::Started{process:process.clone()},at).unwrap();
    s.observe_launch_exit(&p.job_id,&i.attempt_id,&LaunchExitObservation{
        process,status:ProcessExitStatus::Code{code:0}},at).unwrap();
    assert!(s.cancel_unlaunched(&p.job_id,&i,at).is_err());
    assert_eq!(s.job(&p.job_id).unwrap()["state"],"RUNNING");
    assert_eq!(balances(&mut s,at),vec![60,30,900]);
}

#[test]
fn exact_unlaunched_cancel_requires_all_owners_and_orchestrator(){
    let (_d,mut s,p,all,at,rev)=fixture();
    s.reserve(&p,rev,at).unwrap();
    let req=json!({"op":"cancel_unlaunched","job_id":p.job_id,"identity":identity(&p)});
    assert!(all.authorize(7001,&req,&s).is_ok());
    for (role,accounts) in [
        ("orchestrator",vec!["account-a","account-b"]),
        ("viewer",vec!["account-a","account-b","account-c"]),
        ("collector",vec!["account-a","account-b","account-c"])] {
        assert!(policy(7002,role,&accounts).authorize(7002,&req,&s).is_err());
    }
    assert_eq!(s.cancel_unlaunched(&p.job_id,&identity(&p),at).unwrap(),"CLOSED");
    assert_eq!(balances(&mut s,at),vec![100,50,1000]);
}

#[test]
fn cancel_and_grant_race_has_one_winner(){
    use std::sync::{Arc,Barrier};
    let (dir,mut s,p,_policy,at,rev)=fixture();
    let path=dir.path().join("resource.sqlite");
    s.reserve(&p,rev,at).unwrap();
    s.acknowledge(&p.job_id,"ack",rev,at).unwrap();
    let barrier=Arc::new(Barrier::new(2));
    let b=barrier.clone();let p2=p.clone();let path2=path.clone();
    let t=std::thread::spawn(move||{
        let mut s=Store::open(path2).unwrap();let i=identity(&p2);
        b.wait();s.cancel_unlaunched(&p2.job_id,&i,at).is_ok()
    });
    let i=identity(&p);barrier.wait();
    let granted=s.begin_launch_with_identity(&p.job_id,&i.attempt_id,Some(&i),rev,at).is_ok();
    let cancelled=t.join().unwrap();
    assert_ne!(granted,cancelled);
    if granted {
        assert_eq!(s.job(&p.job_id).unwrap()["state"],"LAUNCHING");
        assert_eq!(balances(&mut s,at),vec![60,30,900]);
    } else {
        assert_eq!(s.job(&p.job_id).unwrap()["state"],"CLOSED");
        assert_eq!(balances(&mut s,at),vec![100,50,1000]);
    }
}

#[test]
fn lost_permit_can_close_only_the_exact_granted_invocation(){
    let (_d,mut s,p,_policy,at,rev)=fixture();
    let i=identity(&p);
    s.reserve(&p,rev,at).unwrap();
    s.acknowledge(&p.job_id,"ack",rev,at).unwrap();
    let nonce="a".repeat(32);let other="b".repeat(32);
    assert!(s.begin_launch_with_invocation(&p.job_id,&i.attempt_id,Some(&i),Some("malformed"),rev,at).is_err());
    assert!(matches!(s.begin_launch_with_invocation(&p.job_id,&i.attempt_id,Some(&i),Some(&nonce),rev,at).unwrap(),
        BeginLaunchResult::DispatchGranted(_)));
    for n in [&nonce,&other]{
        assert!(matches!(s.begin_launch_with_invocation(&p.job_id,&i.attempt_id,Some(&i),Some(n),rev,at).unwrap(),
            BeginLaunchResult::PendingObservation{..}));
    }
    let false_proof=LaunchObservation::PermitNotDelivered{invocation_id:other,detail:"fixture".into()};
    assert!(s.observe_launch(&p.job_id,&i.attempt_id,&false_proof,at).is_err());
    assert_eq!(balances(&mut s,at),vec![60,30,900]);
    let proof=LaunchObservation::PermitNotDelivered{invocation_id:nonce,detail:"fixture".into()};
    assert!(s.observe_launch(&p.job_id,&i.attempt_id,&proof,at).is_ok());
    assert_eq!(balances(&mut s,at),vec![100,50,1000]);
    assert_eq!(s.job(&p.job_id).unwrap()["state"],"CLOSED");
    assert!(s.observe_launch(&p.job_id,&i.attempt_id,&proof,at).is_ok());
    assert!(s.resume_view(&p.job_id).is_ok());
}

#[test]
fn lost_permit_proof_cannot_release_legacy_grant(){
    let (_d,mut s,p,_policy,at,rev)=fixture();
    let i=identity(&p);
    s.reserve(&p,rev,at).unwrap();s.acknowledge(&p.job_id,"ack",rev,at).unwrap();
    s.begin_launch_with_identity(&p.job_id,&i.attempt_id,Some(&i),rev,at).unwrap();
    let proof=LaunchObservation::PermitNotDelivered{invocation_id:"a".repeat(32),detail:"fixture".into()};
    assert!(s.observe_launch(&p.job_id,&i.attempt_id,&proof,at).is_err());
    assert_eq!(balances(&mut s,at),vec![60,30,900]);
}
