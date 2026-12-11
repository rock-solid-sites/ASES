package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"reflect"
	"strings"
	"testing"
)

func fixture(t *testing.T) (string, string) {
	t.Helper()
	root := t.TempDir()
	git := func(args ...string) string {
		t.Helper()
		c := exec.Command("git", append([]string{"-C", root}, args...)...)
		b, e := c.CombinedOutput()
		if e != nil {
			t.Fatalf("git: %v %s", e, b)
		}
		return strings.TrimSpace(string(b))
	}
	git("init", "-q")
	git("config", "user.name", "test")
	git("config", "user.email", "test@example.invalid")
	for p, s := range map[string]string{"skills/current/README.md": "# Skills\n- `compact-prompt/SKILL.md` — prompt\n- `second-skill/SKILL.md` — second\n- `third-skill/SKILL.md` — third\n- `fourth-skill/SKILL.md` — fourth\n- `fifth-skill/SKILL.md` — fifth\n", "skills/current/compact-prompt/SKILL.md": "---\nversion: 1.2.1\n---\nCurrent method\n", "skills/current/second-skill/SKILL.md": "---\nversion: 1.0.0\n---\nSecond method\n", "skills/current/third-skill/SKILL.md": "---\nversion: 1.0.0\n---\nThird method\n", "skills/current/fourth-skill/SKILL.md": "---\nversion: 1.0.0\n---\nFourth method\n", "skills/current/fifth-skill/SKILL.md": "---\nversion: 1.0.0\n---\nFifth method\n", "evidence.md": "# Evidence\nold result\nphysical limit\n", "large.md": strings.Repeat("x", maxBlob+1)} {
		f := filepath.Join(root, p)
		if err := os.MkdirAll(filepath.Dir(f), 0700); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(f, []byte(s), 0600); err != nil {
			t.Fatal(err)
		}
	}
	git("add", ".")
	git("commit", "-qm", "fixture")
	rev := git("rev-parse", "HEAD")
	if err := os.WriteFile(filepath.Join(root, "evidence.md"), []byte("modified worktree\n"), 0600); err != nil {
		t.Fatal(err)
	}
	return root, rev
}
func valid(rev string) Packet {
	return Packet{Question: "What is established?", Outcome: "Scoped result", Stop: "Evidence exhausted", Destination: "Existing research record", Checkpoint: rev, SkillRevision: rev, Skills: []Skill{{Name: "compact-prompt", Disposition: "read-apply"}}, Evidence: []Source{{Revision: rev, Path: "evidence.md", First: 2, Last: 3, Kind: "limit", Applicability: "Only this model"}}, Checks: "State scope and limits", Capabilities: "Lean unqualified", Authority: "No execution authorized", Assumptions: "Physical timing unresolved"}
}
func TestPrepare(t *testing.T) {
	root, rev := fixture(t)
	r := prepare(root, valid(rev))
	if r.Preparation != "mechanically-checked" || len(r.Issues) != 0 || len(r.Evidence) != 1 || r.Evidence[0].Text != "old result\nphysical limit" || r.Execution != "not-authorized-by-console" {
		t.Fatalf("%+v", r)
	}
	if r.Skills[0].Blob == "" {
		t.Fatal("missing skill identity")
	}
}
func TestFailures(t *testing.T) {
	root, rev := fixture(t)
	cases := map[string]func(*Packet){"mutable ref": func(p *Packet) { p.Evidence[0].Revision = "HEAD" }, "wrong path": func(p *Packet) { p.Evidence[0].Path = "../evidence.md" }, "missing path": func(p *Packet) { p.Evidence[0].Path = "absent.md" }, "bad range": func(p *Packet) { p.Evidence[0].Last = 4 }, "overlong range": func(p *Packet) { p.Evidence[0].Last = 100 }, "big blob": func(p *Packet) { p.Evidence[0].Path = "large.md" }, "no skills": func(p *Packet) { p.Skills = nil }, "unlisted skill": func(p *Packet) { p.Skills[0].Name = "old" }, "skill not read": func(p *Packet) { p.Skills[0].Disposition = "reference" }, "duplicate skill": func(p *Packet) { p.Skills = append(p.Skills, p.Skills[0]) }, "missing scope": func(p *Packet) { p.Evidence[0].Applicability = "" }, "missing stop": func(p *Packet) { p.Stop = "" }, "missing baseline": func(p *Packet) { p.SkillRevision = "main" }, "invalid checkpoint": func(p *Packet) { p.Checkpoint = "HEAD" }, "no evidence": func(p *Packet) { p.Evidence = nil }}
	for name, change := range cases {
		t.Run(name, func(t *testing.T) {
			p := valid(rev)
			change(&p)
			r := prepare(root, p)
			if r.Preparation != "blocked" || len(r.Issues) == 0 || r.Execution != "not-authorized-by-console" {
				t.Fatalf("%+v", r)
			}
		})
	}
}
func TestDecode(t *testing.T) {
	b, _ := json.Marshal(valid(strings.Repeat("a", 40)))
	if _, e := decode(b); e != nil {
		t.Fatal(e)
	}
	for _, s := range []string{`{"unknown":true}`, `{} {}`, strings.Repeat(" ", maxManifest+1)} {
		if _, e := decode([]byte(s)); e == nil {
			t.Fatalf("accepted invalid packet")
		}
	}
}

func strPtr(s string) *string { return &s }
func intPtr(n int) *int       { return &n }

var skillNames = []string{"compact-prompt", "second-skill", "third-skill", "fourth-skill", "fifth-skill"}

func selectedSkills(n int) []Skill {
	s := make([]Skill, n)
	for i := range s {
		s[i] = Skill{Name: skillNames[i], Disposition: "read-apply"}
	}
	return s
}

func setField(p *Packet, name, value string) {
	switch name {
	case "Question":
		p.Question = value
	case "Outcome":
		p.Outcome = value
	case "Stop":
		p.Stop = value
	case "Destination":
		p.Destination = value
	case "Checkpoint":
		p.Checkpoint = value
	case "SkillRevision":
		p.SkillRevision = value
	case "Checks":
		p.Checks = value
	case "Capabilities":
		p.Capabilities = value
	case "Authority":
		p.Authority = value
	case "Assumptions":
		p.Assumptions = value
	}
}

func withoutTask(r Report) Report { r.Task = Packet{}; return r }

func TestCompiledProfiles(t *testing.T) {
	want := map[string]profile{
		profileResearcher: {Name: profileResearcher, Required: []string{"Question", "Outcome", "Stop", "Destination", "Checkpoint", "Checks", "Capabilities", "Authority", "Assumptions"}, EvidenceKinds: []string{"finding", "counterexample", "limit", "method"}, MaxSkills: 8, MaxEvidence: 12},
		profileBuilder:    {Name: profileBuilder, Required: []string{"Question", "Outcome", "Stop", "Destination", "Checkpoint", "Checks", "Capabilities", "Authority"}, EvidenceKinds: []string{"method", "finding", "limit"}, MaxSkills: 4, MaxEvidence: 8},
		profileAuditor:    {Name: profileAuditor, Required: []string{"Question", "Outcome", "Stop", "Destination", "Checkpoint", "Checks", "Authority", "Assumptions"}, EvidenceKinds: []string{"finding", "counterexample", "limit"}, MaxSkills: 3, MaxEvidence: 6},
	}
	if len(profiles) != len(want) {
		t.Fatalf("compiled profiles: %d", len(profiles))
	}
	for name, w := range want {
		if got := profiles[name]; !reflect.DeepEqual(got, w) {
			t.Fatalf("%s: %+v", name, got)
		}
	}
}

func TestResearcherProfileEquivalence(t *testing.T) {
	root, rev := fixture(t)
	p := valid(rev)
	p.Skills = selectedSkills(5) // researcher accepts 5; builder (4) and auditor (3) would not.
	implicit := prepare(root, p)
	p.Profile = strPtr(profileResearcher)
	explicit := prepare(root, p)
	if implicit.Profile != profileResearcher || explicit.Profile != profileResearcher {
		t.Fatalf("profile receipt: %q %q", implicit.Profile, explicit.Profile)
	}
	if !reflect.DeepEqual(withoutTask(implicit), withoutTask(explicit)) {
		t.Fatalf("implicit %+v\nexplicit %+v", implicit, explicit)
	}
	if implicit.Preparation != "mechanically-checked" || len(implicit.Issues) != 0 || implicit.Execution != "not-authorized-by-console" {
		t.Fatalf("%+v", implicit)
	}
}

func TestRoleProfiles(t *testing.T) {
	root, rev := fixture(t)
	cases := []struct {
		name, missing, present, badKind, goodKind string
		maxSkills, maxEvidence                   int
	}{
		{profileBuilder, "Capabilities", "Assumptions", "counterexample", "method", 4, 8},
		{profileAuditor, "Assumptions", "Capabilities", "method", "counterexample", 3, 6},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			p := valid(rev)
			p.Profile = strPtr(c.name)
			r := prepare(root, p)
			if r.Preparation != "mechanically-checked" || r.Profile != c.name || len(r.Overrides) != 0 || r.Execution != "not-authorized-by-console" {
				t.Fatalf("%+v", r)
			}
			q := valid(rev)
			q.Profile = strPtr(c.name)
			setField(&q, c.missing, "")
			if r := prepare(root, q); r.Preparation != "blocked" {
				t.Fatalf("missing %s accepted: %+v", c.missing, r)
			}
			q = valid(rev)
			q.Profile = strPtr(c.name)
			setField(&q, c.present, "")
			if r := prepare(root, q); r.Preparation != "mechanically-checked" {
				t.Fatalf("unrequired %s rejected: %+v", c.present, r)
			}
			q = valid(rev)
			q.Profile = strPtr(c.name)
			q.Evidence[0].Kind = c.badKind
			if r := prepare(root, q); r.Preparation != "blocked" {
				t.Fatalf("kind %s accepted: %+v", c.badKind, r)
			}
			q = valid(rev)
			q.Profile = strPtr(c.name)
			q.Evidence[0].Kind = c.goodKind
			if r := prepare(root, q); r.Preparation != "mechanically-checked" {
				t.Fatalf("kind %s rejected: %+v", c.goodKind, r)
			}
			q = valid(rev)
			q.Profile = strPtr(c.name)
			q.Skills = selectedSkills(c.maxSkills)
			if r := prepare(root, q); r.Preparation != "mechanically-checked" {
				t.Fatalf("%d distinct skills rejected: %+v", len(q.Skills), r)
			}
			q.Skills = selectedSkills(c.maxSkills + 1)
			if r := prepare(root, q); r.Preparation != "blocked" || !strings.Contains(strings.Join(r.Issues, ","), fmt.Sprintf("select 1–%d applicable skills", c.maxSkills)) {
				t.Fatalf("%d distinct skills accepted: %+v", len(q.Skills), r)
			}
			q = valid(rev)
			q.Profile = strPtr(c.name)
			q.Evidence = make([]Source, c.maxEvidence+1)
			for i := range q.Evidence {
				q.Evidence[i] = valid(rev).Evidence[0]
			}
			if r := prepare(root, q); r.Preparation != "blocked" {
				t.Fatalf("%d ranges accepted: %+v", len(q.Evidence), r)
			}
			q = valid(rev)
			q.Profile = strPtr(c.name)
			q.Evidence = make([]Source, c.maxEvidence)
			for i := range q.Evidence {
				q.Evidence[i] = valid(rev).Evidence[0]
			}
			if r := prepare(root, q); r.Preparation != "mechanically-checked" {
				t.Fatalf("%d ranges rejected: %+v", len(q.Evidence), r)
			}
		})
	}
}

func TestOverrideApplied(t *testing.T) {
	root, rev := fixture(t)
	base := valid(rev)
	base.Profile = strPtr(profileBuilder)
	base.Overrides = []Override{{
		RuleID:      "R-1",
		Scope:       "assignment:console-profile-test",
		Authority:   "Coordinator narrowed this assignment within its grant",
		Required:    RequiredOverride{Add: []string{"Assumptions"}, Remove: []string{"Capabilities"}},
		Evidence:    EvidenceOverride{Remove: []string{"method"}},
		MaxSkills:   intPtr(2),
		MaxEvidence: intPtr(4),
	}}
	blocked := base
	blocked.Assumptions = ""
	if r := prepare(root, blocked); r.Preparation != "blocked" {
		t.Fatalf("added requirement not applied: %+v", r)
	}
	ok := base
	ok.Capabilities = ""
	r := prepare(root, ok)
	if r.Preparation != "mechanically-checked" || len(r.Overrides) != 1 {
		t.Fatalf("%+v", r)
	}
	receipt := r.Overrides[0]
	applied := strings.Join(receipt.Applied, ",")
	if receipt.RuleID != "R-1" || receipt.Scope != "assignment:console-profile-test" || receipt.Authority == "" || !strings.Contains(applied, "required-remove:Capabilities") || !strings.Contains(applied, "required-add:Assumptions") || !strings.Contains(applied, "max-skills:2") {
		t.Fatalf("%+v", receipt)
	}
	kind := valid(rev)
	kind.Profile = strPtr(profileBuilder)
	kind.Overrides = base.Overrides
	kind.Evidence[0].Kind = "method"
	if r := prepare(root, kind); r.Preparation != "blocked" {
		t.Fatalf("removed kind accepted: %+v", r)
	}
	over := base
	over.Evidence = make([]Source, 5)
	for i := range over.Evidence {
		over.Evidence[i] = base.Evidence[0]
	}
	if r := prepare(root, over); r.Preparation != "blocked" || !strings.Contains(strings.Join(r.Issues, ","), "1–4") {
		t.Fatalf("lowered evidence limit not applied: %+v", r)
	}
	plain := valid(rev)
	plain.Profile = strPtr(profileBuilder)
	plain.Evidence = over.Evidence
	if r := prepare(root, plain); r.Preparation != "mechanically-checked" {
		t.Fatalf("builder base rejected five ranges: %+v", r)
	}
}

func TestOverrideAddOnlyRequiresAuthority(t *testing.T) {
	root, rev := fixture(t)
	p := valid(rev)
	p.Profile = strPtr(profileBuilder)
	p.Overrides = []Override{{RuleID: "R-add", Scope: "assignment", Required: RequiredOverride{Add: []string{"Assumptions"}}}}
	if r := prepare(root, p); r.Preparation != "blocked" || len(r.Overrides) != 0 {
		t.Fatalf("add without authority accepted: %+v", r)
	}
	p.Overrides[0].Authority = "Coordinator added a required field"
	r := prepare(root, p)
	if r.Preparation != "mechanically-checked" || len(r.Overrides) != 1 || r.Overrides[0].Authority == "" || !strings.Contains(strings.Join(r.Overrides[0].Applied, ","), "required-add:Assumptions") {
		t.Fatalf("%+v", r)
	}
}

func TestOverrideLimitBoundaries(t *testing.T) {
	root, rev := fixture(t)
	for _, n := range []int{1, 4} {
		p := valid(rev)
		p.Profile = strPtr(profileBuilder)
		p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", MaxSkills: intPtr(n)}}
		r := prepare(root, p)
		if r.Preparation != "mechanically-checked" {
			t.Fatalf("MaxSkills %d: %+v", n, r)
		}
		applied := strings.Join(r.Overrides[0].Applied, ",")
		if n == 4 && strings.Contains(applied, "max-skills") {
			t.Fatalf("non-lowering limit receipted: %+v", r.Overrides[0])
		}
		if n == 1 && !strings.Contains(applied, "max-skills:1") {
			t.Fatalf("lowering limit not receipted: %+v", r.Overrides[0])
		}
	}
}

func TestUnknownRequiredFieldRejected(t *testing.T) {
	root, rev := fixture(t)
	p := valid(rev)
	p.Profile = strPtr(profileBuilder)
	p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", Required: RequiredOverride{Add: []string{"Nope"}}}}
	r := prepare(root, p)
	if r.Preparation != "blocked" || len(r.Overrides) != 0 || !strings.Contains(strings.Join(r.Issues, ","), "unknown required field Nope") {
		t.Fatalf("%+v", r)
	}
}

func TestLoweredSkillLimit(t *testing.T) {
	root, rev := fixture(t)
	p := valid(rev)
	p.Profile = strPtr(profileBuilder)
	p.Overrides = []Override{
		{RuleID: "R-lower", Scope: "s", Authority: "a", MaxSkills: intPtr(2)},
		{RuleID: "R-nolower", Scope: "s", Authority: "a", MaxSkills: intPtr(3)},
	}
	p.Skills = selectedSkills(3)
	r := prepare(root, p)
	if r.Preparation != "blocked" || !strings.Contains(strings.Join(r.Issues, ","), "select 1–2 applicable skills") {
		t.Fatalf("%+v", r)
	}
	if len(r.Overrides) != 2 || !strings.Contains(strings.Join(r.Overrides[0].Applied, ","), "max-skills:2") || strings.Contains(strings.Join(r.Overrides[1].Applied, ","), "max-skills") {
		t.Fatalf("%+v", r.Overrides)
	}
	p.Skills = selectedSkills(2)
	if r := prepare(root, p); r.Preparation != "mechanically-checked" {
		t.Fatalf("%+v", r)
	}
}

func TestOverrideRejections(t *testing.T) {
	root, rev := fixture(t)
	base := func() Packet {
		p := valid(rev)
		p.Profile = strPtr(profileBuilder)
		return p
	}
	cases := map[string]func(*Packet){
		"unknown profile":          func(p *Packet) { p.Profile = strPtr("nope") },
		"empty profile":            func(p *Packet) { p.Profile = strPtr("") },
		"mutable checkpoint":       func(p *Packet) { p.Checkpoint = "HEAD" },
		"mutable skill revision":   func(p *Packet) { p.SkillRevision = "main" },
		"duplicate rule id":        func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a"}, {RuleID: "R", Scope: "s", Authority: "a"}} },
		"empty rule id":            func(p *Packet) { p.Overrides = []Override{{Scope: "s", Authority: "a"}} },
		"empty scope":              func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Authority: "a"}} },
		"add without authority":    func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Required: RequiredOverride{Add: []string{"Assumptions"}}}} },
		"remove non-required":      func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", Required: RequiredOverride{Remove: []string{"Assumptions"}}}} },
		"remove evidence twice":    func(p *Packet) { p.Overrides = []Override{{RuleID: "R1", Scope: "s", Authority: "a", Evidence: EvidenceOverride{Remove: []string{"method"}}}, {RuleID: "R2", Scope: "s", Authority: "a", Evidence: EvidenceOverride{Remove: []string{"method"}}}} },
		"field added and removed":  func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", Required: RequiredOverride{Add: []string{"Checks"}, Remove: []string{"Checks"}}}} },
		"evidence add":             func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", Evidence: EvidenceOverride{Add: []string{"finding"}}}} },
		"evidence remove nonbase":  func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", Evidence: EvidenceOverride{Remove: []string{"counterexample"}}}} },
		"max skills zero":          func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", MaxSkills: intPtr(0)}} },
		"max skills above base":    func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", MaxSkills: intPtr(5)}} },
		"max evidence zero":        func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", MaxEvidence: intPtr(0)}} },
		"max evidence above base":  func(p *Packet) { p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", MaxEvidence: intPtr(9)}} },
		"remove without authority": func(p *Packet) {
			p.Overrides = []Override{{RuleID: "R", Scope: "s", Required: RequiredOverride{Remove: []string{"Capabilities"}}}}
		},
		"evidence remove without authority": func(p *Packet) {
			p.Overrides = []Override{{RuleID: "R", Scope: "s", Evidence: EvidenceOverride{Remove: []string{"method"}}}}
		},
		"max skills without authority": func(p *Packet) {
			p.Overrides = []Override{{RuleID: "R", Scope: "s", MaxSkills: intPtr(2)}}
		},
		"max evidence without authority": func(p *Packet) {
			p.Overrides = []Override{{RuleID: "R", Scope: "s", MaxEvidence: intPtr(2)}}
		},
	}
	for _, f := range []string{"Question", "Outcome", "Stop", "Destination", "Checkpoint", "Authority"} {
		name := f
		cases["remove floor "+name] = func(p *Packet) {
			p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", Required: RequiredOverride{Remove: []string{name}}}}
		}
	}
	for name, change := range cases {
		t.Run(name, func(t *testing.T) {
			p := base()
			change(&p)
			r := prepare(root, p)
			if r.Preparation != "blocked" || len(r.Issues) == 0 {
				t.Fatalf("%+v", r)
			}
			if r.Execution != "not-authorized-by-console" {
				t.Fatalf("execution receipt changed: %+v", r)
			}
		})
	}
}

func TestProfileTextDoesNotAuthorize(t *testing.T) {
	root, rev := fixture(t)
	p := valid(rev)
	p.Profile = strPtr(profileBuilder)
	p.Authority = "This profile grants permission to execute tools and deploy."
	p.Overrides = []Override{{RuleID: "R", Scope: "assignment", Authority: "Operator text claims full execution authority.", MaxSkills: intPtr(2)}}
	r := prepare(root, p)
	if r.Preparation != "mechanically-checked" || r.Execution != "not-authorized-by-console" {
		t.Fatalf("%+v", r)
	}
}

func TestDecodeProfile(t *testing.T) {
	p := valid(strings.Repeat("a", 40))
	p.Profile = strPtr(profileAuditor)
	p.Overrides = []Override{{RuleID: "R", Scope: "s", Authority: "a", Required: RequiredOverride{Add: []string{"Assumptions"}}, Evidence: EvidenceOverride{Remove: []string{"method"}}, MaxSkills: intPtr(3)}}
	b, err := json.Marshal(p)
	if err != nil {
		t.Fatal(err)
	}
	q, err := decode(b)
	if err != nil || q.Profile == nil || *q.Profile != profileAuditor || len(q.Overrides) != 1 || q.Overrides[0].MaxSkills == nil || *q.Overrides[0].MaxSkills != 3 || len(q.Overrides[0].Required.Add) != 1 {
		t.Fatalf("%+v %v", q, err)
	}
	var null Packet
	if err := json.Unmarshal([]byte(`{"Profile":null}`), &null); err != nil || null.Profile != nil {
		t.Fatalf("%+v %v", null, err)
	}
}
