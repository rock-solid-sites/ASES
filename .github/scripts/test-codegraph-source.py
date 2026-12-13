"""Regression tests adapted from the November 2 cgrmcp transport tests."""
import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("codegraph_source", pathlib.Path(__file__).with_name("codegraph-source.py"))
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
MEDIA = "application/x-git-upload-pack-advertisement"
TANGLED = "https://tangled.org/example.test/pds.js"
KNOT = "https://knot1.tangled.sh/did:plc:example123"
SUFFIX = "/info/refs?service=git-upload-pack"


class SourceTest(unittest.TestCase):
    def test_github_legacy_identity(self):
        self.assertEqual(source.normalize("owner/repo"), ("owner/repo", "https://github.com/owner/repo.git", "owner/repo"))
        self.assertEqual(source.normalize("https://github.com/owner/repo.git"), source.normalize("owner/repo"))
        self.assertEqual(source.normalize("owner/repo.git")[0], "owner/repo.git")

    def test_forge_identities(self):
        urls = [TANGLED, "https://gitlab.com/group/subgroup/project", "https://codeberg.org/group/project", "https://git.sr.ht/~example/project"]
        keys = []
        for url in urls:
            identity, clone, key = source.normalize(url)
            self.assertEqual(identity, url)
            self.assertEqual(clone, url)
            self.assertTrue(key.startswith("forges/"))
            keys.append(key)
        self.assertEqual(len(set(keys)), len(keys))

    def test_reject_bad_origins(self):
        for bad in ["../repo", "https://gitlab.com/group/../repo", "http://tangled.org/a/b", "https://evil.test/a/b",
                    "https://gitlab.com@127.0.0.1/a/b", "https://gitlab.com:443/a/b", "https://gitlab.com/a/b?secret=x",
                    "https://gitlab.com/a/b#x", "https://gitlab.com/a/%2e%2e", "https://gitlab.com/a/\nb",
                    "https://gitlab.com/a/b;cmd", "https://gitlab.com/a//b", "https://gitlab.com/a/b\\c"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                source.normalize(bad)

    def check_redirect(self, base, destination, wanted):
        requests = []
        hosts = []
        def probe(url):
            requests.append(url)
            return (307, destination, "") if len(requests) == 1 else (200, None, MEDIA)
        self.assertEqual(source.resolve(base, lookup=hosts.append, request=probe), wanted)
        self.assertEqual(len(requests), 2)
        return hosts

    def test_tangled_did_redirect(self):
        self.assertEqual(self.check_redirect(TANGLED, KNOT + SUFFIX, KNOT), ["tangled.org", "knot1.tangled.sh"])

    def test_gitlab_dot_git(self):
        base = "https://gitlab.com/group/subgroup/project"
        self.check_redirect(base, base + ".git" + SUFFIX, base + ".git")

    def test_redirect_negative_controls(self):
        for bad in ["http://knot1.tangled.sh/did:plc:example123" + SUFFIX,
                    "https://foreign.test/did:plc:example123" + SUFFIX,
                    "https://knot1.tangled.sh@127.0.0.1/did:plc:example123" + SUFFIX,
                    "https://knot1.tangled.sh/other" + SUFFIX, KNOT + "/info/refs?service=other",
                    "https://tangled.org/other/repo" + SUFFIX]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                source.resolve(TANGLED, lookup=lambda host: None, request=lambda url: (307, bad, ""))
        with self.assertRaises(ValueError):
            source.resolve(TANGLED, lookup=lambda host: None, request=lambda url: (307, TANGLED + SUFFIX, ""))
        with self.assertRaises(ValueError):
            source.resolve(TANGLED, lookup=lambda host: None, request=lambda url: (200, None, "text/html"))

    def test_native_did_clone(self):
        did = "did:plc:example123"
        canonical = "https://tangled.org/" + did
        direct = "https://knot1.tangled.sh/" + did
        self.assertEqual(source.normalize(canonical), source.normalize(direct))
        doc = {"id":did, "service":[
            {"id":"#atproto_pds","type":"AtprotoPersonalDataServer","serviceEndpoint":"https://knot1.tangled.sh"},
            {"id":"#tangled_knot","type":"TangledKnot","serviceEndpoint":"https://knot1.tangled.sh/repo/example"}]}
        hosts, urls = [], []
        def probe(url):
            urls.append(url)
            return (200, None, MEDIA)
        self.assertEqual(source.resolve(canonical, lookup=hosts.append, request=probe, read_document=lambda _:doc), direct)
        self.assertEqual(hosts, ["plc.directory", "knot1.tangled.sh"])
        self.assertEqual(urls, [direct+SUFFIX])
        with self.assertRaises(ValueError):
            source.resolve(canonical, lookup=lambda _:None, request=probe, read_document=lambda _:dict(doc,id="did:plc:other"))
        with self.assertRaises(ValueError):
            source.resolve(canonical, lookup=lambda _:None, request=lambda _: (307, "https://knot1.tangled.sh/did:plc:other"+SUFFIX,""), read_document=lambda _:doc)
        doc["service"][1]["serviceEndpoint"] = "https://unapproved.example/repo/example"
        with self.assertRaises(ValueError):
            source.resolve(canonical, lookup=lambda _:None, request=probe, read_document=lambda _:doc)

    def test_dns_rejects_private_and_mapped(self):
        from unittest.mock import patch
        for ip in ["127.0.0.1", "10.0.0.1", "169.254.1.1", "192.168.0.1", "100.64.0.1", "::1", "fc00::1", "fe80::1", "::ffff:8.8.8.8", "224.0.0.1"]:
            with self.subTest(ip=ip), patch.object(source.socket, "getaddrinfo", return_value=[(0, 0, 0, "", (ip, 443))]), self.assertRaises(ValueError):
                source.public_dns("tangled.org")
        with patch.object(source.socket, "getaddrinfo", return_value=[(0, 0, 0, "", ("1.1.1.1", 443))]):
            source.public_dns("tangled.org")


if __name__ == "__main__":
    unittest.main()
