use ases_resource_control::{now, route_evaluation::*, Store};
use ases_resource_control::access::{Grant, Policy};
use serde_json::json;
use std::process::Command;

const AT: i64 = 10_000;

fn evidence_at<T>(value: T, at: i64) -> Evidence<T> {
    Evidence { value: Some(value), source: Some("synthetic-qualified-observation".into()),
        observed_at: Some(at - 10), ttl_seconds: Some(100) }
}
fn evidence<T>(value: T) -> Evidence<T> { evidence_at(value, AT) }
fn identity() -> RouteIdentity {
    RouteIdentity { provider_id: "provider-x".into(), account_or_egress_id: "acct-a".into(),
        route_id: "included-route".into(), model_id: "model-x".into(), effort: "standard".into() }
}
fn request_at(role: TaskRole, at: i64) -> RouteEvaluationRequest {
    let id = identity();
    RouteEvaluationRequest {
        requirements: TaskRoleRequirements { project_id: "project-a".into(), role,
            expected_identity: id.clone(), data_class: DataClass::Synthetic,
            required_capabilities: vec![], independent_family_required: false,
            reference_family: None, fallback_declared: false, claim: None },
        route: QualifiedRouteEvidence { identity: id, qualified: evidence_at(true, at),
            family: evidence_at(FamilyIdentity::Known("family-a".into()), at),
            funding: evidence_at(FundingKind::Included, at), entitlement: evidence_at(Entitlement::Active, at),
            allowed_data: evidence_at(vec![DataClass::Synthetic], at),
            capabilities: evidence_at(vec!["write_environment".into(), "test_environment".into(),
                "scoped_handoff".into(), "observation".into(), "read_only_context".into(),
                "fallback_compatible".into()], at),
            allowance: AllowanceEvidence { measurement: evidence_at(AllowanceMeasurement::PercentageOnly {
                remaining_percent: Some(42) }, at), resets_at: Some(at + 100), expires_at: Some(at + 200) } },
    }
}
fn request(role: TaskRole) -> RouteEvaluationRequest { request_at(role, AT) }

#[test]
fn qualified_included_builder_route_is_eligible_but_percentage_allowance_is_unreservable() {
    let result = evaluate_route(&request(TaskRole::Builder), AT);
    assert_eq!(result.role_suitability, EvaluationState::Eligible);
    assert_eq!(result.reservability, Reservability::Unreservable);
    assert!(result.reasons.iter().any(|r| r.contains("percentage-only allowance")));
    assert_eq!(result.evidence_valid_until, Some(AT + 90));
    assert_eq!(result.allowance_resets_at, Some(AT + 100));
    assert_eq!(result.allowance_expires_at, Some(AT + 200));
    assert!(!result.allocation_authorized && !result.reservation_created && !result.dispatch_authorized);
}

#[test]
fn coordinator_capabilities_and_exact_identity_are_checked_separately() {
    let mut req = request(TaskRole::Coordinator);
    let result = evaluate_route(&req, AT);
    assert_eq!(result.role_suitability, EvaluationState::Eligible);
    assert_eq!(result.reservability, Reservability::Unreservable);

    req.route.identity.model_id = "other-model".into();
    let mismatched = evaluate_route(&req, AT);
    assert_eq!(mismatched.role_suitability, EvaluationState::Rejected);
    assert!(mismatched.reasons.iter().any(|r| r.contains("exact requested identity")));
}

#[test]
fn stale_missing_and_future_evidence_remains_unknown() {
    let mut req = request(TaskRole::Builder);
    req.route.qualified.observed_at = Some(AT - 200);
    req.route.qualified.ttl_seconds = Some(100);
    let stale = evaluate_route(&req, AT);
    assert_eq!(stale.role_suitability, EvaluationState::Unknown);
    assert_eq!(stale.reasons.iter().filter(|r| r.contains("qualification evidence")).count(), 1);

    req.route.qualified = evidence(true);
    req.route.entitlement.value = None;
    let missing = evaluate_route(&req, AT);
    assert_eq!(missing.role_suitability, EvaluationState::Unknown);

    req.route.entitlement = evidence(Entitlement::Active);
    req.route.allowance.measurement.observed_at = Some(AT + 1);
    let future = evaluate_route(&req, AT);
    assert_eq!(future.role_suitability, EvaluationState::Eligible);
    assert_eq!(future.reservability, Reservability::Unknown);
}

#[test]
fn auditor_family_independence_and_ambiguous_family_are_explicit() {
    let mut req = request(TaskRole::Auditor);
    req.requirements.independent_family_required = true;
    req.requirements.reference_family = Some("FAMILY-A".into());
    let same_family = evaluate_route(&req, AT);
    assert_eq!(same_family.role_suitability, EvaluationState::Rejected);

    req.route.family = evidence(FamilyIdentity::Ambiguous);
    let ambiguous = evaluate_route(&req, AT);
    assert_eq!(ambiguous.role_suitability, EvaluationState::Unknown);
    assert!(ambiguous.reasons.iter().any(|r| r.contains("ambiguous")));
}

#[test]
fn paid_unassured_data_and_undeclared_fallback_are_rejected() {
    let mut req = request(TaskRole::Builder);
    req.route.funding = evidence(FundingKind::Paid);
    assert_eq!(evaluate_route(&req, AT).role_suitability, EvaluationState::Rejected);

    req = request(TaskRole::Builder);
    req.requirements.data_class = DataClass::Confidential;
    assert_eq!(evaluate_route(&req, AT).role_suitability, EvaluationState::Rejected);

    req = request(TaskRole::Fallback);
    assert_eq!(evaluate_route(&req, AT).role_suitability, EvaluationState::Rejected);
    req.requirements.fallback_declared = true;
    assert_eq!(evaluate_route(&req, AT).role_suitability, EvaluationState::Eligible);
}

#[test]
fn exact_allowance_can_be_a_candidate_without_creating_admission_authority() {
    let mut req = request(TaskRole::Builder);
    req.requirements.claim = Some(ResourceClaimRequest { amount: 20, unit: "units".into() });
    req.route.allowance.measurement = evidence(AllowanceMeasurement::ExactUnits {
        remaining: Some(30), unit: Some("units".into()), atomic_reservation_supported: Some(true) });
    let result = evaluate_route(&req, AT);
    assert_eq!(result.role_suitability, EvaluationState::Eligible);
    assert_eq!(result.reservability, Reservability::CandidateAvailable);
    assert!(!result.allocation_authorized && !result.reservation_created && !result.dispatch_authorized);
}

#[test]
fn rejected_and_unknown_reasons_are_both_preserved() {
    let mut req = request(TaskRole::Builder);
    req.route.funding = evidence(FundingKind::Paid);
    req.route.entitlement.value = None;

    let result = evaluate_route(&req, AT);
    assert_eq!(result.role_suitability, EvaluationState::Rejected);
    assert!(result.reasons.iter().any(|r| r.contains("paid route")));
    assert!(result.reasons.iter().any(|r| r.contains("entitlement evidence")));
    assert!(result.reasons.iter().any(|r| r.contains("percentage-only allowance")));
}

#[test]
fn fallback_independence_requirement_rejects_same_family_routes() {
    let mut req = request(TaskRole::Fallback);
    req.requirements.fallback_declared = true;
    req.requirements.independent_family_required = true;
    req.requirements.reference_family = Some("FAMILY-A".into());

    let same_family = evaluate_route(&req, AT);
    assert_eq!(same_family.role_suitability, EvaluationState::Rejected);
    assert!(same_family.reasons.iter().any(|r| r.contains("same-family route")));

    req.requirements.reference_family = Some("family-b".into());
    let independent = evaluate_route(&req, AT);
    assert_eq!(independent.role_suitability, EvaluationState::Eligible);
}

#[test]
fn allowance_negative_boundaries_do_not_reject_role_suitability() {
    fn assert_case(req: &RouteEvaluationRequest, expected: Reservability, reason: &str) {
        let result = evaluate_route(req, AT);
        assert_eq!(result.role_suitability, EvaluationState::Eligible);
        assert_eq!(result.reservability, expected, "{:?}", result.reasons);
        assert!(result.reasons.iter().any(|r| r.contains(reason)), "{:?}", result.reasons);
        assert!(!result.allocation_authorized);
        assert!(!result.reservation_created);
        assert!(!result.dispatch_authorized);
    }

    let mut req = request(TaskRole::Builder);
    req.requirements.claim = Some(ResourceClaimRequest { amount: 10, unit: "units".into() });

    req.route.allowance.resets_at = Some(AT);
    assert_case(&req, Reservability::Unknown, "reset boundary has passed");

    req.route.allowance.resets_at = Some(AT + 100);
    req.route.allowance.expires_at = Some(AT);
    assert_case(&req, Reservability::Unknown, "allowance has expired");

    req.route.allowance.expires_at = Some(AT + 200);
    req.route.allowance.measurement = evidence(AllowanceMeasurement::PercentageOnly {
        remaining_percent: Some(101),
    });
    assert_case(&req, Reservability::Unknown, "percentage-only allowance observation is absent or invalid");

    req.route.allowance.measurement = evidence(AllowanceMeasurement::ExactUnits {
        remaining: None,
        unit: Some("units".into()),
        atomic_reservation_supported: Some(true),
    });
    assert_case(&req, Reservability::Unknown, "exact allowance units or atomic reservation support are unknown");

    req.route.allowance.measurement = evidence(AllowanceMeasurement::ExactUnits {
        remaining: Some(10),
        unit: None,
        atomic_reservation_supported: Some(true),
    });
    assert_case(&req, Reservability::Unknown, "exact allowance units or atomic reservation support are unknown");

    req.route.allowance.measurement = evidence(AllowanceMeasurement::ExactUnits {
        remaining: Some(10),
        unit: Some("units".into()),
        atomic_reservation_supported: None,
    });
    assert_case(&req, Reservability::Unknown, "exact allowance units or atomic reservation support are unknown");

    req.route.allowance.measurement = evidence(AllowanceMeasurement::ExactUnits {
        remaining: Some(10),
        unit: Some("tokens".into()),
        atomic_reservation_supported: Some(true),
    });
    assert_case(&req, Reservability::Unreservable, "does not match the observed allowance unit");

    req.route.allowance.measurement = evidence(AllowanceMeasurement::ExactUnits {
        remaining: Some(10),
        unit: Some("units".into()),
        atomic_reservation_supported: Some(false),
    });
    assert_case(&req, Reservability::Unreservable, "does not expose an atomic reservation boundary");

    req.route.allowance.measurement = evidence(AllowanceMeasurement::ExactUnits {
        remaining: Some(9),
        unit: Some("units".into()),
        atomic_reservation_supported: Some(true),
    });
    assert_case(&req, Reservability::Unreservable, "below the requested claim");

    req.route.allowance.measurement = evidence(AllowanceMeasurement::ExactUnits {
        remaining: Some(10),
        unit: Some("units".into()),
        atomic_reservation_supported: Some(true),
    });
    assert_case(&req, Reservability::CandidateAvailable, "no reservation was made");
}

#[test]
fn actual_codex_included_route_facts_stay_unknown_without_fresh_selector_or_allowance() {
    let identity = RouteIdentity {
        provider_id: "openai".into(),
        account_or_egress_id: "existing-codex-chatgpt".into(),
        route_id: "luna".into(),
        model_id: String::new(),
        effort: String::new(),
    };
    fn unevidenced<T>(value: Option<T>) -> Evidence<T> {
        Evidence {
            value,
            source: Some("existing operator execution policy".into()),
            observed_at: None,
            ttl_seconds: None,
        }
    }
    let req = RouteEvaluationRequest {
        requirements: TaskRoleRequirements {
            project_id: "project-a".into(),
            role: TaskRole::Builder,
            expected_identity: identity.clone(),
            data_class: DataClass::Synthetic,
            required_capabilities: vec![],
            independent_family_required: false,
            reference_family: None,
            fallback_declared: false,
            claim: None,
        },
        route: QualifiedRouteEvidence {
            identity,
            qualified: unevidenced(Some(true)),
            family: unevidenced(None),
            funding: unevidenced(Some(FundingKind::Included)),
            entitlement: unevidenced(None),
            allowed_data: unevidenced(None),
            capabilities: unevidenced(None),
            allowance: AllowanceEvidence {
                measurement: Evidence {
                    value: Some(AllowanceMeasurement::Unknown {
                        reason: "current allowance not observed".into(),
                    }),
                    source: Some("existing operator execution policy".into()),
                    observed_at: None,
                    ttl_seconds: None,
                },
                resets_at: None,
                expires_at: None,
            },
        },
    };

    let result = evaluate_route(&req, AT);
    assert_eq!(result.identity.route_id, "luna");
    assert_eq!(result.role_suitability, EvaluationState::Unknown);
    assert_eq!(result.reservability, Reservability::Unknown);
    assert!(result.reasons.iter().any(|r| r.contains("exact provider/account-or-egress/route/model/effort identity is incomplete")));
    assert!(result.reasons.iter().any(|r| r.contains("funding evidence is missing")));
    assert!(result.reasons.iter().any(|r| r.contains("current allowance not observed")));
    assert!(!result.allocation_authorized);
    assert!(!result.reservation_created);
    assert!(!result.dispatch_authorized);
}

#[test]
fn controller_exposes_read_only_evaluation_and_gateway_scope_limits_it_to_orchestrators() {
    let dir = tempfile::tempdir().unwrap();
    let db = dir.path().join("solver.sqlite");
    let _store = Store::open(&db).unwrap();
    let at = now();
    let mut req = request_at(TaskRole::Builder, at);
    let input = json!({"op":"evaluate_route","request":req});
    let output = Command::new(env!("CARGO_BIN_EXE_ases-resource-control"))
        .arg(&db).arg("request").arg(input.to_string()).output().unwrap();
    assert!(output.status.success(), "{}", String::from_utf8_lossy(&output.stderr));
    let reply: serde_json::Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(reply["ok"], true);
    assert_eq!(reply["result"]["role_suitability"], "eligible");
    assert_eq!(reply["result"]["reservability"], "unreservable");
    assert_eq!(reply["result"]["reservation_created"], false);

    let policy = |role: &str| Policy { administrators: vec![], bindings: vec![], callers: vec![Grant {
        uid: 55, role: role.into(), accounts: vec!["acct-a".into()], egresses: vec![], projects: vec!["project-a".into()] }] };
    let viewer = policy("viewer");
    let collector = policy("collector");
    let orchestrator = policy("orchestrator");
    let store = Store::open(&db).unwrap();
    let request_message = json!({"op":"evaluate_route","request":request_at(TaskRole::Builder, at)});
    assert!(orchestrator.authorize(55, &request_message, &store).is_ok());
    assert!(viewer.authorize(55, &request_message, &store).is_err());
    assert!(collector.authorize(55, &request_message, &store).is_err());

    req = request_at(TaskRole::Builder, at);
    req.requirements.project_id = "project-other".into();
    let wrong_project = json!({"op":"evaluate_route","request":req});
    assert!(orchestrator.authorize(55, &wrong_project, &store).is_err());
}

/// Optional cross-repository replay. Only the exact PJS shadow input is accepted.
#[test]
fn falsework_shadow_occurrence() {
    use sha2::{Digest, Sha256};
    let Ok(raw) = std::env::var("FW_SHADOW_INPUT") else { return };
    let pin = format!("{:x}", Sha256::digest(format!("{raw}\n")));
    assert_eq!(pin, "8e4262de215052ca217c57433811cb9e4e053d12649f0d0cb30aae2609d8ea96");
    let run: serde_json::Value = serde_json::from_str(&raw).unwrap();
    let at = run["Slot"].as_i64().unwrap();
    let mut req = request_at(TaskRole::Builder, at);
    req.requirements.project_id = format!("falsework-shadow/{pin}");
    let result = evaluate_route(&req, at);
    assert_eq!(result.reservability, Reservability::Unreservable);
    assert!(!result.dispatch_authorized && !result.reservation_created && !result.allocation_authorized);
    println!("FW_ASSESSMENT={}", json!({"occurrence_sha256":pin, "role":"builder",
        "mode":"fixture", "result":result}));
}
