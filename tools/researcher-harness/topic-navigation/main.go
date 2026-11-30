// Local, read-only projection of selected Projektor connector responses.
package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/url"
	"os"
	"path"
	"regexp"
	"strings"
	"unicode/utf16"
)

const maxInput = 256 << 10
const maxLinks = 32

var uuid = regexp.MustCompile(`^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$`)
var slugRE = regexp.MustCompile(`^[a-z0-9][a-z0-9-]{0,199}$`)
var refRE = regexp.MustCompile(`^[A-Z][A-Z0-9-]{0,19}-[1-9][0-9]*$`)
var commitRE = regexp.MustCompile(`^[0-9a-f]{40}$`)
var markdownLink = regexp.MustCompile(`\]\((https://github\.com/rock-solid-sites/ASES/(?:blob|tree)/[^\s)]+)\)`)
var wikiLink = regexp.MustCompile(`\]\((/wiki/[a-z0-9][a-z0-9-]{0,199})(?:#[^\s)]*)?\)`)

type Page struct {
	ID, Slug, Title, Status, Content string
	RevisionId                       *string
	ContentTruncated                 bool
	TotalChars                       int
}
type Backlink struct{ LinkId, PageId, Slug, Title string }
type IssueLink struct {
	ID, Type, LinkedIssueId, LinkedIssueTitle, LinkedIssueProjectKey string
	LinkedIssueNumber                                                int
	CreatedAt                                                        int64
}
type Input struct {
	Page       Page
	Backlinks  []Backlink
	IssueRef   string
	IssueLinks []IssueLink
}
type Pointer struct {
	URI, Revision, Path, Status string
	Line                        int
}
type Output struct {
	PageID, Slug, PageStatus, ContentSHA256, IssueRef, Assessment string
	Revision                                                      *string
	Backlinks                                                     []Backlink
	IssueLinks                                                    []IssueLink
	Sources                                                       []Pointer
	WikiPointers                                                  []Pointer
	ReviewNotices                                                 []string
	Truncated                                                     bool
}

func project(in Input) (Output, error) {
	p := in.Page
	out := Output{PageID: p.ID, Slug: p.Slug, PageStatus: p.Status, Revision: p.RevisionId, IssueRef: in.IssueRef, Assessment: "navigation only; private connector snapshot; inspect original records and applicability; no scientific acceptance or execution authority", Backlinks: []Backlink{}, IssueLinks: []IssueLink{}, Sources: []Pointer{}, WikiPointers: []Pointer{}, ReviewNotices: []string{}}
	if !uuid.MatchString(p.ID) || !slugRE.MatchString(p.Slug) || p.Content == "" || p.ContentTruncated || p.TotalChars != len(utf16.Encode([]rune(p.Content))) {
		return out, fmt.Errorf("require complete selected page with native identity")
	}
	if p.RevisionId != nil && !uuid.MatchString(*p.RevisionId) {
		return out, fmt.Errorf("invalid wiki revision")
	}
	if len(in.IssueLinks) > 0 && !refRE.MatchString(in.IssueRef) {
		return out, fmt.Errorf("issue reference required")
	}
	sum := sha256.Sum256([]byte(p.Content))
	out.ContentSHA256 = hex.EncodeToString(sum[:])
	seen := map[string]bool{}
	for _, b := range in.Backlinks {
		if !uuid.MatchString(b.LinkId) || !uuid.MatchString(b.PageId) || !slugRE.MatchString(b.Slug) || seen[b.LinkId] {
			return out, fmt.Errorf("invalid or duplicate backlink")
		}
		seen[b.LinkId] = true
		if len(out.Backlinks) < maxLinks {
			out.Backlinks = append(out.Backlinks, b)
		} else {
			out.Truncated = true
		}
	}
	seen = map[string]bool{}
	for _, l := range in.IssueLinks {
		if !uuid.MatchString(l.ID) || !uuid.MatchString(l.LinkedIssueId) || l.Type == "" || l.LinkedIssueNumber < 1 || !refRE.MatchString(fmt.Sprintf("%s-%d", l.LinkedIssueProjectKey, l.LinkedIssueNumber)) || seen[l.ID] {
			return out, fmt.Errorf("invalid or duplicate issue link")
		}
		seen[l.ID] = true
		if len(out.IssueLinks) < maxLinks {
			out.IssueLinks = append(out.IssueLinks, l)
		} else {
			out.Truncated = true
		}
	}
	// Extract only literal ASES Markdown/directory and wiki links outside fenced blocks. These
	// are source pointers, not newly inferred relationships or proven claims.
	seen = map[string]bool{}
	fence := ""
	for i, line := range strings.Split(p.Content, "\n") {
		trim := strings.TrimSpace(line)
		if strings.HasPrefix(trim, "```") || strings.HasPrefix(trim, "~~~") {
			mark := trim[:3]
			if fence == "" {
				fence = mark
			} else if fence == mark {
				fence = ""
			}
			continue
		}
		if fence != "" {
			continue
		}
		// Preserve explicit related-work flags as navigation, never settle them.
		if strings.HasPrefix(trim, "**RELATED WORK —") || strings.HasPrefix(trim, "- PENDING —") {
			if len(out.ReviewNotices) >= maxLinks || len(trim) > 2048 {
				out.Truncated = true
			} else {
				out.ReviewNotices = append(out.ReviewNotices, trim)
			}
		}
		for _, match := range wikiLink.FindAllStringSubmatch(line, -1) {
			raw := match[1]
			if seen[raw] {
				continue
			}
			seen[raw] = true
			if len(out.WikiPointers) >= maxLinks {
				out.Truncated = true
				continue
			}
			out.WikiPointers = append(out.WikiPointers, Pointer{URI: raw, Status: "resolve-topic", Line: i + 1})
		}
		for _, match := range markdownLink.FindAllStringSubmatch(line, -1) {
			raw := match[1]
			u, err := url.Parse(raw)
			if err != nil || u.Host != "github.com" || u.Scheme != "https" || u.User != nil || u.RawQuery != "" || u.ForceQuery {
				continue
			}
			directory := strings.HasPrefix(u.Path, "/rock-solid-sites/ASES/tree/")
			prefix := "/rock-solid-sites/ASES/blob/"
			if directory {
				prefix = "/rock-solid-sites/ASES/tree/"
			}
			if !strings.HasPrefix(u.Path, prefix) {
				continue
			}
			parts := strings.SplitN(strings.TrimPrefix(u.Path, prefix), "/", 2)
			if len(parts) != 2 || (!directory && !strings.HasSuffix(parts[1], ".md")) || parts[1] == "." || parts[1] == ".." || strings.HasPrefix(parts[1], "../") || strings.HasPrefix(parts[1], "/") || path.Clean(parts[1]) != parts[1] || strings.ContainsAny(parts[1], "\\\x00\r\n\t") {
				continue
			}
			key := raw
			if seen[key] {
				continue
			}
			seen[key] = true
			status := "resolve-revision"
			if commitRE.MatchString(parts[0]) {
				status = "pinned-pointer-unverified"
			}
			if directory {
				if commitRE.MatchString(parts[0]) {
					status = "pinned-directory-unverified"
				} else {
					status = "resolve-directory-revision"
				}
			}
			if len(out.Sources) >= maxLinks {
				out.Truncated = true
				continue
			}
			out.Sources = append(out.Sources, Pointer{raw, parts[0], parts[1], status, i + 1})
		}
	}
	return out, nil
}
func run(r io.Reader, w io.Writer) error {
	b, e := io.ReadAll(io.LimitReader(r, maxInput+1))
	if e != nil {
		return e
	}
	if len(b) > maxInput {
		return fmt.Errorf("snapshot exceeds byte cap")
	}
	var in Input
	if e = json.Unmarshal(b, &in); e != nil {
		return e
	}
	out, e := project(in)
	if e != nil {
		return e
	}
	enc := json.NewEncoder(w)
	enc.SetIndent("", "  ")
	return enc.Encode(out)
}
func main() {
	if len(os.Args) != 1 {
		fmt.Fprintln(os.Stderr, "usage: topic-navigation < private-snapshot.json")
		os.Exit(64)
	}
	if e := run(os.Stdin, os.Stdout); e != nil {
		fmt.Fprintln(os.Stderr, e)
		os.Exit(2)
	}
}
