//! Least-privilege rules for a local Unix-socket gateway.
//! Caller identity must come from OS peer credentials, never the request JSON.
use crate::{Error, LaunchIdentity, Proposal, Result, Store, UsageReceipt};
use crate::route_evaluation::RouteEvaluationRequest;
use serde::{Deserialize, Serialize};
use serde_json::Value;

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Grant {
    pub uid:u32,
    pub role:String,
    #[serde(default)]
    pub accounts:Vec<String>,
    /// Explicit egress identities. Account IDs are never inferred from egress aliases.
    #[serde(default)]
    pub egresses:Vec<String>,
    pub projects:Vec<String>,
}
/// A trusted, operator supplied meter-to-route/funding binding. Callers may
/// choose an attempt identity, but never supply or override this binding.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct RouteBinding {
    pub attempt_id:String,
    pub meter_id:String,
    pub owner:String,
    pub payer_ref:String,
    pub provider:String,
    pub product:String,
    pub period:String,
    pub unit:String,
    pub route_id:String,
    pub funding_kind:String,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Policy {
    pub administrators:Vec<u32>,
    pub callers:Vec<Grant>,
    #[serde(default)]
    pub bindings:Vec<RouteBinding>,
}
impl Policy {
    pub fn grant(&self,uid:u32)->Result<Grant>{
        if self.administrators.contains(&uid) {
            return Ok(Grant{uid,role:"admin".into(),accounts:vec![],egresses:vec![],projects:vec![]});
        }
        let grants:Vec<_>=self.callers.iter().filter(|g|g.uid==uid).collect();
        if grants.len()!=1 {return Err(Error::Invalid("caller UID not uniquely authorized".into()));}
        let g=grants[0];
        if !["orchestrator","collector","viewer"].contains(&g.role.as_str()) {
            return Err(Error::Invalid("unknown gateway role".into()));
        }
        Ok(g.clone())
    }
    pub fn authorize(&self,uid:u32,request:&Value,store:&Store)->Result<Grant>{
        let grant=self.grant(uid)?;
        if grant.role=="admin" {return Ok(grant);}
        let op=request.get("op").and_then(Value::as_str)
            .ok_or_else(||Error::Invalid("request missing op".into()))?;
        let allowed = match grant.role.as_str() {
            "orchestrator" => ["snapshot","quote","reserve","acknowledge",
               "begin_launch","launch_mock","cancel_unlaunched","job","events","timeline","catalog_states","catalog_models","evaluate_route"].contains(&op),
            "collector" => ["snapshot","job","events","timeline","observe_usage",
               "observe_lifecycle","observe_launch","observe_launch_exit","observe_receipt","provider_report","finalize","reconcile"].contains(&op),
            "viewer" => ["snapshot","job","events","timeline",
               "catalog_states","catalog_models"].contains(&op),
            _ => false,
        };
        if !allowed {return Err(Error::Invalid("operation prohibited for caller role".into()));}
        match op {
            "evaluate_route" => {
                let raw=request.get("request").ok_or_else(||Error::Invalid("route evaluation request required".into()))?;
                let evaluation:RouteEvaluationRequest=serde_json::from_value(raw.clone())?;
                if evaluation.requirements.project_id.trim().is_empty() ||
                   !grant.projects.contains(&evaluation.requirements.project_id) {
                    return Err(Error::Invalid("route evaluation outside caller project scope".into()));
                }
                let in_scope=|id:&str|!id.is_empty() &&
                    (grant.accounts.iter().any(|account|account==id) ||
                     grant.egresses.iter().any(|egress|egress==id));
                let route_resource=evaluation.route.identity.account_or_egress_id.trim();
                let requested_resource=evaluation.requirements.expected_identity.account_or_egress_id.trim();
                if !in_scope(route_resource) || !in_scope(requested_resource) {
                    return Err(Error::Invalid("route account/egress outside caller scope".into()));
                }
            }
            "quote"|"reserve" => {
                let raw=request.get("proposal").ok_or_else(||Error::Invalid("missing proposal".into()))?;
                let p:Proposal=serde_json::from_value(raw.clone())?;
                self.authorize_proposal_scope(&grant,&p,store,true)?;
                self.validate_route_bindings(&p,store)?;
            }
            "begin_launch" => {
                let job=request.get("job_id").and_then(Value::as_str).unwrap_or("");
                let p=self.job_proposal(store,job)?;
                self.authorize_proposal_scope(&grant,&p,store,true)?;
                let supplied:Option<LaunchIdentity>=request.get("identity").filter(|v|!v.is_null())
                    .cloned().map(serde_json::from_value).transpose()?;
                if p.launch_identity()!=supplied || supplied.as_ref().is_some_and(|i|request["launch_id"].as_str()!=Some(i.attempt_id.as_str())) {
                    return Err(Error::Invalid("launch identity outside reserved attempt".into()));
                }
                self.validate_route_bindings(&p,store)?;
            }
            "cancel_unlaunched" => {
                let job=request.get("job_id").and_then(Value::as_str)
                    .ok_or_else(||Error::Invalid("job scope required".into()))?;
                let p=self.job_proposal(store,job)?;
                self.authorize_proposal_scope(&grant,&p,store,true)?;
                let supplied:LaunchIdentity=serde_json::from_value(request.get("identity").cloned()
                    .ok_or_else(||Error::Invalid("cancellation identity required".into()))?)?;
                if p.launch_identity().as_ref()!=Some(&supplied) {
                    return Err(Error::Invalid("cancellation identity outside reserved attempt".into()));
                }
            }
            "acknowledge"|"launch_mock" => {
                let job=request.get("job_id").and_then(Value::as_str)
                    .ok_or_else(||Error::Invalid("job scope required".into()))?;
                let p=self.job_proposal(store,job)?;
                self.authorize_proposal_scope(&grant,&p,store,true)?;
                self.validate_route_bindings(&p,store)?;
                if op=="launch_mock" && p.launch_identity().as_ref().is_some_and(|i|
                    request["launch_id"].as_str()!=Some(i.attempt_id.as_str())) {
                    return Err(Error::Invalid("mock launch identity outside reserved attempt".into()));
                }
            }
            "job"|"events"|"timeline"|"finalize"|"observe_lifecycle" => {
                let job=request.get("job_id").and_then(Value::as_str)
                    .ok_or_else(||Error::Invalid("job scope required".into()))?;
                let p=self.job_proposal(store,job)?;
                self.authorize_proposal_scope(&grant,&p,store,true)?;
            }
            "observe_launch"|"observe_launch_exit" => {
                let job=request.get("job_id").and_then(Value::as_str)
                    .ok_or_else(||Error::Invalid("job scope required".into()))?;
                let p=self.job_proposal(store,job)?;
                self.authorize_proposal_scope(&grant,&p,store,false)?;
                let owners=self.owners(&p,store)?;
                if !grant.projects.contains(&p.project_id) || !owners.iter().any(|a|grant.accounts.contains(a)) {
                    return Err(Error::Invalid("job outside collector observation scope".into()));
                }
            }
            "observe_usage" => {
                let meter=request.get("meter_id").and_then(Value::as_str).unwrap_or("");
                let owner=store.account_for_meter(meter)?;
                if !grant.accounts.contains(&owner) {return Err(Error::Invalid("usage meter outside caller scope".into()));}
                if let Some(job)=request.get("job_id").and_then(Value::as_str) {
                    let p=self.job_proposal(store,job)?;
                    if !grant.projects.contains(&p.project_id) || !p.claims.iter().any(|c|c.meter_id==meter) {
                        return Err(Error::Invalid("usage meter outside job scope".into()));
                    }
                }
            }
            "observe_receipt" => {
                let raw=request.get("receipt").ok_or_else(||Error::Invalid("receipt required".into()))?;
                let receipt:UsageReceipt=serde_json::from_value(raw.clone())?;
                let p=self.job_proposal(store,&receipt.job_id)?;
                let owner=store.account_for_meter(&receipt.binding.meter_id)?;
                if owner!=receipt.binding.owner || !grant.accounts.contains(&owner) ||
                   !grant.projects.contains(&p.project_id) ||
                   !p.claims.iter().any(|c|c.meter_id==receipt.binding.meter_id) ||
                   p.attempt_id.as_deref()!=Some(receipt.attempt_id.as_str()) {
                    return Err(Error::Invalid("receipt outside collector attempt and meter scope".into()));
                }
                self.validate_route_bindings(&p,store)?;
            }
            "provider_report" => {
                let meter=request.get("meter_id").and_then(Value::as_str).unwrap_or("");
                let a=store.account_for_meter(meter)?;
                if !grant.accounts.contains(&a) {return Err(Error::Invalid("provider meter is outside caller scope".into()));}
            }
            _=>()
        }
        Ok(grant)
    }
    fn job_proposal(&self,store:&Store,job:&str)->Result<Proposal>{
        let value=store.job(job)?;
        serde_json::from_value(value.get("proposal").cloned().ok_or_else(||Error::Invalid("job proposal missing".into()))?)
            .map_err(Into::into)
    }
    fn owners(&self,p:&Proposal,store:&Store)->Result<Vec<String>>{
        let mut owners=vec![p.account_id.clone()];
        for claim in &p.claims {
            let owner=store.account_for_meter(&claim.meter_id)?;
            if !owners.contains(&owner){owners.push(owner);}
        }
        Ok(owners)
    }
    fn authorize_proposal_scope(&self,g:&Grant,p:&Proposal,store:&Store,all_owners:bool)->Result<()>{
        let owners=self.owners(p,store)?;
        if !g.accounts.contains(&p.account_id) || !g.projects.contains(&p.project_id) {
            return Err(Error::Invalid("account or project outside caller grant".into()));
        }
        if all_owners && owners.iter().any(|owner|!g.accounts.contains(owner)) {
            return Err(Error::Invalid("all resource owners must be in caller scope".into()));
        }
        Ok(())
    }
    pub fn validate_route_bindings(&self,p:&Proposal,store:&Store)->Result<()>{
        let Some(identity)=p.launch_identity() else {
            if self.owners(p,store)?.len()>1 {
                return Err(Error::Invalid("mixed-account proposal requires a bound attempt".into()));
            }
            return Ok(());
        };
        let mut route:Option<&str>=None;
        for claim in &p.claims {
            let matches:Vec<_>=self.bindings.iter().filter(|b|b.attempt_id==identity.attempt_id && b.meter_id==claim.meter_id).collect();
            if matches.len()!=1 {return Err(Error::Invalid("trusted route binding missing or ambiguous".into()));}
            let binding=matches[0];
            let meter=store.meter_info(&claim.meter_id)?;
            let account=store.account(&meter.account)?;
            if binding.owner!=meter.account || binding.payer_ref!=account.payer_ref ||
               binding.provider!=meter.provider || binding.product!=meter.product ||
               binding.period!=meter.period || binding.unit!=meter.unit || binding.funding_kind!="free-only" ||
               meter.chargeable || meter.price_per_unit_micros!=0 || meter.price_currency.is_some() {
                return Err(Error::Invalid("trusted binding does not match free-only catalog identity".into()));
            }
            if route.is_some_and(|prior|prior!=binding.route_id.as_str()){return Err(Error::Invalid("attempt spans more than one trusted route".into()));}
            route=Some(binding.route_id.as_str());
        }
        Ok(())
    }
    pub fn filter_result(&self,grant:&Grant,op:&str,mut output:Value)->Value {
        if grant.role=="admin" {return output;}
        if op=="snapshot" || op=="reconcile" {
            if let Some(values)=output.pointer_mut("/result/balances").and_then(Value::as_array_mut) {
                values.retain(|b|{
                    b.get("account").and_then(Value::as_str).is_some_and(|a|grant.accounts.iter().any(|x|x==a))
                });
            }
            if let Some(values)=output.pointer_mut("/result/deficits").and_then(Value::as_array_mut) {
                values.clear(); // No unscoped provider deficit disclosure.
            }
            if let Some(values)=output.pointer_mut("/result/stale_meters").and_then(Value::as_array_mut){
                values.clear();
            }
        }
        output
    }
}
