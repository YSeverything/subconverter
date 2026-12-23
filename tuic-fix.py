#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch asdlokj1qpi233/subconverter src/parser/subparser.cpp

Bug: explodeTuic() splits uuid:password on the first literal ':' before URL-decoding.
Some panels (V2Board forks) URL-encode the separator colon as %3A:
    tuic://uuid%3Apassword@host:port?...
so the first literal ':' is the host:port one, and uuid/password/server/port are
all parsed wrongly -> exported Clash node has empty password -> mihomo reports
"tuic: either 'token' or both 'uuid' and 'password' must be set" and quarantines it.

Fix: when userinfo has no literal ':' but contains %3A/%3a, restore the first one
to ':', and URL-decode the password after splitting.
"""
import sys
from pathlib import Path

OLD = '''    std::string uuid;
    pos = link.find(":");
    if (pos != std::string::npos) {
        uuid = link.substr(0, pos);
        link = link.substr(pos + 1);
        if (strFind(link, "@")) {
            pos = link.find("@");
            if (pos != std::string::npos) {
                password = link.substr(0, pos);
                link = link.substr(pos + 1);
            }
        }
    }
'''

NEW = '''    std::string uuid;
    // Patch: some panels URL-encode the ':' separator in uuid:password as %3A
    // (e.g. tuic://uuid%3Apassword@host:port). Restore it before splitting.
    size_t at_pos = link.find("@");
    if (at_pos != std::string::npos) {
        std::string userinfo = link.substr(0, at_pos);
        if (userinfo.find(':') == std::string::npos) {
            size_t enc = userinfo.find("%3A");
            if (enc == std::string::npos)
                enc = userinfo.find("%3a");
            if (enc != std::string::npos) {
                userinfo.replace(enc, 3, ":");
                link = userinfo + link.substr(at_pos);
            }
        }
    }
    pos = link.find(":");
    if (pos != std::string::npos) {
        uuid = link.substr(0, pos);
        link = link.substr(pos + 1);
        if (strFind(link, "@")) {
            pos = link.find("@");
            if (pos != std::string::npos) {
                password = urlDecode(link.substr(0, pos));
                link = link.substr(pos + 1);
            }
        }
    }
'''

MARKER = "some panels URL-encode the ':' separator"


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: tuic-fix.py <path/to/subparser.cpp>", file=sys.stderr)
        return 2
    p = Path(sys.argv[1])
    src = p.read_text(encoding="utf-8")
    if MARKER in src:
        print("already patched:", p)
        return 0
    if OLD not in src:
        print("ERROR: target block not found in", p, file=sys.stderr)
        return 1
    p.write_text(src.replace(OLD, NEW, 1), encoding="utf-8")
    print("patched:", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
