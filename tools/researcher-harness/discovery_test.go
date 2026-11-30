package main

import (
	"encoding/json"
	"strings"
	"testing"
)

func TestDiscovery(t *testing.T) {
	root, rev := fixture(t)
	_, s, e := blob(root, rev, "evidence.md")
	if e != nil {
		t.Fatal(e)
	}
	h := IndexHit{ID: "doc", Title: "Evidence", URI: "https://github.com/rock-solid-sites/ASES/blob/main/evidence.md", Digest: normalizedDigest(s)}
	input := IndexExport{Query: "physical limit", Hits: []IndexHit{h}}
	r, e := discover(root, rev, input)
	if e != nil || len(r.Candidates) != 1 || r.Candidates[0].Status != "candidate" || !strings.Contains(r.Candidates[0].Text, "physical limit") || strings.Contains(r.Candidates[0].Text, "modified worktree") {
		t.Fatalf("%+v %v", r, e)
	}
	if _, e := discover(root, "HEAD", input); e == nil {
		t.Fatal("mutable revision accepted")
	}
	for _, change := range []func(*IndexHit){func(h *IndexHit) { h.Digest = strings.Repeat("0", 64) }, func(h *IndexHit) { h.URI = "https://example.org/evidence.md" }, func(h *IndexHit) { h.URI = "https://github.com/rock-solid-sites/ASES/blob/main/../evidence.md" }, func(h *IndexHit) { h.URI = "https://github.com/rock-solid-sites/ASES/blob/main/absent.md" }} {
		bad := h
		change(&bad)
		r, e := discover(root, rev, IndexExport{Query: input.Query, Hits: []IndexHit{bad}})
		if e != nil || r.Candidates[0].Status != "blocked" || r.Candidates[0].Text != "" {
			t.Fatalf("%+v %v", r, e)
		}
	}
	if normalizedDigest("a\r\nb\rc") != normalizedDigest("a\nb\nc") {
		t.Fatal("newline digest mismatch")
	}
	r, e = discover(root, rev, IndexExport{Query: "unmatched", Hits: []IndexHit{h}})
	if e != nil || r.Candidates[0].First != 0 || r.Candidates[0].Status != "blocked" {
		t.Fatal(r, e)
	}
}
func TestDecodeIndex(t *testing.T) {
	h := IndexHit{ID: "id", Title: "title", URI: "x", Digest: strings.Repeat("a", 64)}
	for _, p := range []IndexExport{{Query: "", Hits: []IndexHit{h}}, {Query: "a", Hits: []IndexHit{h, h}}, {Query: "a", Hits: []IndexHit{{ID: "bad", Title: "t", Digest: "HEAD"}}}} {
		b, _ := json.Marshal(p)
		if _, e := decodeIndex(b); e == nil {
			t.Fatal("invalid export accepted")
		}
	}
	b, _ := json.Marshal(IndexExport{Query: "a", Hits: []IndexHit{h}})
	if _, e := decodeIndex(b); e != nil {
		t.Fatal(e)
	}
}
