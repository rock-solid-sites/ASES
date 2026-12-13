"""Public Git source selection and bounded redirect resolution.

Port of the validated cgrmcp Phase 1 transport mechanism (ases-plugins
50c52aaee10ca1972df31bb0068c294508d8a261, dist/transport.js).
The canonical source identity is independent of its transient transport URL.
Public DNS checking is not a substitute for network egress restrictions.
"""
import ipaddress
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request

FORGES = {"github.com", "gitlab.com", "codeberg.org", "git.sr.ht", "tangled.org"}
TANGLED_KNOTS = {"knot1.tangled.sh"}
PART = re.compile(r"[A-Za-z0-9_.-]+")
DID = re.compile(r"did:plc:[a-z0-9]+")
GIT_SUFFIX = "/info/refs"
QUERY = "service=git-upload-pack"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def normalize(source):
    """Return canonical identity, clone URL, and cache namespace."""
    require(isinstance(source, str) and 0 < len(source) <= 512, "invalid source length")
    require(not any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in source), "invalid source characters")
    shorthand = "://" not in source
    if shorthand:
        require(source.count("/") == 1, "use owner/repository or approved HTTPS forge URL")
        source = "https://github.com/" + source
    u = urllib.parse.urlsplit(source)
    require(u.scheme == "https" and u.netloc in FORGES and not u.query
            and not u.fragment and "?" not in source and "#" not in source,
            "unapproved public Git source")
    host = u.netloc
    path = u.path if shorthand else u.path.removesuffix("/").removesuffix(".git")
    require(path.startswith("/"), "missing repository path")
    parts = path[1:].split("/")
    require(2 <= len(parts) <= (8 if host == "gitlab.com" else 2), "invalid repository path")
    for i, part in enumerate(parts):
        ordinary = PART.fullmatch(part) and part not in (".", "..")
        special = i == 0 and (
            host == "git.sr.ht" and re.fullmatch(r"~[A-Za-z0-9_.-]+", part)
            or host == "tangled.org" and DID.fullmatch(part))
        require(ordinary or special, "invalid repository path component")
    path = "/".join(parts)
    if host == "github.com":
        return path, "https://github.com/" + path + ".git", path
    canonical = "https://" + host + "/" + path
    return canonical, canonical, "forges/" + host + "/" + path


def public_dns(host):
    addresses = {item[4][0] for item in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)}
    require(addresses and all(ipaddress.ip_address(ip).is_global and
                             not ipaddress.ip_address(ip).is_multicast and
                             not getattr(ipaddress.ip_address(ip), "ipv4_mapped", None)
                             for ip in addresses), "non-public Git transport address")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def probe(endpoint):
    # No implicit proxy, cookies, authentication or redirect following.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    request = urllib.request.Request(endpoint, headers={"Git-Protocol": "version=2"})
    try:
        response = opener.open(request, timeout=12)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return response.status, response.headers.get("Location"), response.headers.get("Content-Type", "")


def resolve(source, lookup=public_dns, request=probe):
    identity, canonical, _ = normalize(source)
    if canonical.startswith("https://github.com/"):
        return canonical
    base = urllib.parse.urlsplit(canonical)
    allowed = {base.netloc} | (TANGLED_KNOTS if base.netloc == "tangled.org" else set())
    endpoint = canonical + GIT_SUFFIX + "?" + QUERY
    for _ in range(4):
        u = urllib.parse.urlsplit(endpoint)
        require(u.scheme == "https" and u.netloc in allowed and not u.fragment
                and u.query == QUERY and u.path.endswith(GIT_SUFFIX),
                "refused unapproved Git transport destination")
        path = u.path.removesuffix(GIT_SUFFIX)
        if u.netloc == base.netloc:
            require(path in {base.path, base.path + ".git", base.path + "/"},
                    "redirect changed repository")
        else:
            require(base.netloc == "tangled.org" and re.fullmatch(r"/did:plc:[a-z0-9]+", path),
                    "redirect is not an approved Tangled repository DID")
        lookup(u.netloc)
        status, location, content_type = request(endpoint)
        if status in {301, 302, 303, 307, 308}:
            require(location, "missing Git redirect location")
            endpoint = urllib.parse.urljoin(endpoint, location)
            continue
        require(status == 200, "Git service unavailable: HTTP " + str(status))
        require(content_type.split(";")[0].strip().lower() == "application/x-git-upload-pack-advertisement",
                "response is not a Git upload-pack advertisement")
        return u.scheme + "://" + u.netloc + path.rstrip("/")
    raise ValueError("too many Git transport redirects")


def main():
    require(len(sys.argv) == 3, "usage: codegraph-source.py normalize|resolve SOURCE")
    mode, source = sys.argv[1:]
    if mode == "normalize":
        print("\t".join(normalize(source)))
    elif mode == "resolve":
        print(resolve(source))
    else:
        raise ValueError("unknown operation")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, urllib.error.URLError) as error:
        print("CodeGraph source rejected: " + str(error), file=sys.stderr)
        sys.exit(1)
