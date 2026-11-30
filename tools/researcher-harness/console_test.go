package main

import (
	"encoding/json"
	"os"
	"os/exec"
	"path/filepath"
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
	for p, s := range map[string]string{"skills/current/README.md": "# Skills\n- `compact-prompt/SKILL.md` — prompt\n", "skills/current/compact-prompt/SKILL.md": "---\nversion: 1.2.1\n---\nCurrent method\n", "evidence.md": "# Evidence\nold result\nphysical limit\n", "large.md": strings.Repeat("x", maxBlob+1)} {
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
