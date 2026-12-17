//! Experimental ASES resource control: typed metering, durable admission and evidence.
//! This crate deliberately cannot launch a real external provider without a separate
//! credential-isolated adapter. The mock launch is the testable control boundary.
use rusqlite::{params, Connection, OptionalExtension, Transaction, TransactionBehavior};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::fmt::{Display, Formatter};
use std::path::Path;

pub mod archive;
pub mod catalog;
pub mod access;
pub mod local;
pub mod route_evaluation;
use std::time::{SystemTime, UNIX_EPOCH};

#[derive(Debug)]
pub enum Error {
    Database(rusqlite::Error),
    Json(serde_json::Error),
    Io(std::io::Error),
    Invalid(String),
    Conflict(String),
}
impl Display for Error {
    fn fmt(&self, f: &mut Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Database(e) => write!(f, "database: {e}"),
            Self::Json(e) => write!(f, "json: {e}"),
            Self::Io(e) => write!(f, "io: {e}"),
            Self::Invalid(e) => write!(f, "invalid: {e}"),
            Self::Conflict(e) => write!(f, "conflict: {e}"),
        }
    }
}
impl std::error::Error for Error {}
impl From<rusqlite::Error> for Error { fn from(e: rusqlite::Error) -> Self { Self::Database(e) } }
impl From<serde_json::Error> for Error { fn from(e: serde_json::Error) -> Self { Self::Json(e) } }
impl From<std::io::Error> for Error { fn from(e: std::io::Error) -> Self { Self::Io(e) } }
pub type Result<T> = std::result::Result<T, Error>;
type JobRow = (String, String, i64, i64, Option<String>, Option<String>, Option<String>);

pub fn now() -> i64 {
    SystemTime::now().duration_since(UNIX_EPOCH).expect("system clock before Unix epoch").as_secs() as i64
}
fn check_id(s: &str, field: &str) -> Result<()> {
    if s.is_empty() || s.len() > 160 || !s.bytes().all(|c| c.is_ascii_alphanumeric() || matches!(c, b'-' | b'_' | b'.' | b':' | b'/')) {
        return Err(Error::Invalid(format!("{field}: invalid or empty identifier")));
    }
    Ok(())
}
fn nonblank(s: &str, field: &str) -> Result<()> {
    if s.trim().is_empty() || s.len() > 1024 { return Err(Error::Invalid(format!("{field}: missing or too long"))); }
    Ok(())
}
fn as_i64(n: u64, what: &str) -> Result<i64> {
    i64::try_from(n).map_err(|_| Error::Invalid(format!("{what}: exceeds SQLite integer range")))
}
fn checked_add(a: i64, b: i64, what: &str) -> Result<i64> {
    a.checked_add(b).ok_or_else(|| Error::Invalid(format!("{what}: arithmetic overflow")))
}
fn checked_mul(a: i64, b: i64, what: &str) -> Result<i64> {
    a.checked_mul(b).ok_or_else(|| Error::Invalid(format!("{what}: arithmetic overflow")))
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Meter {
    pub id: String,
    pub account: String,
    pub provider: String,
    pub product: String,
    pub period: String,
    pub unit: String,
    pub limit: u64,
    #[serde(default)]
    pub guard: u64,
    pub observed_at: i64,
    pub ttl_seconds: i64,
    pub source: String,
    #[serde(default)]
    pub period_start: Option<i64>,
    #[serde(default)]
    pub period_end: Option<i64>,
    #[serde(default)]
    pub price_per_unit_micros: u64,
    #[serde(default)]
    pub price_currency: Option<String>,
    #[serde(default)]
    pub chargeable: bool,
}
impl Meter {
    fn verify(&self) -> Result<()> {
        for (v, n) in [(&self.id, "meter"), (&self.account, "account"), (&self.provider, "provider"),
                       (&self.product, "product"), (&self.period, "period"), (&self.unit, "unit")] {
            check_id(v, n)?;
        }
        nonblank(&self.source, "source")?;
        if self.guard > self.limit { return Err(Error::Invalid("meter guard exceeds limit".into())); }
        if self.period_start.zip(self.period_end).is_some_and(|(a,b)|a>=b) {
            return Err(Error::Invalid("invalid billing period window".into()));
        }
        if self.ttl_seconds < 0 { return Err(Error::Invalid("negative TTL".into())); }
        as_i64(self.limit, "limit")?;
        as_i64(self.guard, "guard")?;
        as_i64(self.price_per_unit_micros, "price")?;
        if self.chargeable && self.price_per_unit_micros == 0 {
            return Err(Error::Invalid("chargeable meter without verified nonzero price".into()));
        }
        if self.chargeable && self.price_currency.is_none() {
            return Err(Error::Invalid("chargeable meter requires explicit pricing currency".into()));
        }
        if let Some(currency)=&self.price_currency {
            if currency.len()!=3 || !currency.bytes().all(|b|b.is_ascii_uppercase()) {
                return Err(Error::Invalid("pricing currency must be an uppercase ISO-style code".into()));
            }
        }
        Ok(())
    }
    fn fresh(&self, at: i64) -> bool {
        self.ttl_seconds > 0 && at >= self.observed_at &&
            at.saturating_sub(self.observed_at) < self.ttl_seconds
    }
    fn covers_forecast(&self,at:i64,wall_seconds:u64)->bool{
        if self.period_start.is_some_and(|start|at<start) {return false;}
        let end=match at.checked_add(wall_seconds as i64){Some(v)=>v,None=>return false};
        if self.period_end.is_some_and(|stop|end>stop) {return false;}
        true
    }
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Environment {
    pub id: String,
    pub account: String,
    pub provider: String,
    pub max_parallel: u32,
    pub observed_at: i64,
    pub ttl_seconds: i64,
    pub source: String,
}
impl Environment {
    fn verify(&self) -> Result<()> {
        check_id(&self.id, "environment")?;
        check_id(&self.account, "environment account")?;
        check_id(&self.provider, "environment provider")?;
        nonblank(&self.source, "source")?;
        if self.max_parallel == 0 || self.ttl_seconds < 0 {
            return Err(Error::Invalid("environment requires positive concurrency and nonnegative TTL".into()));
        }
        Ok(())
    }
    fn fresh(&self, at: i64) -> bool {
        self.ttl_seconds > 0 && at >= self.observed_at &&
        at.saturating_sub(self.observed_at) < self.ttl_seconds
    }
}
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Claim { pub meter_id: String, pub amount: u64 }
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Proposal {
    pub job_id: String,
    pub account_id: String,
    pub project_id: String,
    pub environment_id: String,
    pub estimated_wall_seconds: u64,
    #[serde(default)]
    pub claims: Vec<Claim>,
    #[serde(default)]
    pub paid_spend_cap_micros: Option<u64>,
    #[serde(default)]
    pub paid_spend_cap_currency: Option<String>,
    #[serde(default)]
    pub forecast_context: Option<Value>,
    /// Falsework's durable attempt identity. All three fields must be present
    /// together when a reservation is bound to the optional permit seam.
    #[serde(default)]
    pub attempt_id: Option<String>,
    #[serde(default)]
    pub request_fingerprint: Option<String>,
    #[serde(default)]
    pub discovery_fingerprint: Option<String>,
}
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct LaunchIdentity {
    pub attempt_id: String,
    pub request_fingerprint: String,
    pub discovery_fingerprint: String,
}
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct ReceiptBinding {
    pub meter_id:String,
    pub owner:String,
    pub payer_ref:String,
    pub provider:String,
    pub product:String,
    pub period:String,
    pub unit:String,
}
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct UsageReceipt {
    pub id:String,
    pub job_id:String,
    pub attempt_id:String,
    pub binding:ReceiptBinding,
    pub amount:u64,
    pub occurred_at:i64,
    pub received_at:i64,
    pub source:String,
}
impl Proposal {
    pub fn launch_identity(&self) -> Option<LaunchIdentity> {
        Some(LaunchIdentity {
            attempt_id: self.attempt_id.clone()?,
            request_fingerprint: self.request_fingerprint.clone()?,
            discovery_fingerprint: self.discovery_fingerprint.clone()?,
        })
    }
    fn verify(&self) -> Result<()> {
        check_id(&self.job_id, "job")?;
        check_id(&self.account_id, "proposal account")?;
        check_id(&self.project_id, "proposal project")?;
        check_id(&self.environment_id, "environment")?;
        if self.estimated_wall_seconds == 0 { return Err(Error::Invalid("estimated wall duration must be positive".into())); }
        as_i64(self.estimated_wall_seconds, "duration")?;
        if let Some(cap) = self.paid_spend_cap_micros { as_i64(cap, "spend cap")?; }
        let identity_count = self.attempt_id.is_some() as usize
            + self.request_fingerprint.is_some() as usize
            + self.discovery_fingerprint.is_some() as usize;
        if identity_count != 0 && identity_count != 3 {
            return Err(Error::Invalid("attempt, request and discovery identity must be bound together".into()));
        }
        if let Some(identity) = self.launch_identity() {
            check_id(&identity.attempt_id, "attempt")?;
            for (name, value) in [("request", identity.request_fingerprint.as_str()),
                                  ("discovery", identity.discovery_fingerprint.as_str())] {
                if value.len() != 64 || !value.bytes().all(|b| b.is_ascii_hexdigit()) {
                    return Err(Error::Invalid(format!("{name} fingerprint must be a SHA-256 hex digest")));
                }
            }
        }
        let mut seen = std::collections::HashSet::new();
        for c in &self.claims {
            check_id(&c.meter_id, "claim meter")?;
            if c.amount == 0 || !seen.insert(&c.meter_id) {
                return Err(Error::Invalid("zero or duplicate claim; combine claims per meter".into()));
            }
            as_i64(c.amount, "claim")?;
        }
        Ok(())
    }
}
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Balance {
    pub meter_id: String,
    pub limit: i64,
    pub guard: i64,
    pub local_observed: i64,
    pub provider_reported: Option<i64>,
    pub provider_complete_through: Option<i64>,
    pub effective_consumed: i64,
    pub active_reserved_remaining: i64,
    pub available: i64,
    pub fresh: bool,
    pub account: String,
    pub period: String,
    pub unit: String,
}
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Quote {
    pub eligible: bool,
    pub reason: String,
    pub catalog_version: i64,
    pub estimated_cash_micros: i64,
    pub estimated_cash_currency: Option<String>,
}
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Reservation {
    pub job_id: String,
    pub status: String,
    pub catalog_version: i64,
    pub expires_at: i64,
    pub replayed: bool,
}

/// A non-cloneable, non-serializable dispatch grant returned only by the
/// successful transition from AUTHORIZED to LAUNCHING. The trusted adapter must
/// honor it once; the database prevents later begin calls from granting again.
#[derive(Debug, PartialEq, Eq)]
pub struct LaunchDispatch {
    job_id: String,
    launch_id: String,
}
impl LaunchDispatch {
    pub fn job_id(&self) -> &str { &self.job_id }
    pub fn launch_id(&self) -> &str { &self.launch_id }
}

#[derive(Debug, PartialEq, Eq)]
pub enum BeginLaunchResult {
    DispatchGranted(LaunchDispatch),
    PendingObservation { job_id: String, launch_id: String },
    RunningObservation { job_id: String, launch_id: String },
}

/// Process identity is retained as adapter evidence only. The ledger never
/// treats a PID or start token as authorization to signal, adopt, or relaunch.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct ProcessIdentity {
    pub pid: u32,
    pub start_token: String,
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
pub enum ProcessExitStatus {
    Code { code: i32 },
    Signal { signal: i32 },
}

/// Wait/reap evidence from the trusted adapter for the exact started process.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct LaunchExitObservation {
    pub process: ProcessIdentity,
    pub status: ProcessExitStatus,
}

/// Observation input for the trusted local adapter boundary. This is typed and
/// has no caller-controlled source/authority label; the caller still must be a
/// trusted adapter because the local database cannot prove that observation.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(tag = "result", rename_all = "snake_case", deny_unknown_fields)]
pub enum LaunchObservation {
    Started { process: ProcessIdentity },
    DefinitelyNotCreated { error_kind: String, detail: String },
    /// Trusted launcher proves this exact one-use permit invocation returned
    /// without a dispatch capability; another invocation is not evidence.
    PermitNotDelivered { invocation_id: String, detail: String },
}

#[derive(Debug, PartialEq, Eq)]
pub enum RecordLaunchObservationResult {
    Started,
    DefinitelyNotCreated,
    Replay,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum RecordLaunchExitResult { Recorded, Replay }

#[derive(Clone, Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all="SCREAMING_SNAKE_CASE")]
pub enum RecordedJobState { Reserved, Authorized, Launching, Running, Closed, Expired }

#[derive(Clone, Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all="snake_case")]
pub enum ResumeLaunchProfile { Unlaunched, Intent, Mock }

#[derive(Clone, Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all="snake_case")]
pub enum PresentLiveness { Unknown }

#[derive(Clone, Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all="snake_case")]
pub enum AdvisoryNextStep {
    AuthorizeOrCancel,
    BeginLaunch,
    ReconcileAdmission,
    ObserveOrReconcileLaunch,
    ObserveProcessOrCompletion,
    FinalizeObservedExit,
    ObserveMockLifecycle,
    NoNewDispatch,
}

/// A bounded pointer into the existing event log. The referenced payload remains
/// in SQLite and is represented here only by its SHA-256 digest.
#[derive(Clone, Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all="camelCase")]
pub struct ResumeEvidencePointer {
    pub event_id: String,
    pub kind: String,
    pub recorded_at: i64,
    pub payload_sha256: String,
}

#[derive(Clone, Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all="camelCase")]
pub struct ResumeEvidence {
    pub launch: Option<ResumeEvidencePointer>,
    pub outcome: Option<ResumeEvidencePointer>,
}

/// Read-only context projection. Deliberately Serialize-only: this snapshot is
/// not accepted as launch, recovery, or authorization input.
#[derive(Clone, Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all="camelCase")]
pub struct ResumeView {
    pub job_id: String,
    pub account_id: String,
    pub project_id: String,
    pub environment_id: String,
    pub state: RecordedJobState,
    pub profile: ResumeLaunchProfile,
    pub job_catalog_revision: i64,
    pub current_catalog_revision: i64,
    pub launch_id: Option<String>,
    pub outcome: Option<String>,
    pub present_liveness: PresentLiveness,
    pub evidence: ResumeEvidence,
    pub advisory_next_step: AdvisoryNextStep,
}

struct ResumeEvent {
    pointer: ResumeEvidencePointer,
    payload: Value,
}
fn resume_event<'a>(events:&'a[ResumeEvent],kind:&str)->Result<Option<&'a ResumeEvent>>{
    let mut found=events.iter().filter(|event|event.pointer.kind==kind);
    let first=found.next();
    if found.next().is_some(){return Err(Error::Conflict(format!("multiple {kind} events prevent resume interpretation")));}
    Ok(first)
}
fn event_launch_matches(event:&ResumeEvent,launch_id:&str)->bool{
    event.payload.get("launch_id").and_then(Value::as_str)==Some(launch_id)
}

pub struct Store { db: Connection }

impl Store {
    pub fn open(path: impl AsRef<Path>) -> Result<Self> {
        let db = Connection::open(path)?;
        db.busy_timeout(std::time::Duration::from_secs(8))?;
        db.execute_batch(
            "PRAGMA foreign_keys=ON;
             PRAGMA journal_mode=WAL;
             PRAGMA synchronous=FULL;
             CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value INTEGER NOT NULL);
             INSERT OR IGNORE INTO meta(key,value) VALUES ('catalog_version',0);
             CREATE TABLE IF NOT EXISTS meters (
                id TEXT PRIMARY KEY, data TEXT NOT NULL
             );
             CREATE TABLE IF NOT EXISTS environments (
                id TEXT PRIMARY KEY, data TEXT NOT NULL
             );
             CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, env TEXT NOT NULL,
                proposal TEXT NOT NULL,
                catalog_version INTEGER NOT NULL,
                state TEXT NOT NULL,
                expires_at INTEGER NOT NULL,
                ack_id TEXT, launch_id TEXT, outcome TEXT,
                created_at INTEGER NOT NULL,
                FOREIGN KEY(env) REFERENCES environments(id)
             );
             CREATE TABLE IF NOT EXISTS claims (
                job_id TEXT NOT NULL, meter_id TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount>0),
                PRIMARY KEY(job_id,meter_id),
                FOREIGN KEY(job_id) REFERENCES jobs(id),
                FOREIGN KEY(meter_id) REFERENCES meters(id)
             );
             CREATE TABLE IF NOT EXISTS usage_events (
                id TEXT PRIMARY KEY, job_id TEXT, meter_id TEXT NOT NULL,
                amount INTEGER NOT NULL CHECK(amount>0), occurred_at INTEGER NOT NULL,
                source TEXT NOT NULL, FOREIGN KEY(meter_id) REFERENCES meters(id)
             );
             CREATE TABLE IF NOT EXISTS provider_reports (
                id TEXT PRIMARY KEY, meter_id TEXT NOT NULL,
                used INTEGER NOT NULL CHECK(used>=0), complete_through INTEGER,
                observed_at INTEGER NOT NULL, source TEXT NOT NULL,
                FOREIGN KEY(meter_id) REFERENCES meters(id)
             );
             CREATE INDEX IF NOT EXISTS ix_usage_meter_time ON usage_events(meter_id, occurred_at);
             CREATE INDEX IF NOT EXISTS ix_report_meter_time ON provider_reports(meter_id, observed_at);
             CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY, job_id TEXT, kind TEXT NOT NULL,
                at INTEGER NOT NULL, payload TEXT NOT NULL
             );
             CREATE TABLE IF NOT EXISTS archives (
                id TEXT PRIMARY KEY, path TEXT NOT NULL, sha256 TEXT NOT NULL,
                bytes INTEGER NOT NULL, verified INTEGER NOT NULL,
                scope TEXT NOT NULL, exported_at INTEGER NOT NULL
             );
             CREATE UNIQUE INDEX IF NOT EXISTS ux_jobs_attempt_id
               ON jobs(json_extract(proposal,'$.attempt_id'))
               WHERE json_type(proposal,'$.attempt_id')='text';"
        )?;
        let store = Self { db };
        store.init_catalog()?;
        Ok(store)
    }

    pub fn account_for_meter(&self,id:&str)->Result<String>{
        check_id(id,"meter")?;
        let raw:String=self.db.query_row("SELECT data FROM meters WHERE id=?1",[id],|r|r.get(0))
            .optional()?.ok_or_else(||Error::Invalid("unknown meter".into()))?;
        Ok(serde_json::from_str::<Meter>(&raw)?.account)
    }
    pub fn meter_info(&self,id:&str)->Result<Meter>{
        check_id(id,"meter")?;
        let raw:String=self.db.query_row("SELECT data FROM meters WHERE id=?1",[id],|r|r.get(0))
            .optional()?.ok_or_else(||Error::Invalid("unknown meter".into()))?;
        Ok(serde_json::from_str(&raw)?)
    }
    pub fn catalog_version(&self) -> Result<i64> {
        Ok(self.db.query_row("SELECT value FROM meta WHERE key='catalog_version'", [], |r| r.get(0))?)
    }
    fn bump_catalog(tx: &Transaction<'_>) -> Result<()> {
        tx.execute("UPDATE meta SET value=value+1 WHERE key='catalog_version'", [])?;
        Ok(())
    }
    pub fn register_meter(&mut self, meter: &Meter) -> Result<i64> {
        meter.verify()?;
        let tx = self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        if let Some(raw)=tx.query_row("SELECT data FROM meters WHERE id=?1",[&meter.id],|r|r.get::<_,String>(0)).optional()? {
            let old:Meter=serde_json::from_str(&raw)?;
            if (old.account.as_str(),old.provider.as_str(),old.product.as_str(),old.period.as_str(),old.unit.as_str())
                != (meter.account.as_str(),meter.provider.as_str(),meter.product.as_str(),meter.period.as_str(),meter.unit.as_str()) {
                return Err(Error::Conflict("meter identity cannot be rebound; create new meter ID".into()));
            }
        }
        tx.execute("INSERT INTO meters(id,data) VALUES (?1,?2)
                    ON CONFLICT(id) DO UPDATE SET data=excluded.data",
                   params![meter.id,serde_json::to_string(meter)?])?;
        Self::bump_catalog(&tx)?;
        let rev: i64 = tx.query_row("SELECT value FROM meta WHERE key='catalog_version'",[],|r|r.get(0))?;
        tx.commit()?;
        Ok(rev)
    }
    pub fn register_environment(&mut self, env: &Environment) -> Result<i64> {
        env.verify()?;
        let tx = self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        tx.execute("INSERT INTO environments(id,data) VALUES (?1,?2)
                    ON CONFLICT(id) DO UPDATE SET data=excluded.data",
                   params![env.id,serde_json::to_string(env)?])?;
        Self::bump_catalog(&tx)?;
        let rev: i64 = tx.query_row("SELECT value FROM meta WHERE key='catalog_version'",[],|r|r.get(0))?;
        tx.commit()?;
        Ok(rev)
    }
    fn meter(tx: &Transaction<'_>, id: &str) -> Result<Meter> {
        let raw: String = tx.query_row("SELECT data FROM meters WHERE id=?1", [id], |r| r.get(0))
            .optional()?.ok_or_else(||Error::Invalid(format!("unknown meter {id}")))?;
        Ok(serde_json::from_str(&raw)?)
    }
    fn env(tx: &Transaction<'_>, id: &str) -> Result<Environment> {
        let raw: String = tx.query_row("SELECT data FROM environments WHERE id=?1", [id], |r| r.get(0))
            .optional()?.ok_or_else(||Error::Invalid(format!("unknown environment {id}")))?;
        Ok(serde_json::from_str(&raw)?)
    }
    fn balance(tx: &Transaction<'_>, id: &str, at: i64) -> Result<Balance> {
        let m = Self::meter(tx, id)?;
        let local: i64 = tx.query_row(
            "SELECT COALESCE(SUM(amount),0) FROM usage_events WHERE meter_id=?1",
            [id], |r|r.get(0))?;
        let report: Option<(i64, Option<i64>)> = tx.query_row(
            "SELECT used,complete_through FROM provider_reports WHERE meter_id=?1
             ORDER BY observed_at DESC,rowid DESC LIMIT 1",
            [id], |r| Ok((r.get(0)?,r.get(1)?))).optional()?;
        let provider_used = report.map(|v|v.0);
        let watermark = report.and_then(|v|v.1);
        let effective = match (provider_used, watermark) {
            (Some(reported), Some(through)) => {
                let after: i64 = tx.query_row(
                    "SELECT COALESCE(SUM(amount),0) FROM usage_events WHERE meter_id=?1 AND occurred_at>?2",
                    params![id,through], |r| r.get(0))?;
                std::cmp::max(local, checked_add(reported, after, "reported+recent usage")?)
            }
            (Some(reported), None) => checked_add(reported,local,"unknown report coverage")?,
            (None, _) => local,
        };
        let mut reserved: i64 = 0;
        let mut stmt = tx.prepare(
            "SELECT c.job_id,c.amount FROM claims c JOIN jobs j ON j.id=c.job_id
             WHERE c.meter_id=?1 AND j.state NOT IN ('CLOSED','EXPIRED')")?;
        let rows = stmt.query_map([id], |r| Ok((r.get::<_,String>(0)?,r.get::<_,i64>(1)?)))?;
        for row in rows {
            let (job, amount) = row?;
            let observed: i64 = tx.query_row(
                "SELECT COALESCE(SUM(amount),0) FROM usage_events WHERE job_id=?1 AND meter_id=?2",
                params![job,id],|r|r.get(0))?;
            reserved = checked_add(reserved, amount.saturating_sub(observed).max(0),"total reservations")?;
        }
        let headroom = as_i64(m.limit,"limit")?
            .checked_sub(as_i64(m.guard,"guard")?)
            .and_then(|v|v.checked_sub(effective))
            .and_then(|v|v.checked_sub(reserved))
            .ok_or_else(||Error::Invalid("balance overflow".into()))?;
        Ok(Balance{
            meter_id: id.into(), limit:as_i64(m.limit,"limit")?,guard:as_i64(m.guard,"guard")?,
            local_observed:local,provider_reported:provider_used,
            provider_complete_through:watermark,effective_consumed:effective,
            active_reserved_remaining:reserved,available:headroom,
            fresh:m.fresh(at),account:m.account,period:m.period,unit:m.unit
        })
    }
    pub fn balances(&mut self, at: i64) -> Result<Vec<Balance>> {
        let tx = self.db.transaction_with_behavior(TransactionBehavior::Deferred)?;
        let mut ids = Vec::new();
        { let mut q=tx.prepare("SELECT id FROM meters ORDER BY id")?;
          for r in q.query_map([],|r|r.get::<_,String>(0))? { ids.push(r?); }
        }
        let mut out=Vec::new();
        for id in ids { out.push(Self::balance(&tx,&id,at)?); }
        tx.commit()?;
        Ok(out)
    }
    fn validate_proposal(tx: &Transaction<'_>, p: &Proposal, at: i64) -> Result<i64> {
        p.verify()?;
        let account_raw:Option<String>=tx.query_row(
            "SELECT data FROM accounts WHERE id=?1",[&p.account_id],|r|r.get(0)).optional()?;
        let account_raw=account_raw.ok_or_else(||Error::Invalid("unregistered account".into()))?;
        let account:crate::catalog::Account=serde_json::from_str(&account_raw)?;
        if account.registration_status!="verified" ||
           account.credential_status!="working" || account.entitlement_status!="active" ||
           !account.fresh(at) {
            return Err(Error::Invalid("account entitlement unverified, expired or inactive".into()));
        }
        if !account.allowed_projects.contains(&p.project_id) {
            return Err(Error::Invalid("project has no explicit entitlement grant".into()));
        }
        let env = Self::env(tx,&p.environment_id)?;
        if env.account != p.account_id || env.provider!=account.provider {
            return Err(Error::Invalid("environment account mismatch or unauthorized borrowing".into()));
        }
        if !env.fresh(at) { return Err(Error::Invalid("environment information stale or unverified".into())); }
        let slots:i64=tx.query_row("SELECT COUNT(*) FROM jobs WHERE env=?1 AND state IN ('RESERVED','AUTHORIZED','LAUNCHING','RUNNING')",
                                   [&p.environment_id],|r|r.get(0))?;
        if slots >= i64::from(env.max_parallel) {
            return Err(Error::Conflict("environment concurrency exhausted".into()));
        }
        let mut owners=std::collections::HashSet::from([p.account_id.clone()]);
        for claim in &p.claims {owners.insert(Self::meter(tx,&claim.meter_id)?.account);}
        let mixed_accounts=owners.len()>1;
        if mixed_accounts && p.launch_identity().is_none() {
            return Err(Error::Invalid("meter account mismatch: mixed-account proposal requires a bound attempt".into()));
        }
        if mixed_accounts && (p.paid_spend_cap_micros.is_some() || p.paid_spend_cap_currency.is_some()) {
            return Err(Error::Invalid("mixed-account qualification is limited to free-only claims".into()));
        }
        let mut quoted = 0i64;
        for claim in &p.claims {
            let m=Self::meter(tx,&claim.meter_id)?;
            let owner_raw:Option<String>=tx.query_row("SELECT data FROM accounts WHERE id=?1",[&m.account],|r|r.get(0)).optional()?;
            let owner_raw=owner_raw.ok_or_else(||Error::Invalid("meter owner account is unregistered".into()))?;
            let owner:crate::catalog::Account=serde_json::from_str(&owner_raw)?;
            if owner.registration_status!="verified" || owner.credential_status!="working" ||
               owner.entitlement_status!="active" || !owner.fresh(at) ||
               !owner.allowed_projects.contains(&p.project_id) || owner.provider!=m.provider {
                return Err(Error::Invalid("meter owner entitlement or provider is unverified".into()));
            }
            if mixed_accounts && (m.chargeable || m.price_per_unit_micros!=0 || m.price_currency.is_some()) {
                return Err(Error::Invalid("mixed-account qualification requires free-only meters".into()));
            }
            if !m.fresh(at) {
                return Err(Error::Invalid(format!("meter {} stale or unverified",m.id)));
            }
            if !m.covers_forecast(at,p.estimated_wall_seconds) {
                return Err(Error::Invalid(format!("meter {} cannot cover entire forecast period; split reservation required",m.id)));
            }
            let b=Self::balance(tx,&claim.meter_id,at)?;
            let requested=as_i64(claim.amount,"claim")?;
            if b.available < requested {
                return Err(Error::Conflict(format!("insufficient {}: available {} requested {}",
                                                   m.id,b.available,requested)));
            }
            if m.chargeable {
                if p.paid_spend_cap_currency.as_deref()!=m.price_currency.as_deref() {
                    return Err(Error::Invalid("spend cap currency missing or incompatible; no implicit FX conversion".into()));
                }
                quoted = checked_add(quoted,checked_mul(requested,as_i64(m.price_per_unit_micros,"price")?,"cost")?,"cash budget")?;
            }
        }
        if quoted > 0 {
            let cap= p.paid_spend_cap_micros.ok_or_else(|| Error::Invalid("paid execution requires explicit spend cap".into()))?;
            if quoted > as_i64(cap,"cap")? { return Err(Error::Conflict("estimated charge exceeds authorized cap".into())); }
        }
        Ok(quoted)
    }
    pub fn quote(&mut self, p: &Proposal, at: i64) -> Result<Quote> {
        let tx = self.db.transaction_with_behavior(TransactionBehavior::Deferred)?;
        let catalog:i64=tx.query_row("SELECT value FROM meta WHERE key='catalog_version'",[],|r|r.get(0))?;
        let checked = Self::validate_proposal(&tx,p,at);
        tx.commit()?;
        Ok(match checked {
            Ok(cost)=>Quote{eligible:true,reason:"eligible for atomic admission".into(),catalog_version:catalog,estimated_cash_micros:cost,estimated_cash_currency:if cost>0 {p.paid_spend_cap_currency.clone()} else {None}},
            Err(e)=>Quote{eligible:false,reason:e.to_string(),catalog_version:catalog,estimated_cash_micros:0,estimated_cash_currency:None}
        })
    }
    fn log(tx:&Transaction<'_>, id:&str, job:Option<&str>, kind:&str, at:i64, payload:Value) -> Result<()> {
        tx.execute("INSERT INTO events(id,job_id,kind,at,payload) VALUES (?1,?2,?3,?4,?5)",
                   params![id,job,kind,at,serde_json::to_string(&payload)?])?;
        Ok(())
    }
    pub fn reserve(&mut self,p:&Proposal,expected_catalog:i64,at:i64) -> Result<Reservation> {
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let current:i64=tx.query_row("SELECT value FROM meta WHERE key='catalog_version'",[],|r|r.get(0))?;
        if current != expected_catalog { return Err(Error::Conflict("stale catalog revision".into())); }
        let previous:Option<(String,String,i64)> = tx.query_row(
            "SELECT proposal,state,expires_at FROM jobs WHERE id=?1", [&p.job_id],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).optional()?;
        let canonical=serde_json::to_string(p)?;
        if let Some((existing,state,expires_at))=previous {
            if existing != canonical {return Err(Error::Conflict("job ID reused with different forecast".into()));}
            tx.commit()?;
            return Ok(Reservation{job_id:p.job_id.clone(),status:state,catalog_version:current,expires_at,replayed:true});
        }
        if let Some(attempt)=p.attempt_id.as_deref() {
            let used:i64=tx.query_row("SELECT EXISTS(SELECT 1 FROM jobs WHERE json_extract(proposal,'$.attempt_id')=?1)",
                [attempt],|r|r.get(0))?;
            if used!=0 {return Err(Error::Conflict("attempt ID is already bound to another job".into()));}
        }
        let cost=Self::validate_proposal(&tx,p,at)?;
        let expires_at=checked_add(at,900,"expiry")?;
        tx.execute("INSERT INTO jobs(id,env,proposal,catalog_version,state,expires_at,created_at)
                    VALUES (?1,?2,?3,?4,'RESERVED',?5,?6)",
                   params![p.job_id,p.environment_id,canonical,current,expires_at,at])?;
        for c in &p.claims {
            tx.execute("INSERT INTO claims(job_id,meter_id,amount) VALUES (?1,?2,?3)",
                       params![p.job_id,c.meter_id,as_i64(c.amount,"claim")?])?;
        }
        Self::log(&tx,&format!("{}:reserved",p.job_id),Some(&p.job_id),"RESERVED",at,
                  json!({"forecast":p,"estimated_cash_micros":cost,"catalog_version":current}))?;
        tx.commit()?;
        Ok(Reservation{job_id:p.job_id.clone(),status:"RESERVED".into(),catalog_version:current,expires_at,replayed:false})
    }
    pub fn acknowledge(&mut self,job:&str,ack_id:&str,expected_catalog:i64,at:i64) -> Result<String> {
        check_id(job,"job")?;check_id(ack_id,"ack")?;
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let current:i64=tx.query_row("SELECT value FROM meta WHERE key='catalog_version'",[],|r|r.get(0))?;
        let (state,version,expiry,prior):(String,i64,i64,Option<String>)=tx.query_row(
            "SELECT state,catalog_version,expires_at,ack_id FROM jobs WHERE id=?1",[job],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?)))
            .optional()?.ok_or_else(||Error::Invalid("unknown job".into()))?;
        if ["AUTHORIZED","RUNNING","CLOSED"].contains(&state.as_str()) && prior.as_deref()==Some(ack_id) {
            if state!="AUTHORIZED" || (version==current && expected_catalog==current) {
                tx.commit()?;return Ok("AUTHORIZED_REPLAY".into());
            }
            return Err(Error::Conflict("catalog changed; fresh acknowledgement required".into()));
        }
        if state=="AUTHORIZED" {
            if expected_catalog!=current {return Err(Error::Conflict("fresh acknowledgement requires current catalog revision".into()));}
            if expiry<=at {return Err(Error::Conflict("authorization expired".into()));}
            let raw:String=tx.query_row("SELECT proposal FROM jobs WHERE id=?1",[job],|r|r.get(0))?;
            let p:Proposal=serde_json::from_str(&raw)?;
            Self::validate_launch_current(&tx,&p,current,at)?;
            tx.execute("UPDATE jobs SET catalog_version=?2,ack_id=?3 WHERE id=?1",params![job,current,ack_id])?;
            Self::log(&tx,&format!("{job}:revalidated:{ack_id}"),Some(job),"AUTHORIZED_REVALIDATED",at,
                json!({"ack_id":ack_id,"previous_ack_id":prior,"catalog_version":current}))?;
            tx.commit()?;
            return Ok("AUTHORIZED_REVALIDATED".into());
        }
        if state!="RESERVED" {return Err(Error::Conflict(format!("cannot acknowledge state {state}")));}
        if version!=expected_catalog || version!=current {
            return Err(Error::Conflict("catalog changed since reservation".into()));
        }
        if expiry<=at {return Err(Error::Conflict("reservation expired".into()));}
        let mut stmt=tx.prepare("SELECT meter_id FROM claims WHERE job_id=?1")?;
        let meters:Vec<String>=stmt.query_map([job],|r|r.get(0))?.collect::<rusqlite::Result<_>>()?;
        drop(stmt);
        for id in meters {
            let m=Self::meter(&tx,&id)?;
            if !m.fresh(at) {return Err(Error::Conflict("meter data expired before authorization".into()));}
            // A newly reported overrun may consume this reservation's capacity.
            let b=Self::balance(&tx,&id,at)?;
            if b.available<0 {return Err(Error::Conflict("provider usage exceeds admitted capacity".into()));}
        }
        let proposal:String=tx.query_row("SELECT proposal FROM jobs WHERE id=?1",[job],|r|r.get(0))?;
        let p:Proposal=serde_json::from_str(&proposal)?;
        if !Self::env(&tx,&p.environment_id)?.fresh(at) {
            return Err(Error::Conflict("environment data expired before authorization".into()));
        }
        tx.execute("UPDATE jobs SET state='AUTHORIZED',ack_id=?2 WHERE id=?1",params![job,ack_id])?;
        Self::log(&tx,&format!("{job}:ack:{ack_id}"),Some(job),"AUTHORIZED",at,
                  json!({"ack_id":ack_id,"catalog_version":version}))?;
        tx.commit()?;
        Ok("AUTHORIZED".into())
    }

    fn validate_launch_current(tx:&Transaction<'_>,p:&Proposal,version:i64,at:i64)->Result<()> {
        let current:i64=tx.query_row("SELECT value FROM meta WHERE key='catalog_version'",[],|r|r.get(0))?;
        if current!=version {return Err(Error::Conflict("launch catalog revision stale".into()));}
        let account_raw:Option<String>=tx.query_row(
            "SELECT data FROM accounts WHERE id=?1",[&p.account_id],|r|r.get(0)).optional()?;
        let account_raw=account_raw.ok_or_else(||Error::Conflict("launch account missing".into()))?;
        let account:crate::catalog::Account=serde_json::from_str(&account_raw)?;
        if account.registration_status!="verified" || account.credential_status!="working" ||
           account.entitlement_status!="active" || !account.fresh(at) ||
           !account.allowed_projects.contains(&p.project_id) {
            return Err(Error::Conflict("launch account entitlement stale or inactive".into()));
        }
        let env=Self::env(tx,&p.environment_id)?;
        if env.account!=p.account_id || env.provider!=account.provider || !env.fresh(at) {
            return Err(Error::Conflict("environment observation stale or unauthorized at launch".into()));
        }
        let mut owners=std::collections::HashSet::from([p.account_id.clone()]);
        for claim in &p.claims {owners.insert(Self::meter(tx,&claim.meter_id)?.account);}
        let mixed_accounts=owners.len()>1;
        if mixed_accounts && p.launch_identity().is_none() {
            return Err(Error::Conflict("mixed-account launch requires a bound attempt".into()));
        }
        if mixed_accounts && (p.paid_spend_cap_micros.is_some() || p.paid_spend_cap_currency.is_some()) {
            return Err(Error::Conflict("mixed-account qualification is limited to free-only claims".into()));
        }
        for claim in &p.claims {
            let meter=Self::meter(tx,&claim.meter_id)?;
            let owner_raw:Option<String>=tx.query_row("SELECT data FROM accounts WHERE id=?1",[&meter.account],|r|r.get(0)).optional()?;
            let owner_raw=owner_raw.ok_or_else(||Error::Conflict("meter owner account missing at launch".into()))?;
            let owner:crate::catalog::Account=serde_json::from_str(&owner_raw)?;
            if owner.registration_status!="verified" || owner.credential_status!="working" ||
               owner.entitlement_status!="active" || !owner.fresh(at) ||
               !owner.allowed_projects.contains(&p.project_id) || owner.provider!=meter.provider ||
               (mixed_accounts && (meter.chargeable || meter.price_per_unit_micros!=0 || meter.price_currency.is_some())) ||
               !meter.fresh(at) ||
               !meter.covers_forecast(at,p.estimated_wall_seconds) {
                return Err(Error::Conflict(format!("meter {} stale or cannot cover launch forecast",meter.id)));
            }
            // The admitted reservation already reduces `available`; a negative
            // balance means newer observed usage has consumed admitted capacity.
            if Self::balance(tx,&claim.meter_id,at)?.available<0 {
                return Err(Error::Conflict("resource overconsumed at launch".into()));
            }
        }
        Ok(())
    }

    fn has_launch_intent(tx:&Transaction<'_>,job:&str,launch_id:&str)->Result<bool>{
        let id=format!("launch-intent:{job}");
        let prior:Option<(String,String)>=tx.query_row(
            "SELECT kind,payload FROM events WHERE id=?1",[id],
            |r|Ok((r.get(0)?,r.get(1)?))).optional()?;
        let Some((kind,raw))=prior else { return Ok(false); };
        if kind!="LAUNCH_INTENT" {return Ok(false);}
        let payload:Value=serde_json::from_str(&raw)?;
        if payload["launch_id"].as_str()!=Some(launch_id) {return Ok(false);}
        let proposal_raw:Option<String>=tx.query_row("SELECT proposal FROM jobs WHERE id=?1",[job],|r|r.get(0)).optional()?;
        let Some(proposal_raw)=proposal_raw else {return Ok(false);};
        let proposal:Proposal=serde_json::from_str(&proposal_raw)?;
        let identity=proposal.launch_identity();
        let recorded=payload.get("identity").cloned().filter(|v|!v.is_null())
            .map(serde_json::from_value::<LaunchIdentity>).transpose()?;
        Ok(recorded==identity)
    }

    fn receipt_binding(tx:&Transaction<'_>,meter_id:&str)->Result<ReceiptBinding>{
        let meter=Self::meter(tx,meter_id)?;
        let raw:Option<String>=tx.query_row("SELECT data FROM accounts WHERE id=?1",[&meter.account],|r|r.get(0)).optional()?;
        let raw=raw.ok_or_else(||Error::Invalid("meter owner account is unregistered".into()))?;
        let account:crate::catalog::Account=serde_json::from_str(&raw)?;
        Ok(ReceiptBinding{meter_id:meter.id,owner:meter.account,payer_ref:account.payer_ref,
            provider:meter.provider,product:meter.product,period:meter.period,unit:meter.unit})
    }

    fn started_process(tx:&Transaction<'_>,job:&str,launch_id:&str)->Result<ProcessIdentity>{
        let id=format!("launch-observation:{job}");
        let row:Option<(String,String)>=tx.query_row(
            "SELECT kind,payload FROM events WHERE id=?1 AND job_id=?2",params![id,job],
            |r|Ok((r.get(0)?,r.get(1)?))).optional()?;
        let (kind,raw)=row.ok_or_else(||Error::Conflict("started process evidence is missing".into()))?;
        if kind!="LAUNCH_STARTED_OBSERVED" {return Err(Error::Conflict("started process event has wrong kind".into()));}
        let payload:Value=serde_json::from_str(&raw)?;
        if payload.get("launch_id").and_then(Value::as_str)!=Some(launch_id) {
            return Err(Error::Conflict("started process evidence belongs to another launch".into()));
        }
        let process:ProcessIdentity=serde_json::from_value(payload.get("process").cloned()
            .ok_or_else(||Error::Conflict("started process evidence is malformed".into()))?)?;
        if process.pid==0 || process.start_token.trim().is_empty() {
            return Err(Error::Conflict("started process evidence is malformed".into()));
        }
        Ok(process)
    }

    fn exit_observation(tx:&Transaction<'_>,job:&str,launch_id:&str)->Result<Option<LaunchExitObservation>>{
        let id=format!("launch-exit:{job}");
        let row:Option<(String,String)>=tx.query_row(
            "SELECT kind,payload FROM events WHERE id=?1 AND job_id=?2",params![id,job],
            |r|Ok((r.get(0)?,r.get(1)?))).optional()?;
        let Some((kind,raw))=row else{return Ok(None)};
        if kind!="LAUNCH_EXIT_OBSERVED" {return Err(Error::Conflict("launch exit event has wrong kind".into()));}
        let payload:Value=serde_json::from_str(&raw)?;
        if payload.get("launch_id").and_then(Value::as_str)!=Some(launch_id) {
            return Err(Error::Conflict("launch exit evidence belongs to another launch".into()));
        }
        let observation=LaunchExitObservation{
            process:serde_json::from_value(payload.get("process").cloned()
                .ok_or_else(||Error::Conflict("launch exit process evidence is malformed".into()))?)?,
            status:serde_json::from_value(payload.get("status").cloned()
                .ok_or_else(||Error::Conflict("launch exit status evidence is malformed".into()))?)?,
        };
        Self::validate_exit_observation(&observation)?;
        let started=Self::started_process(tx,job,launch_id)?;
        if observation.process!=started {
            return Err(Error::Conflict("launch exit process does not match started process".into()));
        }
        Ok(Some(observation))
    }

    fn validate_exit_observation(observation:&LaunchExitObservation)->Result<()> {
        if observation.process.pid==0 {return Err(Error::Invalid("process identity PID must be nonzero".into()));}
        nonblank(&observation.process.start_token,"process start token")?;
        match observation.status {
            ProcessExitStatus::Code{code} if !(0..=255).contains(&code) =>
                Err(Error::Invalid("process exit code must be between 0 and 255".into())),
            ProcessExitStatus::Signal{signal} if !(1..=64).contains(&signal) =>
                Err(Error::Invalid("process exit signal must be between 1 and 64".into())),
            _=>Ok(()),
        }
    }

    /// Durably consume an authorization before a trusted local adapter attempts
    /// spawn. Only DispatchGranted authorizes that one adapter attempt. Replays
    /// are observations and never issue another dispatch capability.
    pub fn begin_launch(&mut self,job:&str,launch_id:&str,expected_catalog:i64,at:i64)->Result<BeginLaunchResult>{
        self.begin_launch_with_identity(job,launch_id,None,expected_catalog,at)
    }

    /// Consume the one-use permit using the exact identity captured at reserve.
    /// The non-serializable dispatch capability is returned only for the first
    /// successful transaction; replays are observations.
    pub fn begin_launch_with_identity(&mut self,job:&str,launch_id:&str,identity:Option<&LaunchIdentity>,expected_catalog:i64,at:i64)->Result<BeginLaunchResult>{
        self.begin_launch_with_invocation(job,launch_id,identity,None,expected_catalog,at)
    }

    /// Optional invocation correlation, not an additional capability.
    /// First successful grant alone retains the exact nonce. Replays,
    /// including replays with that nonce, never return a second grant.
    pub fn begin_launch_with_invocation(&mut self,job:&str,launch_id:&str,identity:Option<&LaunchIdentity>,
        invocation_id:Option<&str>,expected_catalog:i64,at:i64)->Result<BeginLaunchResult>{
        check_id(job,"job")?;check_id(launch_id,"launch")?;
        if let Some(id)=invocation_id {
            if identity.is_none() || id.len()!=32 || !id.bytes().all(|c|matches!(c,b'0'..=b'9'|b'a'..=b'f')) {
                return Err(Error::Invalid("invocation ID requires bound attempt and 32 lowercase hex characters".into()));
            }
        }
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let row:Option<(String,Option<String>,i64,Option<String>,Option<String>)>=tx.query_row(
            "SELECT state,ack_id,catalog_version,launch_id,proposal FROM jobs WHERE id=?1",[job],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?))).optional()?;
        let (state,ack,version,prior,proposal)=row.ok_or_else(||Error::Invalid("unknown job".into()))?;
        let p:Proposal=serde_json::from_str(&proposal.ok_or_else(||Error::Conflict("launch proposal missing".into()))?)?;
        if p.launch_identity().as_ref()!=identity {
            return Err(Error::Conflict("launch attempt/request/discovery identity mismatch".into()));
        }
        if identity.is_some_and(|identity|identity.attempt_id!=launch_id) {
            return Err(Error::Conflict("launch ID must equal the bound attempt ID".into()));
        }
        match state.as_str() {
            "LAUNCHING"=>{
                if prior.as_deref()!=Some(launch_id) {return Err(Error::Conflict("launch identity conflicts with pending intent".into()));}
                if !Self::has_launch_intent(&tx,job,launch_id)? {return Err(Error::Conflict("pending launch lacks durable intent event".into()));}
                tx.commit()?;
                return Ok(BeginLaunchResult::PendingObservation{job_id:job.into(),launch_id:launch_id.into()});
            }
            "RUNNING"=>{
                if prior.as_deref()!=Some(launch_id) {return Err(Error::Conflict("launch identity conflicts with running job".into()));}
                if !Self::has_launch_intent(&tx,job,launch_id)? {return Err(Error::Conflict("running job belongs to another launch profile".into()));}
                tx.commit()?;
                return Ok(BeginLaunchResult::RunningObservation{job_id:job.into(),launch_id:launch_id.into()});
            }
            "AUTHORIZED"=>(),
            _=>return Err(Error::Conflict(format!("launch forbidden from state {state}"))),
        }
        if ack.is_none() {return Err(Error::Conflict("launch authorization missing".into()));}
        let expiry:i64=tx.query_row("SELECT expires_at FROM jobs WHERE id=?1",[job],|r|r.get(0))?;
        if expiry<=at {return Err(Error::Conflict("authorization expired".into()));}
        if expected_catalog!=version {return Err(Error::Conflict("launch catalog revision stale".into()));}
        Self::validate_launch_current(&tx,&p,version,at)?;
        let mut meter_bindings=Vec::with_capacity(p.claims.len());
        for claim in &p.claims {meter_bindings.push(Self::receipt_binding(&tx,&claim.meter_id)?);}
        tx.execute("UPDATE jobs SET state='LAUNCHING',launch_id=?2 WHERE id=?1",params![job,launch_id])?;
        let mut payload=json!({"launch_id":launch_id,"identity":identity,"meter_bindings":meter_bindings,
                              "catalog_version":version,"dispatch_granted":true});
        if let Some(id)=invocation_id {payload["invocation_id"]=json!(id);}
        Self::log(&tx,&format!("launch-intent:{job}"),Some(job),"LAUNCH_INTENT",at,payload)?;
        tx.commit()?;
        Ok(BeginLaunchResult::DispatchGranted(LaunchDispatch{job_id:job.into(),launch_id:launch_id.into()}))
    }

    /// Record a trusted local adapter's exact observation for a prior intent.
    /// This method accepts adapter evidence, not caller-selected outcome labels.
    pub fn observe_launch(&mut self,job:&str,launch_id:&str,observation:&LaunchObservation,at:i64)
        ->Result<RecordLaunchObservationResult>{
        check_id(job,"job")?;check_id(launch_id,"launch")?;
        let (kind,payload)=match observation {
            LaunchObservation::Started{process}=>{
                if process.pid==0 {return Err(Error::Invalid("process identity PID must be nonzero".into()));}
                nonblank(&process.start_token,"process start token")?;
                ("LAUNCH_STARTED_OBSERVED",json!({"launch_id":launch_id,"process":process}))
            }
            LaunchObservation::DefinitelyNotCreated{error_kind,detail}=>{
                check_id(error_kind,"spawn error kind")?;nonblank(detail,"spawn error detail")?;
                ("LAUNCH_NOT_CREATED_OBSERVED",json!({"launch_id":launch_id,"error_kind":error_kind,
                    "detail":detail}))
            }
            LaunchObservation::PermitNotDelivered{invocation_id,detail}=>{
                if invocation_id.len()!=32 || !invocation_id.bytes().all(|c|matches!(c,b'0'..=b'9'|b'a'..=b'f')) {
                    return Err(Error::Invalid("invalid permit invocation identity".into()));
                }
                nonblank(detail,"permit delivery proof detail")?;
                ("LAUNCH_NOT_CREATED_OBSERVED",json!({"launch_id":launch_id,"error_kind":"PermitNotDelivered",
                    "detail":detail,"invocation_id":invocation_id}))
            }
        };
        let event_id=format!("launch-observation:{job}");
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let row:Option<(String,Option<String>)>=tx.query_row(
            "SELECT state,launch_id FROM jobs WHERE id=?1",[job],
            |r|Ok((r.get(0)?,r.get(1)?))).optional()?;
        let (state,prior_launch)=row.ok_or_else(||Error::Invalid("unknown job".into()))?;
        if prior_launch.as_deref()!=Some(launch_id) || !Self::has_launch_intent(&tx,job,launch_id)? {
            return Err(Error::Conflict("observation does not match durable launch intent".into()));
        }
        if let LaunchObservation::PermitNotDelivered{invocation_id,..}=observation {
            let raw:String=tx.query_row("SELECT payload FROM events WHERE id=?1 AND job_id=?2 AND kind='LAUNCH_INTENT'",
                params![format!("launch-intent:{job}"),job],|r|r.get(0))?;
            let intent:Value=serde_json::from_str(&raw)?;
            if intent.get("invocation_id").and_then(Value::as_str)!=Some(invocation_id.as_str()) {
                return Err(Error::Conflict("permit invocation does not match granted intent".into()));
            }
        }
        let prior:Option<(String,String)>=tx.query_row(
            "SELECT kind,payload FROM events WHERE id=?1",[&event_id],
            |r|Ok((r.get(0)?,r.get(1)?))).optional()?;
        if let Some((prior_kind,prior_payload))=prior {
            if prior_kind==kind && serde_json::from_str::<Value>(&prior_payload)?==payload &&
               (state=="RUNNING" || state=="CLOSED") {
                tx.commit()?;return Ok(RecordLaunchObservationResult::Replay);
            }
            return Err(Error::Conflict("launch observation conflicts with prior observation".into()));
        }
        if state!="LAUNCHING" {return Err(Error::Conflict(format!("launch observation forbidden from state {state}")));}
        match observation {
            LaunchObservation::Started{..}=>{
                tx.execute("UPDATE jobs SET state='RUNNING' WHERE id=?1",[job])?;
            }
            LaunchObservation::DefinitelyNotCreated{..}|LaunchObservation::PermitNotDelivered{..}=>{
                tx.execute("UPDATE jobs SET state='CLOSED',outcome='failed' WHERE id=?1",[job])?;
            }
        }
        Self::log(&tx,&event_id,Some(job),kind,at,payload)?;
        tx.commit()?;
        Ok(match observation {
            LaunchObservation::Started{..}=>RecordLaunchObservationResult::Started,
            LaunchObservation::DefinitelyNotCreated{..}|LaunchObservation::PermitNotDelivered{..}=>RecordLaunchObservationResult::DefinitelyNotCreated,
        })
    }

    /// Record wait/reap evidence for the exact process already observed as
    /// started. This records an exit observation only; finalization remains a
    /// separate operation and still holds the reservation until it commits.
    pub fn observe_launch_exit(&mut self,job:&str,launch_id:&str,observation:&LaunchExitObservation,at:i64)
        ->Result<RecordLaunchExitResult>{
        check_id(job,"job")?;check_id(launch_id,"launch")?;
        Self::validate_exit_observation(observation)?;
        let payload=json!({"launch_id":launch_id,"process":observation.process,"status":observation.status});
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let row:Option<(String,Option<String>)>=tx.query_row(
            "SELECT state,launch_id FROM jobs WHERE id=?1",[job],
            |r|Ok((r.get(0)?,r.get(1)?))).optional()?;
        let (state,prior_launch)=row.ok_or_else(||Error::Invalid("unknown job".into()))?;
        if prior_launch.as_deref()!=Some(launch_id) || !Self::has_launch_intent(&tx,job,launch_id)? {
            return Err(Error::Conflict("exit observation does not match durable launch intent".into()));
        }
        let started=Self::started_process(&tx,job,launch_id)?;
        if observation.process!=started {
            return Err(Error::Conflict("exit observation process identity conflicts with started process".into()));
        }
        let prior:Option<(String,String)>=tx.query_row(
            "SELECT kind,payload FROM events WHERE id=?1 AND job_id=?2",params![format!("launch-exit:{job}"),job],
            |r|Ok((r.get(0)?,r.get(1)?))).optional()?;
        if let Some((kind,raw))=prior {
            let recorded=Self::exit_observation(&tx,job,launch_id)?
                .ok_or_else(||Error::Conflict("launch exit event is missing".into()))?;
            if kind=="LAUNCH_EXIT_OBSERVED" && serde_json::from_str::<Value>(&raw)?==payload &&
               recorded==*observation && matches!(state.as_str(),"RUNNING"|"CLOSED") {
                tx.commit()?;
                return Ok(RecordLaunchExitResult::Replay);
            }
            return Err(Error::Conflict("launch exit observation conflicts with prior evidence".into()));
        }
        if state!="RUNNING" {return Err(Error::Conflict(format!("launch exit observation forbidden from state {state}")));}
        Self::log(&tx,&format!("launch-exit:{job}"),Some(job),"LAUNCH_EXIT_OBSERVED",at,payload)?;
        tx.commit()?;
        Ok(RecordLaunchExitResult::Recorded)
    }

    /// Only an idempotent mock adapter is implemented. Never infer an external launch occurred.
    pub fn launch_mock(&mut self,job:&str,launch_id:&str,at:i64) -> Result<String> {
        check_id(job,"job")?;check_id(launch_id,"launch")?;
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let (state,prior,expiry):(String,Option<String>,i64)=tx.query_row(
            "SELECT state,launch_id,expires_at FROM jobs WHERE id=?1",[job],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?)))
            .optional()?.ok_or_else(||Error::Invalid("unknown job".into()))?;
        if state=="RUNNING" && prior.as_deref()==Some(launch_id) {
            tx.commit()?;return Ok("RUNNING_REPLAY".into());
        }
        if state!="AUTHORIZED" {return Err(Error::Conflict(format!("launch forbidden from state {state}")));}
        if expiry<=at {return Err(Error::Conflict("authorization expired".into()));}
        let (proposal,version):(String,i64)=tx.query_row(
            "SELECT proposal,catalog_version FROM jobs WHERE id=?1",[job],
            |r|Ok((r.get(0)?,r.get(1)?)))?;
        let p:Proposal=serde_json::from_str(&proposal)?;
        if p.launch_identity().is_some_and(|identity|identity.attempt_id!=launch_id) {
            return Err(Error::Conflict("mock launch ID must equal the bound attempt ID".into()));
        }
        Self::validate_launch_current(&tx,&p,version,at)?;
        tx.execute("UPDATE jobs SET state='RUNNING',launch_id=?2 WHERE id=?1",params![job,launch_id])?;
        Self::log(&tx,&format!("{job}:launch:{launch_id}"),Some(job),"MOCK_LAUNCH",at,
                  json!({"launch_id":launch_id,"external_provider_launch":false}))?;
        tx.commit()?;
        Ok("MOCK_RUNNING".into())
    }
    pub fn observe_usage(&mut self,id:&str,job:Option<&str>,meter:&str,amount:u64,at:i64,source:&str) -> Result<String> {
        check_id(id,"usage event")?;check_id(meter,"meter")?;nonblank(source,"usage source")?;
        if let Some(job)=job {check_id(job,"job")?;}
        if amount==0 {return Err(Error::Invalid("usage delta must be positive".into()));}
        let n=as_i64(amount,"observed usage")?;
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let selected_meter=Self::meter(&tx,meter)?;
        if let Some(job)=job {
            let proposal:Option<String>=tx.query_row("SELECT proposal FROM jobs WHERE id=?1",[job],|r|r.get(0)).optional()?;
            let proposal=proposal.ok_or_else(||Error::Invalid("unknown observation job".into()))?;
            let p:Proposal=serde_json::from_str(&proposal)?;
            if p.account_id!=selected_meter.account {
                return Err(Error::Invalid("cross-account usage cannot be attributed to this job; record as external".into()));
            }
        }
        let result=Self::record_usage_tx(&tx,id,job,meter,n,at,source)?;
        tx.commit()?;
        Ok(result)
    }
    fn record_usage_tx(tx:&Transaction<'_>,id:&str,job:Option<&str>,meter:&str,n:i64,at:i64,source:&str) -> Result<String> {
        let prior:Option<(Option<String>,String,i64,i64,String)>=tx.query_row(
            "SELECT job_id,meter_id,amount,occurred_at,source FROM usage_events WHERE id=?1",[id],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?))).optional()?;
        if let Some(p)=prior {
            if p==(job.map(str::to_string),meter.to_string(),n,at,source.to_string()) {
                return Ok("USAGE_REPLAY".into());
            }
            return Err(Error::Conflict("same usage event ID with different payload".into()));
        }
        tx.execute("INSERT INTO usage_events(id,job_id,meter_id,amount,occurred_at,source)
                    VALUES (?1,?2,?3,?4,?5,?6)",params![id,job,meter,n,at,source])?;
        Self::log(&tx,&format!("obs:{id}"),job,"USAGE_OBSERVED",at,
                  json!({"meter":meter,"amount":n,"source":source,"event_id":id}))?;
        Ok("USAGE_RECORDED".into())
    }
    /// Record a collector receipt only when its attempt and complete meter
    /// owner/payer/provider/product/period/unit envelope match the durable
    /// launch intent. The ordinary unassigned usage path remains available.
    pub fn observe_usage_receipt(&mut self,receipt:&UsageReceipt)->Result<String>{
        check_id(&receipt.id,"usage receipt")?;
        check_id(&receipt.job_id,"job")?;
        check_id(&receipt.attempt_id,"attempt")?;
        check_id(&receipt.binding.meter_id,"meter")?;
        nonblank(&receipt.source,"usage receipt source")?;
        if receipt.amount==0 || receipt.occurred_at>receipt.received_at {
            return Err(Error::Invalid("usage receipt amount or timestamps are invalid".into()));
        }
        let amount=as_i64(receipt.amount,"receipt amount")?;
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let row:Option<(String,String,Option<String>)>=tx.query_row(
            "SELECT proposal,state,launch_id FROM jobs WHERE id=?1",[&receipt.job_id],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).optional()?;
        let (raw,state,launch)=row.ok_or_else(||Error::Invalid("unknown receipt job".into()))?;
        let proposal:Proposal=serde_json::from_str(&raw)?;
        let identity=proposal.launch_identity().ok_or_else(||Error::Conflict("receipt job has no bound attempt".into()))?;
        if identity.attempt_id!=receipt.attempt_id || launch.as_deref()!=Some(receipt.attempt_id.as_str()) ||
           !matches!(state.as_str(),"RUNNING"|"CLOSED") ||
           !proposal.claims.iter().any(|c|c.meter_id==receipt.binding.meter_id) ||
           !Self::has_launch_intent(&tx,&receipt.job_id,&receipt.attempt_id)? {
            return Err(Error::Conflict("receipt does not match an observed attempt".into()));
        }
        let intent_id=format!("launch-intent:{}",receipt.job_id);
        let (intent_at,intent_raw):(i64,String)=tx.query_row(
            "SELECT at,payload FROM events WHERE id=?1 AND kind='LAUNCH_INTENT'",[&intent_id],
            |r|Ok((r.get(0)?,r.get(1)?)))?;
        if receipt.occurred_at<intent_at || receipt.received_at<intent_at {
            return Err(Error::Conflict("receipt predates its launch intent".into()));
        }
        let intent:Value=serde_json::from_str(&intent_raw)?;
        let bindings:Vec<ReceiptBinding>=serde_json::from_value(intent.get("meter_bindings").cloned()
            .ok_or_else(||Error::Conflict("launch intent lacks meter binding snapshot".into()))?)?;
        if bindings.iter().filter(|b|b.meter_id==receipt.binding.meter_id).count()!=1 ||
           !bindings.iter().any(|binding|binding==&receipt.binding) {
            return Err(Error::Conflict("receipt meter identity differs from launch snapshot".into()));
        }
        let envelope=serde_json::to_value(receipt)?;
        let receipt_event=format!("usage-receipt:{}",receipt.id);
        let old:Option<String>=tx.query_row(
            "SELECT payload FROM events WHERE id=?1 AND job_id=?2 AND kind='USAGE_RECEIPT'",
            params![receipt_event,receipt.job_id],|r|r.get(0)).optional()?;
        if let Some(old)=old {
            let prior:Value=serde_json::from_str(&old)?;
            let usage:Option<(Option<String>,String,i64,i64,String)>=tx.query_row(
                "SELECT job_id,meter_id,amount,occurred_at,source FROM usage_events WHERE id=?1",
                [&receipt.id],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?))).optional()?;
            if prior!=envelope || usage!=Some((Some(receipt.job_id.clone()),receipt.binding.meter_id.clone(),
                amount,receipt.occurred_at,receipt.source.clone())) {
                return Err(Error::Conflict("receipt ID replay changed its envelope".into()));
            }
            tx.commit()?;
            return Ok("USAGE_REPLAY".into());
        }
        let existing:i64=tx.query_row("SELECT EXISTS(SELECT 1 FROM usage_events WHERE id=?1)",
            [&receipt.id],|r|r.get(0))?;
        if existing!=0 {return Err(Error::Conflict("receipt ID already records a different usage event".into()));}
        let result=Self::record_usage_tx(&tx,&receipt.id,Some(&receipt.job_id),&receipt.binding.meter_id,
            amount,receipt.occurred_at,&receipt.source)?;
        Self::log(&tx,&receipt_event,Some(&receipt.job_id),"USAGE_RECEIPT",receipt.received_at,envelope)?;
        tx.commit()?;
        Ok(result)
    }
    pub fn provider_report(&mut self,id:&str,meter:&str,used:u64,complete_through:Option<i64>,at:i64,source:&str)->Result<String> {
        check_id(id,"provider report")?;check_id(meter,"meter")?;nonblank(source,"provider source")?;
        let used=as_i64(used,"provider usage")?;
        if complete_through.is_some_and(|t|t>at) {return Err(Error::Invalid("future report coverage".into()));}
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        Self::meter(&tx,meter)?;
        let existing:Option<(String,i64,Option<i64>,i64,String)>=tx.query_row(
            "SELECT meter_id,used,complete_through,observed_at,source FROM provider_reports WHERE id=?1",
            [id],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?))).optional()?;
        if let Some(prior)=existing {
            if prior==(meter.to_string(),used,complete_through,at,source.to_string()) {
                tx.commit()?;return Ok("REPORT_REPLAY".into());
            }
            return Err(Error::Conflict("report event ID reused".into()));
        }
        let prior:Option<(i64,i64,Option<i64>)>=tx.query_row(
            "SELECT used,observed_at,complete_through FROM provider_reports WHERE meter_id=?1
             ORDER BY observed_at DESC,rowid DESC LIMIT 1",[meter],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).optional()?;
        if let Some((old,old_at,old_coverage))=prior {
            if at<old_at || used<old || (old_coverage.is_some() && complete_through<old_coverage) {
                return Err(Error::Conflict("stale or decreasing provider report requires attributed correction".into()));
            }
        }
        tx.execute("INSERT INTO provider_reports(id,meter_id,used,complete_through,observed_at,source)
                    VALUES (?1,?2,?3,?4,?5,?6)",params![id,meter,used,complete_through,at,source])?;
        Self::log(&tx,&format!("report:{id}"),None,"PROVIDER_REPORTED",at,
                  json!({"meter":meter,"reported_used":used,"complete_through":complete_through,
                         "source":source,"report_id":id}))?;
        tx.commit()?;
        Ok("PROVIDER_RECORDED".into())
    }
    pub fn finalize(&mut self,job:&str,outcome:&str,at:i64)->Result<String>{
        check_id(job,"job")?;
        if !["completed","failed","cancelled","interrupted"].contains(&outcome) {
            return Err(Error::Invalid("unsupported terminal outcome".into()));
        }
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let previous:Option<(String,Option<String>,Option<String>)>=tx.query_row(
            "SELECT state,outcome,launch_id FROM jobs WHERE id=?1",[job],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).optional()?;
        let (state,old,launch_id)=previous.ok_or_else(||Error::Invalid("unknown job".into()))?;
        if state=="LAUNCHING" {
            return Err(Error::Conflict("launch outcome unknown; reconciliation required before finalization".into()));
        }
        if state=="CLOSED" {
            if old.as_deref()==Some(outcome) {tx.commit()?;return Ok("CLOSED_REPLAY".into());}
            return Err(Error::Conflict("terminal outcome already recorded".into()));
        }
        if !matches!(state.as_str(),"RESERVED"|"AUTHORIZED"|"RUNNING") {
            return Err(Error::Conflict(format!("finalization forbidden from state {state}")));
        }
        if state=="RESERVED" && outcome!="cancelled" {
            return Err(Error::Conflict("unlaunched reservation can only be cancelled".into()));
        }
        if state=="AUTHORIZED" && !["cancelled","interrupted"].contains(&outcome) {
            return Err(Error::Conflict("authorized but unlaunched job cannot claim completion".into()));
        }
        if state=="RUNNING" {
            let launch=launch_id.as_deref().ok_or_else(||Error::Conflict("running job lacks launch identity".into()))?;
            let mut stmt=tx.prepare("SELECT id,kind,payload FROM events WHERE job_id=?1 AND kind IN ('LAUNCH_INTENT','MOCK_LAUNCH') ORDER BY rowid LIMIT 3")?;
            let profiles=stmt.query_map([job],|r|Ok((r.get::<_,String>(0)?,r.get::<_,String>(1)?,r.get::<_,String>(2)?)))?
                .collect::<rusqlite::Result<Vec<_>>>()?;
            drop(stmt);
            if profiles.len()!=1 {
                return Err(Error::Conflict("running job has missing or mixed launch profile evidence".into()));
            }
            let (profile_id,profile_kind,profile_payload)=profiles.into_iter().next().unwrap();
            if profile_kind=="LAUNCH_INTENT" {
                let parsed:Value=serde_json::from_str(&profile_payload)?;
                if profile_id!=format!("launch-intent:{job}") || parsed.get("launch_id").and_then(Value::as_str)!=Some(launch) ||
                   parsed.get("dispatch_granted").and_then(Value::as_bool)!=Some(true) {
                    return Err(Error::Conflict("running job has conflicting launch intent evidence".into()));
                }
                if Self::exit_observation(&tx,job,launch)?.is_none() {
                    return Err(Error::Conflict("intent-backed running job requires observed process exit before finalization".into()));
                }
            } else if profile_kind=="MOCK_LAUNCH" {
                if profile_id!=format!("{job}:launch:{launch}") ||
                    !serde_json::from_str::<Value>(&profile_payload).ok().is_some_and(|v|
                        v.get("launch_id").and_then(Value::as_str)==Some(launch) &&
                        v.get("external_provider_launch").and_then(Value::as_bool)==Some(false)) {
                    return Err(Error::Conflict("running job has unsupported launch profile".into()));
                }
            } else {
                return Err(Error::Conflict("running job has unsupported launch profile".into()));
            }
        }
        tx.execute("UPDATE jobs SET state='CLOSED',outcome=?2 WHERE id=?1",params![job,outcome])?;
        Self::log(&tx,&format!("{job}:final:{outcome}"),Some(job),"FINALIZED",at,json!({"outcome":outcome}))?;
        tx.commit()?;
        Ok("CLOSED".into())
    }
    /// Abandon an exact, still-unlaunched bound attempt. Unlike finalize,
    /// this operation can never close a running/launching job even if an
    /// independent caller wins the admission race or the process exits.
    /// It deliberately does not revalidate launch eligibility: revocation
    /// must not prevent releasing an abandoned, unspent reservation.
    pub fn cancel_unlaunched(&mut self,job:&str,identity:&LaunchIdentity,at:i64)->Result<String>{
        check_id(job,"job")?;
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let row:Option<(String,Option<String>,Option<String>,String)>=tx.query_row(
            "SELECT state,outcome,launch_id,proposal FROM jobs WHERE id=?1",[job],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?))).optional()?;
        let (state,outcome,launch_id,raw)=row.ok_or_else(||Error::Invalid("unknown job".into()))?;
        let p:Proposal=serde_json::from_str(&raw)?;
        if p.job_id!=job || p.launch_identity().as_ref()!=Some(identity) {
            return Err(Error::Conflict("cancellation identity outside reserved attempt".into()));
        }
        let effects:i64=tx.query_row(
            "SELECT COUNT(*) FROM events WHERE job_id=?1 AND kind IN ('LAUNCH_INTENT','MOCK_LAUNCH','LAUNCH_STARTED_OBSERVED','LAUNCH_NOT_CREATED_OBSERVED','LAUNCH_EXIT_OBSERVED')",
            [job],|r|r.get(0))?;
        if launch_id.is_some() || effects!=0 {
            return Err(Error::Conflict("launch intent or effect exists; cancellation requires reconciliation".into()));
        }
        let event_id=format!("{job}:final:cancelled");
        let payload=json!({"outcome":"cancelled","profile":"exact_unlaunched_cancellation","identity":identity});
        if state=="CLOSED" {
            let old:Option<(String,String)>=tx.query_row("SELECT kind,payload FROM events WHERE id=?1 AND job_id=?2",
                params![event_id,job],|r|Ok((r.get(0)?,r.get(1)?))).optional()?;
            if outcome.as_deref()==Some("cancelled") &&
               old.is_some_and(|(kind,raw)|kind=="FINALIZED" && serde_json::from_str::<Value>(&raw).ok().as_ref()==Some(&payload)) {
                tx.commit()?;return Ok("CLOSED_REPLAY".into());
            }
            return Err(Error::Conflict("job has a different terminal disposition".into()));
        }
        if !matches!(state.as_str(),"RESERVED"|"AUTHORIZED") || outcome.is_some() {
            return Err(Error::Conflict(format!("unlaunched cancellation forbidden from state {state}")));
        }
        tx.execute("UPDATE jobs SET state='CLOSED',outcome='cancelled' WHERE id=?1",[job])?;
        Self::log(&tx,&event_id,Some(job),"FINALIZED",at,payload)?;
        tx.commit()?;
        Ok("CLOSED".into())
    }

    pub fn expire_unlaunched(&mut self,at:i64)->Result<usize>{
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let mut stmt=tx.prepare("SELECT id FROM jobs WHERE state IN ('RESERVED','AUTHORIZED') AND expires_at<=?1")?;
        let jobs:Vec<String>=stmt.query_map([at],|r|r.get(0))?.collect::<rusqlite::Result<_>>()?;
        drop(stmt);
        for job in &jobs {
            tx.execute("UPDATE jobs SET state='EXPIRED',outcome='expired' WHERE id=?1",[job])?;
            Self::log(&tx,&format!("{job}:expired"),Some(job),"EXPIRED",at,json!({}))?;
        }
        tx.commit()?;
        Ok(jobs.len())
    }
    pub fn job(&self,id:&str)->Result<Value>{
        check_id(id,"job")?;
        let row:Option<JobRow>=self.db.query_row(
            "SELECT proposal,state,catalog_version,expires_at,ack_id,launch_id,outcome FROM jobs WHERE id=?1",
            [id],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?,r.get(5)?,r.get(6)?))).optional()?;
        let (p,state,revision,expiry,ack,launch,outcome)=row.ok_or_else(||Error::Invalid("unknown job".into()))?;
        let mut q=self.db.prepare(
            "SELECT c.meter_id,c.amount,COALESCE(SUM(u.amount),0)
             FROM claims c LEFT JOIN usage_events u ON u.job_id=c.job_id AND u.meter_id=c.meter_id
             WHERE c.job_id=?1 GROUP BY c.meter_id,c.amount ORDER BY c.meter_id")?;
        let charges:Vec<Value>=q.query_map([id],|r|{
            let meter:String=r.get(0)?;let reserved:i64=r.get(1)?;let observed:i64=r.get(2)?;
            Ok(json!({"meter":meter,"reserved":reserved,"observed":observed,
                      "overrun":(observed-reserved).max(0),"unspent":(reserved-observed).max(0)}))
        })?.collect::<rusqlite::Result<_>>()?;
        Ok(json!({"job_id":id,"proposal":serde_json::from_str::<Value>(&p)?,"state":state,
                  "catalog_version":revision,"expires_at":expiry,"ack_id":ack,
                  "launch_id":launch,"outcome":outcome,"meters":charges}))
    }

    /// Build a compact, read-only projection from one coherent SQLite snapshot.
    /// It contains no forecast/transcript, no mutable history arrays, and no
    /// dispatch or recovery token. Present process liveness is always UNKNOWN.
    pub fn resume_view(&self,id:&str)->Result<ResumeView>{
        check_id(id,"job")?;
        let tx=self.db.unchecked_transaction()?;
        let row:Option<(String,String,i64,Option<String>,Option<String>,Option<String>,String)>=tx.query_row(
            "SELECT proposal,state,catalog_version,launch_id,outcome,ack_id,id FROM jobs WHERE id=?1",[id],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?,r.get(5)?,r.get(6)?))).optional()?;
        let (proposal_raw,state_raw,job_revision,launch_id,outcome,ack_id,stored_id)=
            row.ok_or_else(||Error::Invalid("unknown job".into()))?;
        if stored_id!=id {return Err(Error::Conflict("job identity mismatch in resume view".into()));}
        let proposal:Proposal=serde_json::from_str(&proposal_raw)?;
        if proposal.job_id!=id {return Err(Error::Conflict("proposal identity mismatch in resume view".into()));}
        let current_revision:i64=tx.query_row("SELECT value FROM meta WHERE key='catalog_version'",[],|r|r.get(0))?;
        let state=match state_raw.as_str(){
            "RESERVED"=>RecordedJobState::Reserved,
            "AUTHORIZED"=>RecordedJobState::Authorized,
            "LAUNCHING"=>RecordedJobState::Launching,
            "RUNNING"=>RecordedJobState::Running,
            "CLOSED"=>RecordedJobState::Closed,
            "EXPIRED"=>RecordedJobState::Expired,
            _=>return Err(Error::Conflict(format!("unsupported recorded job state {state_raw}"))),
        };

        // Fetch only the finite event kinds that define the launch profile and
        // terminal interpretation. Never load unbounded event/transcript arrays.
        let mut stmt=tx.prepare(
            "SELECT id,kind,at,payload FROM events WHERE job_id=?1 AND kind IN
             ('AUTHORIZED','LAUNCH_INTENT','LAUNCH_STARTED_OBSERVED','LAUNCH_NOT_CREATED_OBSERVED',
              'LAUNCH_EXIT_OBSERVED','MOCK_LAUNCH','FINALIZED','EXPIRED') ORDER BY rowid LIMIT 8")?;
        let rows=stmt.query_map([id],|r|Ok((r.get::<_,String>(0)?,r.get::<_,String>(1)?,
                                           r.get::<_,i64>(2)?,r.get::<_,String>(3)?)))?;
        let mut events=Vec::new();
        for row in rows {
            let (event_id,kind,recorded_at,payload_raw)=row?;
            let payload:Value=serde_json::from_str(&payload_raw)?;
            events.push(ResumeEvent{
                pointer:ResumeEvidencePointer{event_id,kind,recorded_at,
                    payload_sha256:format!("{:x}",Sha256::digest(payload_raw.as_bytes()))},
                payload,
            });
        }
        drop(stmt);
        if events.len()>=8 {return Err(Error::Conflict("resume evidence exceeds bounded interpretation".into()));}
        let authorized=resume_event(&events,"AUTHORIZED")?;
        if ack_id.is_some()!=authorized.is_some() || authorized.is_some_and(|event|
            event.payload.get("ack_id").and_then(Value::as_str)!=ack_id.as_deref() ||
            event.payload.get("catalog_version").and_then(Value::as_i64)!=Some(job_revision)) {
            return Err(Error::Conflict("authorization event disagrees with recorded job".into()));
        }
        let intent=resume_event(&events,"LAUNCH_INTENT")?;
        let started=resume_event(&events,"LAUNCH_STARTED_OBSERVED")?;
        let not_created=resume_event(&events,"LAUNCH_NOT_CREATED_OBSERVED")?;
        let exited=resume_event(&events,"LAUNCH_EXIT_OBSERVED")?;
        let mock=resume_event(&events,"MOCK_LAUNCH")?;
        let finalized=resume_event(&events,"FINALIZED")?;
        let expired=resume_event(&events,"EXPIRED")?;
        if intent.is_some() && mock.is_some() || started.is_some() && not_created.is_some() ||
           exited.is_some() && (started.is_none() || not_created.is_some() || mock.is_some()) ||
           finalized.is_some() && expired.is_some() {
            return Err(Error::Conflict("conflicting launch profile evidence".into()));
        }
        if let Some(event)=intent {
            if event.payload.get("dispatch_granted").and_then(Value::as_bool)!=Some(true) ||
               event.payload.get("catalog_version").and_then(Value::as_i64)!=Some(job_revision) {
                return Err(Error::Conflict("launch intent evidence does not match reserved decision".into()));
            }
        }
        if let Some(event)=mock {
            if event.payload.get("external_provider_launch").and_then(Value::as_bool)!=Some(false) {
                return Err(Error::Conflict("mock launch evidence has unsupported profile".into()));
            }
        }
        if let Some(event)=started {
            let process=&event.payload["process"];
            if process.get("pid").and_then(Value::as_u64).unwrap_or(0)==0 ||
               process.get("start_token").and_then(Value::as_str).is_none_or(str::is_empty) {
                return Err(Error::Conflict("started observation lacks process evidence".into()));
            }
        }
        if let Some(event)=exited {
            let launch=launch_id.as_deref().ok_or_else(||Error::Conflict("exit observation lacks recorded launch ID".into()))?;
            let start=started.ok_or_else(||Error::Conflict("exit observation lacks started process evidence".into()))?;
            if !event_launch_matches(event,launch) || !event_launch_matches(start,launch) {
                return Err(Error::Conflict("exit observation conflicts with launch identity".into()));
            }
            let process:ProcessIdentity=serde_json::from_value(event.payload.get("process").cloned()
                .ok_or_else(||Error::Conflict("exit observation lacks process identity".into()))?)?;
            let status:ProcessExitStatus=serde_json::from_value(event.payload.get("status").cloned()
                .ok_or_else(||Error::Conflict("exit observation lacks wait status".into()))?)?;
            let started_process:ProcessIdentity=serde_json::from_value(start.payload.get("process").cloned()
                .ok_or_else(||Error::Conflict("started observation lacks process identity".into()))?)?;
            Self::validate_exit_observation(&LaunchExitObservation{process:process.clone(),status})
                .map_err(|e|Error::Conflict(format!("invalid exit evidence: {e}")))?;
            if process!=started_process {
                return Err(Error::Conflict("exit observation process differs from started process".into()));
            }
        }
        if let Some(event)=not_created {
            if event.payload.get("error_kind").and_then(Value::as_str).is_none_or(str::is_empty) ||
               event.payload.get("detail").and_then(Value::as_str).is_none_or(str::is_empty) {
                return Err(Error::Conflict("non-creation observation lacks failure evidence".into()));
            }
        }
        if let Some(event)=finalized {
            if event.payload.get("outcome").and_then(Value::as_str)!=outcome.as_deref() {
                return Err(Error::Conflict("terminal evidence disagrees with recorded outcome".into()));
            }
        }

        let (profile,launch_pointer,outcome_pointer,next)=match state {
            RecordedJobState::Reserved=>{
                if ack_id.is_some() || launch_id.is_some() || outcome.is_some() || intent.is_some() || started.is_some() ||
                   not_created.is_some() || exited.is_some() || mock.is_some() || finalized.is_some() || expired.is_some() {
                    return Err(Error::Conflict("reserved job has incompatible launch evidence".into()));
                }
                (ResumeLaunchProfile::Unlaunched,None,None,AdvisoryNextStep::AuthorizeOrCancel)
            }
            RecordedJobState::Authorized=>{
                if ack_id.is_none() || authorized.is_none() || launch_id.is_some() || outcome.is_some() || intent.is_some() || started.is_some() ||
                   not_created.is_some() || exited.is_some() || mock.is_some() || finalized.is_some() || expired.is_some() {
                    return Err(Error::Conflict("authorized job has incompatible launch evidence".into()));
                }
                let next=if job_revision==current_revision {
                    AdvisoryNextStep::BeginLaunch
                } else {
                    AdvisoryNextStep::ReconcileAdmission
                };
                (ResumeLaunchProfile::Unlaunched,None,None,next)
            }
            RecordedJobState::Launching=>{
                let launch=launch_id.as_deref().ok_or_else(||Error::Conflict("LAUNCHING job lacks launch ID".into()))?;
                if authorized.is_none() || intent.is_none_or(|event|!event_launch_matches(event,launch)) || started.is_some() ||
                   not_created.is_some() || exited.is_some() || mock.is_some() || finalized.is_some() || expired.is_some() || outcome.is_some() {
                    return Err(Error::Conflict("LAUNCHING job has missing or incompatible intent evidence".into()));
                }
                (ResumeLaunchProfile::Intent,Some(intent.unwrap().pointer.clone()),None,
                 AdvisoryNextStep::ObserveOrReconcileLaunch)
            }
            RecordedJobState::Running=>{
                let launch=launch_id.as_deref().ok_or_else(||Error::Conflict("RUNNING job lacks launch ID".into()))?;
                if authorized.is_none() {return Err(Error::Conflict("RUNNING job lacks authorization evidence".into()));}
                if let Some(event)=intent {
                    if !event_launch_matches(event,launch) || started.is_none_or(|observation|!event_launch_matches(observation,launch)) ||
                       not_created.is_some() || mock.is_some() || finalized.is_some() || expired.is_some() || outcome.is_some() {
                        return Err(Error::Conflict("intent-backed RUNNING state lacks matching start evidence".into()));
                    }
                    let observation=exited.unwrap_or(started.unwrap());
                    let next=if exited.is_some(){AdvisoryNextStep::FinalizeObservedExit}
                        else{AdvisoryNextStep::ObserveProcessOrCompletion};
                    (ResumeLaunchProfile::Intent,Some(event.pointer.clone()),Some(observation.pointer.clone()),next)
                } else if let Some(event)=mock {
                    if !event_launch_matches(event,launch) || started.is_some() || not_created.is_some() ||
                       exited.is_some() || finalized.is_some() || expired.is_some() || outcome.is_some() {
                        return Err(Error::Conflict("mock RUNNING state has incompatible evidence".into()));
                    }
                    (ResumeLaunchProfile::Mock,Some(event.pointer.clone()),None,
                     AdvisoryNextStep::ObserveMockLifecycle)
                } else {
                    return Err(Error::Conflict("RUNNING job has no interpretable launch profile".into()));
                }
            }
            RecordedJobState::Closed=>{
                let terminal=outcome.as_deref().ok_or_else(||Error::Conflict("CLOSED job lacks outcome".into()))?;
                if !["completed","failed","cancelled","interrupted"].contains(&terminal) || expired.is_some() {
                    return Err(Error::Conflict("CLOSED job has unsupported terminal evidence".into()));
                }
                if let Some(event)=intent {
                    let launch=launch_id.as_deref().ok_or_else(||Error::Conflict("intent-backed CLOSED job lacks launch ID".into()))?;
                    if authorized.is_none() || !event_launch_matches(event,launch) || mock.is_some() {
                        return Err(Error::Conflict("CLOSED intent profile conflicts with launch evidence".into()));
                    }
                    if let Some(failed)=not_created {
                        if !event_launch_matches(failed,launch) || started.is_some() || exited.is_some() || finalized.is_some() || terminal!="failed" {
                            return Err(Error::Conflict("non-creation outcome conflicts with terminal state".into()));
                        }
                        (ResumeLaunchProfile::Intent,Some(event.pointer.clone()),Some(failed.pointer.clone()),
                         AdvisoryNextStep::NoNewDispatch)
                    } else {
                        let start=started.ok_or_else(||Error::Conflict("CLOSED intent profile lacks start observation".into()))?;
                        let _exit=exited.ok_or_else(||Error::Conflict("CLOSED intent profile lacks process exit evidence".into()))?;
                        let final_event=finalized.ok_or_else(||Error::Conflict("CLOSED intent profile lacks finalization evidence".into()))?;
                        if !event_launch_matches(start,launch) {
                            return Err(Error::Conflict("start observation conflicts with launch ID".into()));
                        }
                        (ResumeLaunchProfile::Intent,Some(event.pointer.clone()),Some(final_event.pointer.clone()),
                         AdvisoryNextStep::NoNewDispatch)
                    }
                } else if let Some(event)=mock {
                    let launch=launch_id.as_deref().ok_or_else(||Error::Conflict("mock CLOSED job lacks launch ID".into()))?;
                    let final_event=finalized.ok_or_else(||Error::Conflict("mock CLOSED job lacks finalization evidence".into()))?;
                    if authorized.is_none() || !event_launch_matches(event,launch) || started.is_some() || not_created.is_some() || exited.is_some() {
                        return Err(Error::Conflict("mock CLOSED state has incompatible launch evidence".into()));
                    }
                    (ResumeLaunchProfile::Mock,Some(event.pointer.clone()),Some(final_event.pointer.clone()),
                     AdvisoryNextStep::NoNewDispatch)
                } else {
                    let final_event=finalized.ok_or_else(||Error::Conflict("unlaunched CLOSED job lacks finalization evidence".into()))?;
                    if launch_id.is_some() || started.is_some() || not_created.is_some() || exited.is_some() {
                        return Err(Error::Conflict("unlaunched CLOSED job has launch evidence".into()));
                    }
                    if !["cancelled","interrupted"].contains(&terminal) ||
                       terminal=="interrupted" && authorized.is_none() {
                        return Err(Error::Conflict("unlaunched CLOSED outcome is unsupported by recorded authorization".into()));
                    }
                    (ResumeLaunchProfile::Unlaunched,None,Some(final_event.pointer.clone()),
                     AdvisoryNextStep::NoNewDispatch)
                }
            }
            RecordedJobState::Expired=>{
                let event=expired.ok_or_else(||Error::Conflict("EXPIRED job lacks expiry evidence".into()))?;
                if event.payload.as_object().is_none_or(|payload|!payload.is_empty()) ||
                   outcome.as_deref()!=Some("expired") || launch_id.is_some() || intent.is_some() ||
                   started.is_some() || not_created.is_some() || exited.is_some() || mock.is_some() || finalized.is_some() {
                    return Err(Error::Conflict("EXPIRED job has incompatible evidence".into()));
                }
                (ResumeLaunchProfile::Unlaunched,None,Some(event.pointer.clone()),AdvisoryNextStep::NoNewDispatch)
            }
        };
        let view=ResumeView{
            job_id:id.into(),account_id:proposal.account_id,project_id:proposal.project_id,
            environment_id:proposal.environment_id,state,profile,
            job_catalog_revision:job_revision,current_catalog_revision:current_revision,
            launch_id,outcome,present_liveness:PresentLiveness::Unknown,
            evidence:ResumeEvidence{launch:launch_pointer,outcome:outcome_pointer},
            advisory_next_step:next,
        };
        tx.commit()?;
        Ok(view)
    }

    pub fn event_log(&self,job:Option<&str>)->Result<Vec<Value>>{
        let sql=if job.is_some() {
            "SELECT id,job_id,kind,at,payload FROM events WHERE job_id=?1 ORDER BY at,rowid"
        } else {
            "SELECT id,job_id,kind,at,payload FROM events ORDER BY at,rowid"
        };
        let mut stmt=self.db.prepare(sql)?;
        let decode=|r:&rusqlite::Row<'_>|->rusqlite::Result<(String,Option<String>,String,i64,String)>{
            Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?))
        };
        let records:Vec<_>=if let Some(job)=job {
            stmt.query_map([job],decode)?.collect::<rusqlite::Result<_>>()?
        } else {
            stmt.query_map([],decode)?.collect::<rusqlite::Result<_>>()?
        };
        records.into_iter().map(|(id,job,kind,at,payload)|Ok(json!({
            "event_id":id,"job_id":job,"kind":kind,"at":at,
            "payload":serde_json::from_str::<Value>(&payload)?
        }))).collect()
    }

    /// Authenticated collector records lifecycle facts. This records observations,
    /// not inferred productive time or a verified provider bill.
    pub fn observe_lifecycle(&mut self,id:&str,job:&str,kind:&str,at:i64,subject:&str,details:Value)->Result<String>{
        check_id(id,"lifecycle event")?;
        check_id(job,"job")?;
        check_id(subject,"subject")?;
        const ALLOWED:&[&str]=&["ENV_STARTED","ENV_STOPPED","AGENT_STARTED","AGENT_STOPPED",
            "WAIT_STARTED","WAIT_STOPPED","PROVIDER_PAUSED","PROVIDER_RESUMED",
            "LAUNCH_FAILED","PROVISIONING_STARTED","PROVISIONING_ENDED"];
        if !ALLOWED.contains(&kind) {return Err(Error::Invalid("unsupported lifecycle observation".into()));}
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let exists:bool=tx.query_row("SELECT EXISTS(SELECT 1 FROM jobs WHERE id=?1)",[job],|r|r.get(0))?;
        if !exists {return Err(Error::Invalid("unknown lifecycle job".into()));}
        let payload=json!({"subject":subject,"details":details});
        let prior:Option<(Option<String>,String,i64,String)>=tx.query_row(
            "SELECT job_id,kind,at,payload FROM events WHERE id=?1",[id],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?))).optional()?;
        if let Some((j,k,t,v))=prior {
            if j.as_deref()==Some(job) && k==kind && t==at && v==serde_json::to_string(&payload)? {
                tx.commit()?;return Ok("LIFECYCLE_REPLAY".into());
            }
            return Err(Error::Conflict("lifecycle event ID reused".into()));
        }
        Self::log(&tx,id,Some(job),kind,at,payload)?;
        tx.commit()?;
        Ok("LIFECYCLE_RECORDED".into())
    }
    /// Derived intervals are *only* computed for matched starts/stops; lost events
    /// produce unknown intervals rather than fabricated idle/provider fault time.
    pub fn timeline(&self,job:&str)->Result<Value>{
        let events=self.event_log(Some(job))?;
        let mut open=std::collections::HashMap::<(String,String),i64>::new();
        let mut seconds=std::collections::BTreeMap::<String,i64>::new();
        let mut anomalies=Vec::<String>::new();
        for ev in events {
            let kind=ev["kind"].as_str().unwrap_or("");
            let at=ev["at"].as_i64().unwrap_or(0);
            let subject=ev["payload"]["subject"].as_str().unwrap_or("");
            let (family,start)=match kind {
                "ENV_STARTED"=>("environment",true),"ENV_STOPPED"=>("environment",false),
                "AGENT_STARTED"=>("agent",true),"AGENT_STOPPED"=>("agent",false),
                "WAIT_STARTED"=>("waiting",true),"WAIT_STOPPED"=>("waiting",false),
                "PROVISIONING_STARTED"=>("provisioning",true),"PROVISIONING_ENDED"=>("provisioning",false),
                _=>continue
            };
            let key=(family.to_string(),subject.to_string());
            if start {
                if open.insert(key.clone(),at).is_some() {
                    anomalies.push(format!("duplicate start {}:{}",family,subject));
                }
            } else if let Some(from)=open.remove(&key) {
                if at<from {anomalies.push(format!("negative interval {}:{}",family,subject));continue;}
                let v=seconds.entry(family.to_string()).or_default();
                *v=checked_add(*v,at-from,"timeline")?;
            } else {anomalies.push(format!("unmatched stop {}:{}",family,subject));}
        }
        for ((family,subject),_) in open {anomalies.push(format!("open interval {family}:{subject}"));}
        Ok(json!({"job_id":job,"observed_interval_seconds":seconds,
                  "incomplete_or_ambiguous":!anomalies.is_empty(),"anomalies":anomalies,
                  "note":"Agent intervals may overlap; totals are not a partition of environment lifetime"}))
    }
    pub fn reconcile(&mut self, at:i64)->Result<Value>{
        let balances=self.balances(at)?;
        let deficits:Vec<_>=balances.iter().filter(|b|b.available<0).map(|b|json!({
            "meter":b.meter_id,"deficit":-b.available,"status":"overcommitted_or_overconsumed"
        })).collect();
        let stale:Vec<_>=balances.iter().filter(|b|!b.fresh).map(|b|b.meter_id.clone()).collect();
        Ok(json!({"balances":balances,"deficits":deficits,"stale_meters":stale,
                  "settlement":"NOT_ESTABLISHED_BY_LOCAL_LEDGER"}))
    }
}
