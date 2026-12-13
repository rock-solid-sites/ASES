//! Non-authorizing, evidence-backed role suitability and allowance evaluation.
//! An eligible route evaluation never creates a reservation or dispatch permit.
use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum TaskRole { Builder, Coordinator, Reviewer, Auditor, Fallback }

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum DataClass { Public, Synthetic, Internal, Confidential }

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum FundingKind { Included, Free, Paid, Unknown }

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Entitlement { Active, Expired, Unknown }

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case", tag = "state", content = "family")]
pub enum FamilyIdentity { Known(String), Ambiguous }

/// A claimable fact. `value` is usable only with a nonblank provenance source
/// and a half-open fresh observation interval `[observed_at, observed_at+ttl)`.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Evidence<T> {
    pub value: Option<T>,
    pub source: Option<String>,
    pub observed_at: Option<i64>,
    pub ttl_seconds: Option<i64>,
}
impl<T> Evidence<T> {
    fn valid_until(&self) -> Option<i64> {
        let observed = self.observed_at?;
        let ttl = self.ttl_seconds?;
        if ttl <= 0 { return None; }
        observed.checked_add(ttl)
    }
    fn is_current(&self, at: i64) -> bool {
        self.value.is_some() && self.source.as_deref().is_some_and(|s|!s.trim().is_empty()) &&
            self.observed_at.is_some_and(|observed|observed <= at) &&
            self.valid_until().is_some_and(|until|at < until)
    }
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct RouteIdentity {
    pub provider_id: String,
    /// Account or stable egress identity; an unbound anonymous route is unknown.
    pub account_or_egress_id: String,
    pub route_id: String,
    pub model_id: String,
    pub effort: String,
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case", tag = "kind")]
pub enum AllowanceMeasurement {
    PercentageOnly { remaining_percent: Option<u8> },
    ExactUnits { remaining: Option<u64>, unit: Option<String>, atomic_reservation_supported: Option<bool> },
    Unknown { reason: String },
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct AllowanceEvidence {
    pub measurement: Evidence<AllowanceMeasurement>,
    pub resets_at: Option<i64>,
    pub expires_at: Option<i64>,
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct QualifiedRouteEvidence {
    pub identity: RouteIdentity,
    pub qualified: Evidence<bool>,
    pub family: Evidence<FamilyIdentity>,
    pub funding: Evidence<FundingKind>,
    pub entitlement: Evidence<Entitlement>,
    pub allowed_data: Evidence<Vec<DataClass>>,
    pub capabilities: Evidence<Vec<String>>,
    pub allowance: AllowanceEvidence,
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct ResourceClaimRequest {
    pub amount: u64,
    pub unit: String,
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct TaskRoleRequirements {
    pub project_id: String,
    pub role: TaskRole,
    pub expected_identity: RouteIdentity,
    pub data_class: DataClass,
    #[serde(default)]
    pub required_capabilities: Vec<String>,
    #[serde(default)]
    pub independent_family_required: bool,
    pub reference_family: Option<String>,
    #[serde(default)]
    pub fallback_declared: bool,
    pub claim: Option<ResourceClaimRequest>,
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct RouteEvaluationRequest {
    pub requirements: TaskRoleRequirements,
    pub route: QualifiedRouteEvidence,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum EvaluationState { Eligible, Rejected, Unknown }

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Reservability { CandidateAvailable, Unreservable, Unknown }

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct RouteEvaluationResult {
    pub identity: RouteIdentity,
    pub role_suitability: EvaluationState,
    pub reservability: Reservability,
    pub reasons: Vec<String>,
    pub evidence_sources: Vec<String>,
    pub evidence_valid_until: Option<i64>,
    pub allowance_resets_at: Option<i64>,
    pub allowance_expires_at: Option<i64>,
    pub evaluated_at: i64,
    /// Evaluation has no admission, reservation, or dispatch authority.
    pub allocation_authorized: bool,
    pub reservation_created: bool,
    pub dispatch_authorized: bool,
}

fn identity_complete(i: &RouteIdentity) -> bool {
    [&i.provider_id, &i.account_or_egress_id, &i.route_id, &i.model_id, &i.effort]
        .into_iter().all(|v|!v.trim().is_empty())
}
fn current_value<'a,T>(e:&'a Evidence<T>,at:i64,unknown:&mut Vec<String>,name:&str)->Option<&'a T>{
    if e.is_current(at) { e.value.as_ref() }
    else { unknown.push(format!("{name} evidence is missing, future-dated, stale, or lacks provenance")); None }
}
fn record_evidence<T>(e:&Evidence<T>,at:i64,sources:&mut BTreeSet<String>,valid_until:&mut Vec<i64>){
    if let Some(source)=e.source.as_deref().filter(|s|!s.trim().is_empty()) {sources.insert(source.to_string());}
    if e.is_current(at) {if let Some(until)=e.valid_until(){valid_until.push(until);}}
}
fn required_capabilities(role:TaskRole,extra:&[String])->BTreeSet<String>{
    let mut required:BTreeSet<String>=match role {
        TaskRole::Builder=>["write_environment","test_environment"].into_iter().map(str::to_string).collect(),
        TaskRole::Coordinator=>["scoped_handoff","observation"].into_iter().map(str::to_string).collect(),
        TaskRole::Reviewer|TaskRole::Auditor=>["read_only_context"].into_iter().map(str::to_string).collect(),
        TaskRole::Fallback=>["fallback_compatible"].into_iter().map(str::to_string).collect(),
    };
    required.extend(extra.iter().filter(|v|!v.trim().is_empty()).cloned());
    required
}

fn evaluate_reservability(req:&TaskRoleRequirements,allowance:&AllowanceEvidence,at:i64,reasons:&mut Vec<String>)->Reservability{
    let evidence=&allowance.measurement;
    if !evidence.is_current(at) {
        if let Some(AllowanceMeasurement::Unknown{reason})=evidence.value.as_ref() {
            reasons.push(format!("allowance is unknown: {reason}"));
        }
        reasons.push("allowance evidence is missing, future-dated, stale, or lacks provenance".into());
        return Reservability::Unknown;
    }
    if allowance.resets_at.is_none() && allowance.expires_at.is_none() {
        reasons.push("allowance reset and expiry are both unknown".into());
        return Reservability::Unknown;
    }
    if allowance.resets_at.is_some_and(|t|t<=at) {
        reasons.push("allowance reset boundary has passed; refresh required".into());
        return Reservability::Unknown;
    }
    if allowance.expires_at.is_some_and(|t|t<=at) {
        reasons.push("allowance has expired".into());
        return Reservability::Unknown;
    }
    match evidence.value.as_ref().expect("current evidence has a value") {
        AllowanceMeasurement::Unknown{reason}=>{
            reasons.push(format!("allowance is unknown: {reason}"));
            Reservability::Unknown
        }
        AllowanceMeasurement::PercentageOnly{remaining_percent}=>{
            if remaining_percent.is_none_or(|p|p>100) {
                reasons.push("percentage-only allowance observation is absent or invalid".into());
                Reservability::Unknown
            } else {
                reasons.push("percentage-only allowance has no exact claim-unit mapping".into());
                Reservability::Unreservable
            }
        }
        AllowanceMeasurement::ExactUnits{remaining,unit,atomic_reservation_supported}=>{
            let (Some(remaining),Some(unit),Some(atomic))=(remaining,unit,atomic_reservation_supported) else {
                reasons.push("exact allowance units or atomic reservation support are unknown".into());
                return Reservability::Unknown;
            };
            let Some(claim)=req.claim.as_ref() else {
                reasons.push("requested claim amount and unit are unknown".into());
                return Reservability::Unknown;
            };
            if claim.unit!=*unit {
                reasons.push("requested claim unit does not match the observed allowance unit".into());
                return Reservability::Unreservable;
            }
            if !atomic {
                reasons.push("provider does not expose an atomic reservation boundary".into());
                return Reservability::Unreservable;
            }
            if *remaining<claim.amount {
                reasons.push("fresh exact allowance is below the requested claim".into());
                return Reservability::Unreservable;
            }
            reasons.push("fresh exact allowance can be submitted to the existing reservation path; no reservation was made".into());
            Reservability::CandidateAvailable
        }
    }
}

/// Evaluate role suitability independently from the resource reservation.
/// Callers must still reserve through the existing Store transaction and the
/// launcher must enforce the returned exact identity. This function performs
/// no I/O and never treats percentages or stale evidence as capacity.
pub fn evaluate_route(req:&RouteEvaluationRequest,at:i64)->RouteEvaluationResult{
    let mut rejected=Vec::new();
    let mut unknown=Vec::new();
    let mut sources=BTreeSet::new();
    let mut valid_until=Vec::new();
    record_evidence(&req.route.qualified,at,&mut sources,&mut valid_until);
    record_evidence(&req.route.family,at,&mut sources,&mut valid_until);
    record_evidence(&req.route.funding,at,&mut sources,&mut valid_until);
    record_evidence(&req.route.entitlement,at,&mut sources,&mut valid_until);
    record_evidence(&req.route.allowed_data,at,&mut sources,&mut valid_until);
    record_evidence(&req.route.capabilities,at,&mut sources,&mut valid_until);
    record_evidence(&req.route.allowance.measurement,at,&mut sources,&mut valid_until);
    if !identity_complete(&req.route.identity)||!identity_complete(&req.requirements.expected_identity){
        unknown.push("exact provider/account-or-egress/route/model/effort identity is incomplete".into());
    } else if req.route.identity!=req.requirements.expected_identity {
        rejected.push("qualified route identity does not match the coordinator's exact requested identity".into());
    }
    if req.requirements.project_id.trim().is_empty(){unknown.push("project scope is unknown".into());}
    match current_value(&req.route.qualified,at,&mut unknown,"qualification"){
        Some(true)=>(),Some(false)=>rejected.push("route is not qualified".into()),None=>(),
    }
    match current_value(&req.route.family,at,&mut unknown,"model family"){
        Some(FamilyIdentity::Known(name)) if name.trim().is_empty()=>unknown.push("model family identity is empty".into()),
        Some(FamilyIdentity::Known(name))=>{
            let require_independence=req.requirements.independent_family_required||req.requirements.role==TaskRole::Auditor;
            if require_independence {
                match req.requirements.reference_family.as_deref().filter(|v|!v.trim().is_empty()) {
                    Some(reference) if reference.eq_ignore_ascii_case(name)=>rejected.push("same-family route is ineligible for this independent review/audit role".into()),
                    Some(_)=>(),
                    None=>unknown.push("reference model family for independence is unknown".into()),
                }
            }
        }
        Some(FamilyIdentity::Ambiguous)=>unknown.push("model family is ambiguous".into()),
        None=>(),
    }
    match current_value(&req.route.funding,at,&mut unknown,"funding"){
        Some(FundingKind::Included|FundingKind::Free)=>(),
        Some(FundingKind::Paid)=>rejected.push("paid route or paid overflow is outside this evaluation policy".into()),
        Some(FundingKind::Unknown)=>unknown.push("funding classification is unknown".into()),
        None=>(),
    }
    match current_value(&req.route.entitlement,at,&mut unknown,"entitlement"){
        Some(Entitlement::Active)=>(),
        Some(Entitlement::Expired)=>rejected.push("route entitlement is expired".into()),
        Some(Entitlement::Unknown)=>unknown.push("route entitlement is unknown".into()),
        None=>(),
    }
    match current_value(&req.route.allowed_data,at,&mut unknown,"provider data policy"){
        Some(allowed) if allowed.contains(&req.requirements.data_class)=>(),
        Some(_)=>rejected.push("provider data policy does not allow this task's data class".into()),
        None=>(),
    }
    let required=required_capabilities(req.requirements.role,&req.requirements.required_capabilities);
    match current_value(&req.route.capabilities,at,&mut unknown,"role capability"){
        Some(available)=>{
            let available:BTreeSet<_>=available.iter().cloned().collect();
            for capability in required.difference(&available){rejected.push(format!("required role capability is unsupported: {capability}"));}
        }
        None=>(),
    }
    if req.requirements.role==TaskRole::Fallback && !req.requirements.fallback_declared {
        rejected.push("fallback was not explicitly declared for this task".into());
    }
    let role_suitability=if !rejected.is_empty(){EvaluationState::Rejected}
        else if !unknown.is_empty(){EvaluationState::Unknown}
        else {EvaluationState::Eligible};
    // Keep every failed check visible: a rejection does not erase unrelated unknowns.
    let mut reasons=rejected;
    reasons.extend(unknown);
    let reservability=evaluate_reservability(&req.requirements,&req.route.allowance,at,&mut reasons);
    if reasons.is_empty(){reasons.push("current route and role evidence satisfies the requested evaluation".into());}
    RouteEvaluationResult{
        identity:req.route.identity.clone(),role_suitability,reservability,reasons,
        evidence_sources:sources.into_iter().collect(),
        evidence_valid_until:valid_until.into_iter().min(),
        allowance_resets_at:req.route.allowance.resets_at,
        allowance_expires_at:req.route.allowance.expires_at,
        evaluated_at:at,allocation_authorized:false,reservation_created:false,dispatch_authorized:false,
    }
}
