"""Proves that each repo check catches its mistake and accepts correct files.

Run: python -m unittest discover -s Tools/ci
"""

import unittest

import check_repo

POINTER = check_repo.LFS_POINTER_START + b"oid sha256:0\nsize 1\n"
RULES = {"AGENTS.md": b"## 1. A\n### B\n", "docs/AGENTS.zh-CN.md": b"## 1. C\n### D\n"}


def problems_for(path, data, lfs=False):
    return check_repo.check_files({**RULES, path: data}, {path} if lfs else set())


class FileChecks(unittest.TestCase):
    def assert_caught(self, expected, path, data, lfs=False):
        problems = problems_for(path, data, lfs)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn(expected, problems[0])

    def test_accepts_correct_files(self):
        for path, data, lfs in (
            ("Content/NightTrain/Fog/L_Test_Fog.umap", POINTER, True),
            ("Content/__ExternalActors__/NightTrain/0/AB/XYZ123.uasset", POINTER, True),
            ("Content/NightTrain/Data/FogSettings.csv", b"Name,Delay\nA,1\nB,2\n", False),
            ("Source/NightTrain/Train/NTTrain.h",
             b"#pragma once\n\nUCLASS()\nclass NIGHTTRAIN_API ANTTrain : public AActor\n{\n};\n", False),
        ):
            with self.subTest(path):
                self.assertEqual(problems_for(path, data, lfs), [])

    def test_catches_storage_mistakes(self):
        self.assert_caught("Git LFS", "Content/NightTrain/T_A_D.uasset", b"\0real data", lfs=True)
        self.assert_caught("over 1 MB", "docs/big.bin", b"\0" * (1024 * 1024 + 1))
        self.assert_caught("generated", "Intermediate/a.txt", b"x")

    def test_catches_bad_asset_names(self):
        self.assert_caught("prefix", "Content/NightTrain/NewBlueprint.uasset", POINTER, lfs=True)
        self.assert_caught("L_", "Content/NightTrain/M_Fog.umap", POINTER, lfs=True)
        self.assert_caught("inside", "Content/BP_Train.uasset", POINTER, lfs=True)
        self.assert_caught("letters", "Content/NightTrain/BP_My Train.uasset", POINTER, lfs=True)

    def test_catches_bad_text(self):
        self.assert_caught("conflict", "a.txt", b"<<<<<<< HEAD\n")
        self.assert_caught("JSON", "NightTrain.uproject", b"{,}")
        self.assert_caught("columns", "a.csv", b"A,B\n1\n")
        self.assert_caught("more than once", "a.csv", b"A,B\n1,2\n1,3\n")
        self.assert_caught("UTF-8", "a.txt", b"\xff\xfe\xfa")
        self.assert_caught("security token", "Config/DefaultEngine.ini", b"SecurityToken=" + b"AB12\n")
        self.assert_caught("private key", "a.txt", b"-----BEGIN RSA " + b"PRIVATE KEY-----\n")

    def test_catches_bad_code(self):
        self.assert_caught("pragma", "Source/NightTrain/A.h", b"int A;\n")
        self.assert_caught("NT prefix", "Source/NightTrain/A.h",
                           b"#pragma once\nUCLASS()\nclass NIGHTTRAIN_API ATrain : public AActor {};\n")

    def test_accepts_correct_scripts(self):
        for path, data in (
            ("Game/train/nt_train_drive.gd", b"class_name NTTrainDrive\nextends RefCounted\n"),
            ("Game/levels/test_heroes.gd", b"extends Node3D\n"),
            ("Game/addons/effekseer/Other.gd", b"class_name Other\n"),
        ):
            with self.subTest(path):
                self.assertEqual(problems_for(path, data), [])

    def test_catches_bad_scripts(self):
        self.assert_caught("NT prefix", "Game/train/train.gd", b"class_name Train\n")
        self.assert_caught("same name", "Game/train/nt_engine.gd", b"class_name NTTrain\n")
        self.assert_caught("snake_case", "Game/train/MyTrain.gd", b"extends Node\n")
        self.assert_caught("generated", "Game/.godot/a.txt", b"x")

    def test_catches_rules_that_differ(self):
        self.assert_caught("same sections", "AGENTS.md", b"## 1. A\n")


class ReportChecks(unittest.TestCase):
    FOLDER = "docs/reports/2026-12-24-2.4-fog"
    REPORT = "\n".join(f"## {name}\nText\n" for name in check_repo.REPORT_SECTIONS).replace(
        "## Evidence\nText", "## Evidence\n![Fog](fog.png)")

    def problems(self, report, picture=POINTER, folder=FOLDER):
        files = {f"{folder}/report.md": report.encode(), f"{folder}/fog.png": picture}
        return list(check_repo.check_reports(files))

    def assert_caught(self, expected, problems):
        self.assertEqual(len(problems), 1, problems)
        self.assertIn(expected, problems[0])

    def test_accepts_a_complete_report(self):
        self.assertEqual(self.problems(self.REPORT), [])

    def test_catches_bad_reports(self):
        self.assert_caught("empty", self.problems(
            self.REPORT.replace("## Not tested\nText", "## Not tested\n<!-- fill in -->")))
        self.assert_caught("needs a picture", self.problems(
            self.REPORT.replace("![Fog](fog.png)", "It should work")))
        self.assert_caught("not in the report's folder", self.problems(
            self.REPORT.replace("(fog.png)", "(lost.png)")))
        self.assert_caught("personal folder", self.problems(self.REPORT + "C:\\Users\\someone\n"))
        self.assert_caught("over 1 MB", self.problems(
            self.REPORT, check_repo.LFS_POINTER_START + b"oid sha256:0\nsize 1048577\n"))

    def test_catches_misplaced_and_missing_reports(self):
        self.assert_caught("folder like", list(check_repo.check_reports({"docs/reports/a.md": b""})))
        self.assert_caught("no report.md", list(check_repo.check_reports(
            {f"{self.FOLDER}/fog.png": POINTER})))


class PullRequestChecks(unittest.TestCase):
    TITLE = "feat(fog): take the last carriage first"

    def test_accepts_filled_in_proof(self):
        for proof in ("docs/reports/2026-12-24-2.4-fog/report.md", "No agent work. Played L_Test_Fog."):
            with self.subTest(proof):
                body = f"## What changed\r\nFog\r\n\r\n## Proof\r\n{proof}\r\n"
                self.assertEqual(check_repo.check_pull_request(self.TITLE, body), [])

    def test_catches_missing_proof(self):
        for body in (None, "", "Fog", "## Proof\n<!-- fill in -->\n\n## Unfinished\nNothing\n",
                     "## Proof\nIt should work\n"):
            with self.subTest(body):
                self.assertEqual(len(check_repo.check_pull_request(self.TITLE, body)), 1)

    def test_catches_bad_titles(self):
        for title in ("update files", "WIP", "feat(fog): add fog.", "feat(fog): " + "a" * 70):
            with self.subTest(title):
                self.assertEqual(len(check_repo.check_pull_request(title, "## Proof\nNo agent work\n")), 1)


if __name__ == "__main__":
    unittest.main()
