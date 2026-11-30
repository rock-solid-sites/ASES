package main

import (
	"strings"
	"testing"
	"unicode/utf16"
)

const a = "11111111-1111-1111-1111-111111111111"
const b = "22222222-2222-2222-2222-222222222222"
const c = "33333333-3333-3333-3333-333333333333"

func sample() Input {
	in := Input{Page: Page{ID: a, Slug: "topic", Content: "[source](https://github.com/rock-solid-sites/ASES/blob/12d010eab53142550415a097fbe63cef17178ea4/docs/a.md)\n[latest](https://github.com/rock-solid-sites/ASES/blob/main/docs/b.md)\n```\n[not a link](https://github.com/rock-solid-sites/ASES/blob/main/docs/c.md)\n```"}, Backlinks: []Backlink{{LinkId: c, PageId: b, Slug: "other"}}, IssueRef: "RSRH-1", IssueLinks: []IssueLink{{ID: c, Type: "relates_to", LinkedIssueId: b, LinkedIssueProjectKey: "ASES", LinkedIssueNumber: 25}}}
	in.Page.TotalChars = len(utf16.Encode([]rune(in.Page.Content)))
	return in
}
func TestProjection(t *testing.T) {
	o, e := project(sample())
	if e != nil || len(o.Sources) != 2 || o.Sources[0].Status != "pinned-pointer-unverified" || o.Sources[1].Status != "resolve-revision" || o.Revision != nil || len(o.Backlinks) != 1 || o.IssueLinks[0].Type != "relates_to" || len(o.ContentSHA256) != 64 {
		t.Fatal(o, e)
	}
}
func TestRejections(t *testing.T) {
	for _, change := range []func(*Input){func(i *Input) { i.Page.ContentTruncated = true }, func(i *Input) { i.Page.ID = "bad" }, func(i *Input) { i.Page.TotalChars-- }, func(i *Input) { i.Backlinks = append(i.Backlinks, i.Backlinks[0]) }, func(i *Input) { i.IssueRef = "" }, func(i *Input) { i.IssueLinks[0].Type = "" }} {
		i := sample()
		change(&i)
		if _, e := project(i); e == nil {
			t.Fatal("accepted invalid snapshot")
		}
	}
}
func TestCap(t *testing.T) {
	if e := run(strings.NewReader(strings.Repeat("x", maxInput+1)), &strings.Builder{}); e == nil {
		t.Fatal("accepted oversized input")
	}
}

func TestPointersAndNotices(t *testing.T) {
	i := sample()
	i.Page.Content += "\n[topic](/wiki/related#section)\n[dir](https://github.com/rock-solid-sites/ASES/tree/12d010eab53142550415a097fbe63cef17178ea4/docs/research)\n[bad](https://github.com/rock-solid-sites/ASES/blob/main/../bad.md)\n**RELATED WORK — 1 unreconciled source revision(s).**\n- PENDING — review this source."
	i.Page.TotalChars = len(utf16.Encode([]rune(i.Page.Content)))
	o, e := project(i)
	if e != nil || len(o.WikiPointers) != 1 || o.WikiPointers[0].Status != "resolve-topic" || len(o.Sources) != 3 || o.Sources[2].Status != "pinned-directory-unverified" || len(o.ReviewNotices) != 2 {
		t.Fatal(o, e)
	}
}
