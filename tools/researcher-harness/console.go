// Read-only, local preparation checks. This is not an admission or execution boundary.
package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/url"
	"os"
	"os/exec"
	"path"
	"regexp"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

const maxBlob = 1 << 20
const maxManifest = 32 << 10
const maxExcerpt = 8 << 10
const maxEvidence = 24 << 10

var sha = regexp.MustCompile(`^[0-9a-f]{40}$`)
var skillName = regexp.MustCompile(`^[a-z][a-z0-9-]{0,79}$`)

type Skill struct {
	Name        string
	Disposition string
}
type Source struct {
	Revision, Path      string
	First, Last         int
	Kind, Applicability string
}
type Packet struct {
	Question, Outcome, Stop, Destination, Checkpoint, SkillRevision string
	Skills                                                          []Skill
	Evidence                                                        []Source
	Checks, Capabilities, Authority, Assumptions                    string
}
type SkillReceipt struct{ Name, Disposition, Revision, Blob string }
type Excerpt struct {
	Source
	Blob, Text string
}
type Report struct {
	Preparation, Execution, Limits string
	Task                           Packet
	IndexBlob                      string
	Skills                         []SkillReceipt
	Evidence                       []Excerpt
	Issues                         []string
}

func decode(data []byte) (Packet, error) {
	var p Packet
	if len(data) > maxManifest {
		return p, fmt.Errorf("packet exceeds byte cap")
	}
	if !utf8.Valid(data) {
		return p, fmt.Errorf("packet is not UTF-8")
	}
	d := json.NewDecoder(bytes.NewReader(data))
	d.DisallowUnknownFields()
	if err := d.Decode(&p); err != nil {
		return p, err
	}
	if err := d.Decode(new(any)); err != io.EOF {
		return p, fmt.Errorf("expected one JSON object")
	}
	return p, nil
}

func git(root string, args ...string) ([]byte, error) {
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, "git", append([]string{"--no-replace-objects", "-C", root}, args...)...)
	cmd.Env = append(os.Environ(), "GIT_NO_LAZY_FETCH=1", "GIT_TERMINAL_PROMPT=0", "GIT_OPTIONAL_LOCKS=0")
	// Caller supplies a trusted local Git environment. No hooks, checkout or fetch requested.
	b, e := cmd.Output()
	if e != nil {
		return nil, fmt.Errorf("git %s failed: %w", args[0], e)
	}
	return b, nil
}
func commit(root, rev string) error {
	if !sha.MatchString(rev) {
		return fmt.Errorf("full lowercase 40-hex commit required")
	}
	b, e := git(root, "cat-file", "-t", rev)
	if e != nil {
		return e
	}
	if string(b) != "commit\n" {
		return fmt.Errorf("not a commit")
	}
	return nil
}
func blob(root, rev, p string) (string, string, error) {
	if e := commit(root, rev); e != nil {
		return "", "", e
	}
	if p == "." || p == "" || len(p) > 512 || strings.HasPrefix(p, "/") || path.Clean(p) != p || strings.HasPrefix(p, "../") || p == ".." || strings.ContainsAny(p, "\\\x00\r\n\t") {
		return "", "", fmt.Errorf("invalid repository-relative path")
	}
	entry, e := git(root, "ls-tree", "-z", rev, "--", ":(literal)"+p)
	if e != nil {
		return "", "", e
	}
	meta, tail, ok := strings.Cut(string(entry), "\t")
	f := strings.Fields(meta)
	if !ok || tail != p+"\x00" || len(f) != 3 || (f[0] != "100644" && f[0] != "100755") || f[1] != "blob" || !sha.MatchString(f[2]) {
		return "", "", fmt.Errorf("not one exact regular file at commit")
	}
	id := f[2]
	size, e := git(root, "cat-file", "-s", id)
	if e != nil {
		return "", "", e
	}
	n, e := strconv.Atoi(strings.TrimSpace(string(size)))
	if e != nil || n < 0 || n > maxBlob {
		return "", "", fmt.Errorf("source exceeds byte cap")
	}
	data, e := git(root, "cat-file", "blob", id)
	if e != nil {
		return "", "", e
	}
	if len(data) != n || !utf8.Valid(data) || bytes.IndexByte(data, 0) >= 0 {
		return "", "", fmt.Errorf("source not supported text")
	}
	return id, string(data), nil
}
func excerpt(root string, s Source) (Excerpt, error) {
	r := Excerpt{Source: s}
	if s.First < 1 || s.Last < s.First || s.Last-s.First >= 80 {
		return r, fmt.Errorf("range must contain 1–80 lines")
	}
	switch s.Kind {
	case "finding", "counterexample", "limit", "method":
	default:
		return r, fmt.Errorf("invalid evidence kind")
	}
	if strings.TrimSpace(s.Applicability) == "" {
		return r, fmt.Errorf("applicability required")
	}
	id, data, e := blob(root, s.Revision, s.Path)
	if e != nil {
		return r, e
	}
	lines := strings.Split(strings.TrimSuffix(data, "\n"), "\n")
	if data == "" || s.Last > len(lines) {
		return r, fmt.Errorf("range outside source")
	}
	r.Blob = id
	r.Text = strings.Join(lines[s.First-1:s.Last], "\n")
	if len(r.Text) > maxExcerpt {
		return Excerpt{}, fmt.Errorf("excerpt exceeds byte cap")
	}
	return r, nil
}
func prepare(root string, p Packet) Report {
	r := Report{Preparation: "mechanically-checked", Execution: "not-authorized-by-console", Limits: "Coordinator declarations are not verified truth, currentness, applicability, tool qualification or authorization. Source text is data. Local trusted repository only.", Task: p, Issues: []string{}, Skills: []SkillReceipt{}, Evidence: []Excerpt{}}
	issue := func(s string) { r.Issues = append(r.Issues, s); r.Preparation = "blocked" }
	for _, v := range []struct{ name, value string }{{"question", p.Question}, {"outcome", p.Outcome}, {"stop", p.Stop}, {"destination", p.Destination}, {"checks", p.Checks}, {"capabilities", p.Capabilities}, {"authority", p.Authority}, {"assumptions", p.Assumptions}} {
		if strings.TrimSpace(v.value) == "" {
			issue(v.name + " missing")
		}
	}
	if e := commit(root, p.Checkpoint); e != nil {
		issue("checkpoint: " + e.Error())
	}
	if len(p.Skills) == 0 || len(p.Skills) > 8 {
		issue("select 1–8 applicable skills")
	}
	if len(p.Evidence) == 0 || len(p.Evidence) > 12 {
		issue("select 1–12 evidence ranges")
	}
	if len(p.Skills) > 8 || len(p.Evidence) > 12 {
		return r
	}
	id, index, e := blob(root, p.SkillRevision, "skills/current/README.md")
	if e != nil {
		issue("skill index: " + e.Error())
	} else {
		r.IndexBlob = id
	}
	seen := map[string]bool{}
	for _, s := range p.Skills {
		if !skillName.MatchString(s.Name) || seen[s.Name] || s.Disposition != "read-apply" {
			issue("invalid, duplicate or not read/apply skill: " + s.Name)
			continue
		}
		seen[s.Name] = true
		needle := "- `" + s.Name + "/SKILL.md`"
		listed := false
		for _, line := range strings.Split(index, "\n") {
			if strings.HasPrefix(line, needle) {
				listed = true
				break
			}
		}
		if !listed {
			issue("skill not listed at baseline: " + s.Name)
			continue
		}
		id, _, e := blob(root, p.SkillRevision, "skills/current/"+s.Name+"/SKILL.md")
		if e != nil {
			issue("skill: " + e.Error())
			continue
		}
		r.Skills = append(r.Skills, SkillReceipt{s.Name, s.Disposition, p.SkillRevision, id})
	}
	total := 0
	for _, s := range p.Evidence {
		x, e := excerpt(root, s)
		if e != nil {
			issue("evidence " + s.Path + ": " + e.Error())
			continue
		}
		total += len(x.Text)
		if total > maxEvidence {
			issue("combined excerpts exceed byte cap")
			break
		}
		r.Evidence = append(r.Evidence, x)
	}
	return r
}
func run(args []string, w io.Writer) int {
	if len(args) != 2 {
		fmt.Fprintln(w, "usage: console REPO_ROOT PACKET.json")
		return 64
	}
	f, e := os.Open(args[1])
	if e != nil {
		fmt.Fprintln(w, e)
		return 66
	}
	defer f.Close()
	b, e := io.ReadAll(io.LimitReader(f, maxManifest+1))
	if e != nil {
		fmt.Fprintln(w, e)
		return 66
	}
	p, e := decode(b)
	if e != nil {
		fmt.Fprintln(w, e)
		return 65
	}
	r := prepare(args[0], p)
	enc := json.NewEncoder(w)
	enc.SetIndent("", "  ")
	if e := enc.Encode(r); e != nil {
		return 74
	}
	if r.Preparation == "blocked" {
		return 2
	}
	return 0
}

const maxHits = 12

var digestRE = regexp.MustCompile(`^[0-9a-f]{64}// Read-only, local preparation checks. This is not an admission or execution boundary.
package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/url"
	"os"
	"os/exec"
	"path"
	"regexp"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

const maxBlob = 1 << 20
const maxManifest = 32 << 10
const maxExcerpt = 8 << 10
const maxEvidence = 24 << 10

var sha = regexp.MustCompile(`^[0-9a-f]{40}$`)
var skillName = regexp.MustCompile(`^[a-z][a-z0-9-]{0,79}$`)

type Skill struct {
	Name        string
	Disposition string
}
type Source struct {
	Revision, Path      string
	First, Last         int
	Kind, Applicability string
}
type Packet struct {
	Question, Outcome, Stop, Destination, Checkpoint, SkillRevision string
	Skills                                                          []Skill
	Evidence                                                        []Source
	Checks, Capabilities, Authority, Assumptions                    string
}
type SkillReceipt struct{ Name, Disposition, Revision, Blob string }
type Excerpt struct {
	Source
	Blob, Text string
}
type Report struct {
	Preparation, Execution, Limits string
	Task                           Packet
	IndexBlob                      string
	Skills                         []SkillReceipt
	Evidence                       []Excerpt
	Issues                         []string
}

func decode(data []byte) (Packet, error) {
	var p Packet
	if len(data) > maxManifest {
		return p, fmt.Errorf("packet exceeds byte cap")
	}
	if !utf8.Valid(data) {
		return p, fmt.Errorf("packet is not UTF-8")
	}
	d := json.NewDecoder(bytes.NewReader(data))
	d.DisallowUnknownFields()
	if err := d.Decode(&p); err != nil {
		return p, err
	}
	if err := d.Decode(new(any)); err != io.EOF {
		return p, fmt.Errorf("expected one JSON object")
	}
	return p, nil
}

func git(root string, args ...string) ([]byte, error) {
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, "git", append([]string{"--no-replace-objects", "-C", root}, args...)...)
	cmd.Env = append(os.Environ(), "GIT_NO_LAZY_FETCH=1", "GIT_TERMINAL_PROMPT=0", "GIT_OPTIONAL_LOCKS=0")
	// Caller supplies a trusted local Git environment. No hooks, checkout or fetch requested.
	b, e := cmd.Output()
	if e != nil {
		return nil, fmt.Errorf("git %s failed: %w", args[0], e)
	}
	return b, nil
}
func commit(root, rev string) error {
	if !sha.MatchString(rev) {
		return fmt.Errorf("full lowercase 40-hex commit required")
	}
	b, e := git(root, "cat-file", "-t", rev)
	if e != nil {
		return e
	}
	if string(b) != "commit\n" {
		return fmt.Errorf("not a commit")
	}
	return nil
}
func blob(root, rev, p string) (string, string, error) {
	if e := commit(root, rev); e != nil {
		return "", "", e
	}
	if p == "." || p == "" || len(p) > 512 || strings.HasPrefix(p, "/") || path.Clean(p) != p || strings.HasPrefix(p, "../") || p == ".." || strings.ContainsAny(p, "\\\x00\r\n\t") {
		return "", "", fmt.Errorf("invalid repository-relative path")
	}
	entry, e := git(root, "ls-tree", "-z", rev, "--", ":(literal)"+p)
	if e != nil {
		return "", "", e
	}
	meta, tail, ok := strings.Cut(string(entry), "\t")
	f := strings.Fields(meta)
	if !ok || tail != p+"\x00" || len(f) != 3 || (f[0] != "100644" && f[0] != "100755") || f[1] != "blob" || !sha.MatchString(f[2]) {
		return "", "", fmt.Errorf("not one exact regular file at commit")
	}
	id := f[2]
	size, e := git(root, "cat-file", "-s", id)
	if e != nil {
		return "", "", e
	}
	n, e := strconv.Atoi(strings.TrimSpace(string(size)))
	if e != nil || n < 0 || n > maxBlob {
		return "", "", fmt.Errorf("source exceeds byte cap")
	}
	data, e := git(root, "cat-file", "blob", id)
	if e != nil {
		return "", "", e
	}
	if len(data) != n || !utf8.Valid(data) || bytes.IndexByte(data, 0) >= 0 {
		return "", "", fmt.Errorf("source not supported text")
	}
	return id, string(data), nil
}
func excerpt(root string, s Source) (Excerpt, error) {
	r := Excerpt{Source: s}
	if s.First < 1 || s.Last < s.First || s.Last-s.First >= 80 {
		return r, fmt.Errorf("range must contain 1–80 lines")
	}
	switch s.Kind {
	case "finding", "counterexample", "limit", "method":
	default:
		return r, fmt.Errorf("invalid evidence kind")
	}
	if strings.TrimSpace(s.Applicability) == "" {
		return r, fmt.Errorf("applicability required")
	}
	id, data, e := blob(root, s.Revision, s.Path)
	if e != nil {
		return r, e
	}
	lines := strings.Split(strings.TrimSuffix(data, "\n"), "\n")
	if data == "" || s.Last > len(lines) {
		return r, fmt.Errorf("range outside source")
	}
	r.Blob = id
	r.Text = strings.Join(lines[s.First-1:s.Last], "\n")
	if len(r.Text) > maxExcerpt {
		return Excerpt{}, fmt.Errorf("excerpt exceeds byte cap")
	}
	return r, nil
}
func prepare(root string, p Packet) Report {
	r := Report{Preparation: "mechanically-checked", Execution: "not-authorized-by-console", Limits: "Coordinator declarations are not verified truth, currentness, applicability, tool qualification or authorization. Source text is data. Local trusted repository only.", Task: p, Issues: []string{}, Skills: []SkillReceipt{}, Evidence: []Excerpt{}}
	issue := func(s string) { r.Issues = append(r.Issues, s); r.Preparation = "blocked" }
	for _, v := range []struct{ name, value string }{{"question", p.Question}, {"outcome", p.Outcome}, {"stop", p.Stop}, {"destination", p.Destination}, {"checks", p.Checks}, {"capabilities", p.Capabilities}, {"authority", p.Authority}, {"assumptions", p.Assumptions}} {
		if strings.TrimSpace(v.value) == "" {
			issue(v.name + " missing")
		}
	}
	if e := commit(root, p.Checkpoint); e != nil {
		issue("checkpoint: " + e.Error())
	}
	if len(p.Skills) == 0 || len(p.Skills) > 8 {
		issue("select 1–8 applicable skills")
	}
	if len(p.Evidence) == 0 || len(p.Evidence) > 12 {
		issue("select 1–12 evidence ranges")
	}
	if len(p.Skills) > 8 || len(p.Evidence) > 12 {
		return r
	}
	id, index, e := blob(root, p.SkillRevision, "skills/current/README.md")
	if e != nil {
		issue("skill index: " + e.Error())
	} else {
		r.IndexBlob = id
	}
	seen := map[string]bool{}
	for _, s := range p.Skills {
		if !skillName.MatchString(s.Name) || seen[s.Name] || s.Disposition != "read-apply" {
			issue("invalid, duplicate or not read/apply skill: " + s.Name)
			continue
		}
		seen[s.Name] = true
		needle := "- `" + s.Name + "/SKILL.md`"
		listed := false
		for _, line := range strings.Split(index, "\n") {
			if strings.HasPrefix(line, needle) {
				listed = true
				break
			}
		}
		if !listed {
			issue("skill not listed at baseline: " + s.Name)
			continue
		}
		id, _, e := blob(root, p.SkillRevision, "skills/current/"+s.Name+"/SKILL.md")
		if e != nil {
			issue("skill: " + e.Error())
			continue
		}
		r.Skills = append(r.Skills, SkillReceipt{s.Name, s.Disposition, p.SkillRevision, id})
	}
	total := 0
	for _, s := range p.Evidence {
		x, e := excerpt(root, s)
		if e != nil {
			issue("evidence " + s.Path + ": " + e.Error())
			continue
		}
		total += len(x.Text)
		if total > maxEvidence {
			issue("combined excerpts exceed byte cap")
			break
		}
		r.Evidence = append(r.Evidence, x)
	}
	return r
}
func run(args []string, w io.Writer) int {
	if len(args) != 2 {
		fmt.Fprintln(w, "usage: console REPO_ROOT PACKET.json")
		return 64
	}
	f, e := os.Open(args[1])
	if e != nil {
		fmt.Fprintln(w, e)
		return 66
	}
	defer f.Close()
	b, e := io.ReadAll(io.LimitReader(f, maxManifest+1))
	if e != nil {
		fmt.Fprintln(w, e)
		return 66
	}
	p, e := decode(b)
	if e != nil {
		fmt.Fprintln(w, e)
		return 65
	}
	r := prepare(args[0], p)
	enc := json.NewEncoder(w)
	enc.SetIndent("", "  ")
	if e := enc.Encode(r); e != nil {
		return 74
	}
	if r.Preparation == "blocked" {
		return 2
	}
	return 0
}
)
var words = regexp.MustCompile(`[\pL\pN_]+`)

type IndexHit struct{ ID, Title, URI, Digest string }
type IndexExport struct {
	Query     string
	Hits      []IndexHit
	Truncated bool
}
type Candidate struct {
	ID, Title, Path, Revision, Blob, Status, Reason, Text string
	First, Last                                           int
}
type Discovery struct {
	Query, Revision, Assessment string
	Truncated                   bool
	Candidates                  []Candidate
}

func decodeIndex(data []byte) (IndexExport, error) {
	var e IndexExport
	if len(data) > maxManifest || !utf8.Valid(data) {
		return e, fmt.Errorf("invalid export size or encoding")
	}
	d := json.NewDecoder(bytes.NewReader(data))
	d.DisallowUnknownFields()
	if err := d.Decode(&e); err != nil {
		return e, err
	}
	if err := d.Decode(new(any)); err != io.EOF {
		return e, fmt.Errorf("expected one JSON object")
	}
	if len(e.Hits) > maxHits || len(e.Query) > 512 || len(words.FindAllString(e.Query, -1)) == 0 {
		return e, fmt.Errorf("invalid query or hit count")
	}
	seen := map[string]bool{}
	for _, h := range e.Hits {
		if h.ID == "" || seen[h.ID] || !digestRE.MatchString(h.Digest) || h.Title == "" {
			return e, fmt.Errorf("invalid or duplicate index hit")
		}
		seen[h.ID] = true
	}
	return e, nil
}
func indexPath(raw string) (string, error) {
	u, e := url.Parse(raw)
	if e != nil || u.Scheme != "https" || u.Host != "github.com" || u.User != nil || u.RawQuery != "" || u.Fragment != "" || u.ForceQuery {
		return "", fmt.Errorf("not an ASES index source URL")
	}
	const prefix = "/rock-solid-sites/ASES/blob/main/"
	if !strings.HasPrefix(u.Path, prefix) {
		return "", fmt.Errorf("not an ASES main-path index reference")
	}
	p := strings.TrimPrefix(u.Path, prefix)
	if !strings.HasSuffix(p, ".md") {
		return "", fmt.Errorf("not a Markdown source")
	}
	return p, nil // exact regular-file/path checks remain in blob().
}
func normalizedDigest(text string) string {
	// Python Path.read_text uses universal-newline translation. Compare its
	// digest convention, not a Git object ID. Excerpts retain committed text.
	normalized := strings.ReplaceAll(strings.ReplaceAll(text, "\r\n", "\n"), "\r", "\n")
	sum := sha256.Sum256([]byte(normalized))
	return hex.EncodeToString(sum[:])
}
func candidateRange(text, query string) (first, last int, excerpt string) {
	terms := words.FindAllString(strings.ToLower(query), -1)
	lines := strings.Split(strings.TrimSuffix(text, "\n"), "\n")
	best, score := -1, 0
	for i, line := range lines {
		present := map[string]bool{}
		for _, w := range words.FindAllString(strings.ToLower(line), -1) {
			present[w] = true
		}
		n := 0
		seen := map[string]bool{}
		for _, term := range terms {
			if present[term] && !seen[term] {
				n++
				seen[term] = true
			}
		}
		if n > score {
			best, score = i, n
		}
	}
	if best < 0 {
		return 0, 0, ""
	}
	a, b := max(0, best-2), min(len(lines), best+3)
	for a < b && len(strings.Join(lines[a:b], "\n")) > maxExcerpt {
		if a < best {
			a++
		} else if b > best+1 {
			b--
		} else {
			return 0, 0, ""
		}
	}
	return a + 1, b, strings.Join(lines[a:b], "\n")
}
func discover(root, rev string, e IndexExport) (Discovery, error) {
	r := Discovery{Query: e.Query, Revision: rev, Assessment: "unreviewed discovery candidates; not findings, applicability, completeness or authorization", Truncated: e.Truncated, Candidates: []Candidate{}}
	if err := commit(root, rev); err != nil {
		return r, err
	}
	total := 0
	for _, h := range e.Hits {
		c := Candidate{ID: h.ID, Title: h.Title, Revision: rev, Status: "blocked"}
		p, err := indexPath(h.URI)
		c.Path = p
		if err != nil {
			c.Reason = err.Error()
		} else {
			id, data, err := blob(root, rev, p)
			if err != nil {
				c.Reason = err.Error()
			} else if normalizedDigest(data) != h.Digest {
				c.Reason = "index content differs from selected commit; refresh or select correct revision"
			} else {
				c.Blob = id
				c.First, c.Last, c.Text = candidateRange(data, e.Query)
				if c.First == 0 {
					c.Reason = "no bounded lexical excerpt; inspect source by blob"
				} else if total+len(c.Text) > maxEvidence {
					c.First, c.Last, c.Text = 0, 0, ""
					c.Reason = "combined excerpt budget exceeded"
				} else {
					c.Status = "candidate"
					total += len(c.Text)
				}
			}
		}
		r.Candidates = append(r.Candidates, c)
	}
	return r, nil
}
func discoverCLI(args []string, w io.Writer) int {
	if len(args) != 3 {
		fmt.Fprintln(w, "usage: console discover REPO_ROOT COMMIT INDEX_EXPORT.json")
		return 64
	}
	f, err := os.Open(args[2])
	if err != nil {
		fmt.Fprintln(w, err)
		return 66
	}
	defer f.Close()
	data, err := io.ReadAll(io.LimitReader(f, maxManifest+1))
	if err != nil {
		fmt.Fprintln(w, err)
		return 66
	}
	e, err := decodeIndex(data)
	if err != nil {
		fmt.Fprintln(w, err)
		return 65
	}
	r, err := discover(args[0], args[1], e)
	if err != nil {
		fmt.Fprintln(w, err)
		return 2
	}
	enc := json.NewEncoder(w)
	enc.SetIndent("", "  ")
	if err := enc.Encode(r); err != nil {
		return 74
	}
	return 0 // inspect per-hit status; successful discovery may return zero candidates.
}
func main() {
	if len(os.Args) > 1 && os.Args[1] == "discover" {
		os.Exit(discoverCLI(os.Args[2:], os.Stdout))
	}
	os.Exit(run(os.Args[1:], os.Stdout))
}
