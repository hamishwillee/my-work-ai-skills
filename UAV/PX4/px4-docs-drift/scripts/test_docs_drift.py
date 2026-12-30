#!/usr/bin/env python3
"""Tests for docs_drift.py: python3 -m unittest discover -s scripts"""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_drift as d  # noqa: E402

TODAY = "2027-01-01"
WORLDS = {"glob": "worlds/*.sdf", "regex": r"/(?P<item>[^/]+)\.sdf$"}
FRAMES = {"glob": "frames/*", "regex": r"/(?P<value>\d+)_(?P<item>\w+)$"}


class DriftTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.git("init", "-q")

    def git(self, *a):
        subprocess.run(["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, capture_output=True)

    def write(self, path, text=""):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)

    def run_checks(self, checks, ignore=(), since=None, **cfg):
        cfg = {"checks": checks, **cfg}
        d.validate(cfg, list(ignore))
        kept, ignored = d.run(d.Repo(self.root), cfg, list(ignore), since=since, today=TODAY)
        return [(f["type"], f["item"]) for f in kept], [f["item"] for f in ignored]

    def cover(self, source, **kw):
        return {"id": "c", "kind": "coverage", "source": source, "pages": "docs/*.md", **kw}

    def test_missing_item(self):
        self.write("worlds/a.sdf"); self.write("worlds/b.sdf"); self.write("docs/w.md", "world a")
        self.assertEqual(self.run_checks([self.cover(WORLDS)])[0], [("missing", "b")])

    def test_longer_name_is_not_a_match(self):
        self.write("worlds/flow.sdf"); self.write("docs/w.md", "flow_mockup x500-flow")
        self.assertEqual(self.run_checks([self.cover(WORLDS)])[0], [("missing", "flow")])

    def test_empty_source_is_broken_not_clean(self):
        self.write("docs/w.md", "a")
        self.assertEqual(self.run_checks([self.cover(WORLDS)])[0], [("broken", "source items")])

    def test_wrong_value_in_table(self):
        self.write("frames/51000_rover"); self.write("docs/w.md", "| rover | 4012 |")
        self.assertEqual(self.run_checks([self.cover(FRAMES, check_value=True)])[0], [("value", "rover")])
        self.write("docs/w.md", "| rover | 51000 |")
        self.assertEqual(self.run_checks([self.cover(FRAMES, check_value=True)])[0], [])

    def test_alias(self):
        self.write("worlds/mb12.sdf"); self.write("docs/w.md", "MaxBotix")
        self.assertEqual(self.run_checks([self.cover(WORLDS, aliases={"mb12": "MaxBotix"})])[0], [])
        self.assertIn(("broken", "alias:gone"), self.run_checks([self.cover(WORLDS, aliases={"mb12": "MaxBotix", "gone": "x"})])[0])

    def test_stale_command(self):
        self.write("worlds/a.sdf"); self.write("docs/w.md", "make a\nmake b\n")
        c = {"id": "s", "kind": "stale", "source": WORLDS, "regex": r"make (?P<item>\w+)", "pages": "docs/*.md"}
        self.assertEqual(self.run_checks([c])[0], [("stale", "b")])

    def changed(self, ignore=()):
        c = {"id": "p", "kind": "changed", "page": "docs/w.md", "sources": "src"}
        return self.run_checks([c], ignore)

    def test_changed_after_page_until_reviewed(self):
        self.write("docs/w.md", "x"); self.write("src/a.c"); self.commit("docs: page")
        self.assertEqual(self.changed()[0], [])
        self.write("src/a.c", "1"); self.commit("feat: one")
        self.write("src/a.c", "2"); self.commit("feat: two")
        kept, _ = self.changed()
        self.assertEqual(len(kept), 2)
        # one commit ignored, the other still reported
        kept2, ignored = self.changed([{"check": "p", "items": kept[0][1], "reason": "r"}])
        self.assertEqual((len(kept2), ignored), (1, [kept[0][1]]))
        # reviewed up to the latest: clean, then a later change is reported
        done = [{"check": "p", "through": kept[0][1], "reason": "r"}]
        self.assertEqual(self.changed(done)[0], [])
        self.write("src/a.c", "3"); self.commit("feat: three")
        self.assertEqual(len(self.changed(done)[0]), 1)

    def test_page_edit_does_not_hide_changes_after_review(self):
        self.write("docs/w.md", "x"); self.write("src/a.c"); self.commit("docs: page")
        sha = subprocess.run(["git", "-C", self.root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        self.write("src/a.c", "1"); self.commit("feat: one")
        self.write("docs/w.md", "typo"); self.commit("docs: fix typo")
        self.assertEqual(len(self.changed([{"check": "p", "through": sha, "reason": "r"}])[0]), 1)

    def test_ignore_expires_and_unused_is_reported(self):
        self.write("worlds/a.sdf"); self.write("docs/w.md", "none")
        ok = {"check": "c", "items": "a", "reason": "r", "until": "2027-02-01"}
        self.assertEqual(self.run_checks([self.cover(WORLDS)], [ok]), ([], ["a"]))
        self.assertEqual(self.run_checks([self.cover(WORLDS)], [{**ok, "until": "2026-02-01"}])[0], [("missing", "a")])
        self.assertIn(("broken", "ignore:zz"), self.run_checks([self.cover(WORLDS)], [ok, {"check": "c", "items": "zz", "reason": "r"}])[0])

    def test_ignore_cannot_hide_a_broken_check(self):
        self.write("docs/w.md", "a")
        self.assertIn(("broken", "source items"), self.run_checks([self.cover(WORLDS)], [{"check": "c", "items": "*", "reason": "r"}])[0])

    def test_broken_check_does_not_blame_ignore_entries(self):
        self.write("docs/w.md", "a")
        self.assertEqual(self.run_checks([self.cover(WORLDS)], [{"check": "c", "items": "a", "reason": "r"}])[0], [("broken", "source items")])

    def test_ignore_needs_reason(self):
        with self.assertRaises(d.ConfigError):
            d.validate({"checks": [self.cover(WORLDS)]}, [{"check": "c", "items": "a"}])

    def test_uncovered_new_folder(self):
        self.write("worlds/a.sdf"); self.write("docs/w.md", "a"); self.write("drv/old/x"); self.commit("base"); self.git("tag", "v1")
        self.write("drv/new/x"); self.write("worlds/b.sdf"); self.write("docs/w.md", "a b"); self.commit("more")
        inv = [{"root": "drv", "what": "driver"}, {"root": "worlds", "what": "world"}]
        self.assertEqual(self.run_checks([self.cover(WORLDS)], since="v1", inventory=inv)[0], [("uncovered", "drv/new")])
        # reading a folder for a "stale" check doesn't mean it's documented
        stale = {"id": "s", "kind": "stale", "source": {"glob": "drv/*/x", "regex": r"drv/(?P<item>\w+)"}, "regex": r"(?P<item>zz|old)", "pages": "docs/*.md"}
        self.write("docs/w.md", "a b old"); self.commit("docs")
        self.assertEqual(self.run_checks([self.cover(WORLDS), stale], since="v1", inventory=inv)[0], [("uncovered", "drv/new")])

    def test_release_notes(self):
        self.write("worlds/a.sdf"); self.write("frames/1_old"); self.write("docs/w.md", "x"); self.write("rel.md", "")
        self.write("drv/old/x"); self.commit("base"); self.git("tag", "v1")
        for n in ("ducted_fan", "by_pr", "by_alias", "nothing"):
            self.write(f"worlds/{n}.sdf"); self.commit(f"feat: {n} (#{100 + len(n)})")
        self.write("drv/new/x"); self.commit("feat: driver (#7)")
        os.rename(os.path.join(self.root, "frames/1_old"), os.path.join(self.root, "frames/2_old"))
        self.write("rel.md", "- A Ducted Fan. - ([X#105](https://x/pull/105)) - Another name")
        checks = [self.cover(WORLDS), {**self.cover(FRAMES), "id": "f"},
                  {"id": "r", "kind": "release-notes", "page": "rel.md", "checks": ["c", "f"], "inventory": True, "aliases": {"by_alias": "another name"}}]
        kept, _ = self.run_checks(checks, since="v1", inventory=[{"root": "drv", "what": "driver"}])
        # a renumbered frame isn't new
        self.assertEqual([k for k in kept if k[0] == "unreleased"], [("unreleased", "nothing"), ("unreleased", "new")])
        self.assertNotIn("unreleased", [k[0] for k in self.run_checks(checks)[0]])

    def test_release_notes_board_needs_its_vendor(self):
        self.write("b/old/x/d"); self.write("rel.md", "some generic text"); self.write("docs/w.md", "x"); self.commit("base"); self.git("tag", "v1")
        self.write("b/acme/generic/d")
        checks = [self.cover({"glob": "b/*/*/d", "regex": r"b/(?P<vendor>\w+)/(?P<item>\w+)/", "name": "{vendor}_{item}"}),
                  {"id": "r", "kind": "release-notes", "page": "rel.md", "checks": "c", "inventory": True}]
        kept, _ = self.run_checks(checks, since="v1", inventory=[{"root": "b", "what": "vendor"}])
        self.assertEqual([k for k in kept if k[0] == "unreleased"], [("unreleased", "acme_generic")])
        # a link to the board's own page counts, under any name
        self.write("fc/gen.md", "make acme_generic_default"); self.write("rel.md", "new [Acme X](fc/gen.md#build)")
        checks[1]["linked_pages"] = "fc/*.md"
        kept, _ = self.run_checks(checks, since="v1", inventory=[{"root": "b", "what": "vendor"}])
        self.assertEqual([k for k in kept if k[0] == "unreleased"], [])

    def test_release_notes_reads_submodule_at_old_commit(self):
        sub = tempfile.TemporaryDirectory(); self.addCleanup(sub.cleanup)
        def sg(*a): subprocess.run(["git", "-C", sub.name, "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, capture_output=True)
        sg("init", "-q"); os.mkdir(sub.name + "/worlds"); open(sub.name + "/worlds/old.sdf", "w").close(); sg("add", "-A"); sg("commit", "-qm", "1")
        self.git("-c", "protocol.file.allow=always", "submodule", "add", "-q", sub.name, "gz")
        self.write("docs/w.md", "x"); self.write("rel.md", "x"); self.commit("base"); self.git("tag", "v1")
        self.write("gz/worlds/new.sdf")
        checks = [self.cover({"glob": "gz/worlds/*.sdf", "regex": WORLDS["regex"]}), {"id": "r", "kind": "release-notes", "page": "rel.md", "checks": "c"}]
        self.assertEqual([k for k in self.run_checks(checks, since="v1")[0] if k[0] == "unreleased"], [("unreleased", "new")])


if __name__ == "__main__":
    unittest.main()
