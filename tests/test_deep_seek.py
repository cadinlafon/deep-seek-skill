#!/usr/bin/env python3
"""Deep Seek test suite. Standard library only.

Run from the repository root:
    python3 -m unittest discover -s tests -v

Fixture projects are generated in temporary directories at test time, so the
repository never contains secret-shaped strings. Synthetic secrets are built by
string concatenation and are random, not real credentials.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import random
import re
import shutil
import string
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(REPO, "scripts")
PY = sys.executable


def run(script, *args, env=None, cwd=None):
    proc = subprocess.run([PY, os.path.join(SCRIPTS, script), *args], capture_output=True, text=True,
                          env=env, cwd=cwd, timeout=120)
    return proc.returncode, proc.stdout, proc.stderr


def write_tree(root, files):
    for path, content in files.items():
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(content)


def tree_digest(root):
    h = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            p = os.path.join(dirpath, name)
            h.update(os.path.relpath(p, root).encode())
            with open(p, "rb") as fh:
                h.update(fh.read())
            st = os.stat(p)
            h.update(str(st.st_mtime_ns).encode())
        h.update(("|".join(sorted(dirnames))).encode())
    return h.hexdigest()


def rand(n, alphabet=string.ascii_letters + string.digits):
    rng = random.Random(1337 + n)
    return "".join(rng.choice(alphabet) for _ in range(n))


def fake_jwt(role):
    def b64(obj):
        return base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip("=")
    return b64({"alg": "HS256", "typ": "JWT"}) + "." + b64({"iss": "supabase", "role": role, "ref": rand(20)}) + "." + rand(43)


# Synthetic secrets assembled at runtime (never committed as literals).
SECRETS = {
    "aws": "AK" + "IA" + rand(16, string.ascii_uppercase + string.digits),
    "github": "gh" + "p_" + rand(36),
    "stripe_live": "sk" + "_live_" + rand(28),
    "anthropic": "sk-" + "ant-" + rand(40),
    "generic": "Zx9" + rand(29) + "!q",
    "db_password": "Pw" + rand(18),
    "service_role_jwt": fake_jwt("service_role"),
}
ANON_JWT = fake_jwt("anon")

PROJECTS = {
    "node-monorepo": {
        "package.json": json.dumps({"name": "mono", "private": True, "workspaces": ["apps/*"],
                                    "devDependencies": {"typescript": "^5.4.0", "vitest": "^1.0.0"}}),
        "package-lock.json": json.dumps({"name": "mono", "lockfileVersion": 3, "packages": {}}),
        "apps/api/package.json": json.dumps({"name": "api", "main": "src/server.js",
                                             "dependencies": {"express": "^4.19.0", "pg": "^8.11.0", "jsonwebtoken": "^9.0.0"}}),
        "apps/api/src/server.js": "const express = require('express');\nconst app = express();\napp.listen(3000);\n",
        "apps/web/package.json": json.dumps({"name": "web", "dependencies": {"next": "14.2.0", "react": "18.3.0",
                                                                             "@supabase/supabase-js": "^2.0.0"}}),
        "apps/web/next.config.js": "module.exports = {};\n",
        "apps/web/app/api/items/route.ts": "export async function GET() { return Response.json([]); }\n",
        "apps/web/middleware.ts": "export function middleware() {}\n",
        ".github/workflows/ci.yml": "on: push\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: npm test\n",
        "Dockerfile": "FROM node:20-slim\nCOPY . .\n",
        ".env.example": "DATABASE_URL=postgres://user:changeme@localhost:5432/app\nSTRIPE_SECRET_KEY=your-stripe-key\n",
    },
    "python-fastapi": {
        "requirements.txt": "fastapi==0.111.0\nuvicorn==0.30.0\nsqlalchemy==2.0.30\npytest==8.2.0\n",
        "app/main.py": "from fastapi import FastAPI\napp = FastAPI()\n",
        "tests/test_main.py": "def test_ok():\n    assert True\n",
        "alembic/versions/0001_init.py": "# migration\n",
    },
    "django-unpinned": {
        "requirements.txt": "django>=4.2\ndjangorestframework\n",
        "manage.py": "#!/usr/bin/env python\n",
        "shop/urls.py": "urlpatterns = []\n",
    },
    "firebase-app": {
        "firebase.json": json.dumps({"firestore": {"rules": "firestore.rules"}, "hosting": {"public": "dist"}}),
        ".firebaserc": json.dumps({"projects": {"default": "demo-project"}}),
        "firestore.rules": "rules_version = '2';\nservice cloud.firestore {\n  match /databases/{db}/documents {\n    match /{document=**} { allow read, write: if request.auth != null; }\n  }\n}\n",
        "storage.rules": "rules_version = '2';\n",
        "package.json": json.dumps({"dependencies": {"firebase": "^10.0.0", "vue": "^3.4.0"}}),
        "functions/package.json": json.dumps({"dependencies": {"firebase-admin": "^12.0.0", "firebase-functions": "^5.0.0"}}),
        "functions/src/index.ts": "export const hello = 1;\n",
    },
    "go-service": {
        "go.mod": "module example.com/svc\n\ngo 1.22\n\nrequire github.com/gin-gonic/gin v1.10.0\n",
        "cmd/api/main.go": "package main\nfunc main() {}\n",
    },
    "laravel-app": {
        "composer.json": json.dumps({"require": {"php": "^8.2", "laravel/framework": "^11.0"}}),
        "composer.lock": json.dumps({"packages": []}),
        "artisan": "#!/usr/bin/env php\n",
        "routes/api.php": "<?php\n",
    },
    "rust-cf-worker": {
        "Cargo.toml": "[package]\nname = \"svc\"\nversion = \"0.1.0\"\n\n[dependencies]\naxum = \"0.7\"\ntokio = { version = \"1\", features = [\"full\"] }\n",
        "src/main.rs": "fn main() {}\n",
        "wrangler.toml": "name = \"edge\"\nmain = \"src/index.ts\"\n",
    },
    "unsupported": {
        "PAYROLL.cob": "       IDENTIFICATION DIVISION.\n",
        "README.txt": "Legacy system.\n",
    },
    "yarn-berry-repo-binary": {
        "package.json": json.dumps({"name": "y", "dependencies": {"react": "^18.0.0"}}),
        "yarn.lock": "# yarn lockfile\n",
        ".yarnrc.yml": "yarnPath: .yarn/releases/yarn-4.1.0.cjs\n",
    },
}


def secrets_project():
    s = SECRETS
    return {
        "src/config.js": (
            f"const awsKey = '{s['aws']}';\n"
            f"const token = \"{s['github']}\";\n"
            f"export const stripe = '{s['stripe_live']}';\n"
            f"const anthropicKey = '{s['anthropic']}';\n"
            f"const clientSecret = '{s['generic']}';\n"
            f"const fromEnv = process.env.API_SECRET;\n"
            f"const apiKey = 'your-api-key-here';\n"
            f"const password = 'changeme';\n"
            f"const passwordAutocomplete = 'current-password';\n"
        ),
        "tests/login.test.js": "const password = 'Str0ng#Pass1';\n",
        "src/db.py": f"DATABASE_URL = 'postgresql://app:{s['db_password']}@db.internal:5432/app'\n",
        "web/supabase.ts": f"export const anon = '{ANON_JWT}';\nexport const admin = '{s['service_role_jwt']}';\n",
        "keys/deploy.pem": "-----BEGIN " + "RSA PRIVATE KEY-----\n" + rand(64) + "\n-----END RSA PRIVATE KEY-----\n",
        ".env": f"OPENAI_API_KEY=sk-{rand(48)}\n",
        ".env.example": "OPENAI_API_KEY=sk-your-key\n",
        "docs/example.md": "Use `AKIAIOSFODNN7EXAMPLE` as the documented AWS example key.\n",
    }


class FixtureCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="deepseek-test-")
        cls.projects = {}
        for name, files in PROJECTS.items():
            root = os.path.join(cls.tmp, name)
            write_tree(root, files)
            cls.projects[name] = root
        root = os.path.join(cls.tmp, "secrets")
        write_tree(root, secrets_project())
        cls.projects["secrets"] = root

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)


class TestDetectStack(FixtureCase):
    def detect(self, name):
        code, out, err = run("detect-stack", self.projects[name], "--json")
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        names = {item["name"] for items in data["detected"].values() for item in items}
        return data, names

    def test_node_monorepo(self):
        data, names = self.detect("node-monorepo")
        for expected in ("Express", "Next.js", "React", "Supabase", "npm", "PostgreSQL (pg)", "jsonwebtoken",
                         "npm/yarn workspaces (monorepo)", "Docker", "Vitest"):
            self.assertIn(expected, names)
        entries = {e["path"] for e in data["entry_points"]}
        self.assertIn("apps/api/src/server.js", entries)
        self.assertIn("apps/web/app/api/items/route.ts", entries)
        self.assertIn(".github/workflows/ci.yml", data["ci_workflows"])
        self.assertTrue(any("Possible multi-application layout" == i["name"] for i in data["detected"]["structure"]))

    def test_python_fastapi(self):
        _, names = self.detect("python-fastapi")
        for expected in ("FastAPI", "SQLAlchemy", "pytest", "Uvicorn", "Database migrations"):
            self.assertIn(expected, names)

    def test_firebase(self):
        _, names = self.detect("firebase-app")
        for expected in ("Firestore security rules", "Cloud Storage security rules", "Firebase project config",
                         "Firebase Admin SDK", "Cloud Functions for Firebase", "Vue"):
            self.assertIn(expected, names)

    def test_go_laravel_rust(self):
        _, go = self.detect("go-service")
        self.assertIn("Gin", go)
        self.assertIn("Go 1.22", go)
        _, php = self.detect("laravel-app")
        self.assertIn("Laravel", php)
        _, rust = self.detect("rust-cf-worker")
        self.assertIn("Axum", rust)
        self.assertIn("Cloudflare Workers/Pages", rust)

    def test_unsupported_project(self):
        data, names = self.detect("unsupported")
        self.assertEqual(names, set())
        self.assertEqual(data["files_scanned"], 2)
        code, out, _ = run("detect-stack", self.projects["unsupported"])
        self.assertEqual(code, 0)
        self.assertIn("No frameworks", out)

    def test_bad_target(self):
        code, _, err = run("detect-stack", os.path.join(self.tmp, "does-not-exist"))
        self.assertEqual(code, 2)
        self.assertIn("not a directory", err)

    def test_exclude(self):
        _, names = self.detect("node-monorepo")
        code, out, _ = run("detect-stack", self.projects["node-monorepo"], "--json", "--exclude", "apps")
        names2 = {i["name"] for items in json.loads(out)["detected"].values() for i in items}
        self.assertIn("Express", names)
        self.assertNotIn("Express", names2)


class TestDetectSecrets(FixtureCase):
    def scan(self, *extra):
        code, out, err = run("detect-secrets", self.projects["secrets"], "--json", *extra)
        self.assertIn(code, (0, 1), err)
        return code, json.loads(out), out

    def test_finds_and_redacts(self):
        code, data, raw = self.scan()
        self.assertEqual(code, 1)
        rules = {r["rule"] for r in data["results"]}
        for expected in ("aws-access-key-id", "github-token", "stripe-live-secret", "anthropic-api-key",
                         "generic-secret-assignment", "connection-string-password", "private-key-block",
                         "jwt", "sensitive-file"):
            self.assertIn(expected, rules)

    def test_no_full_secret_in_any_output(self):
        _, _, raw_json = self.scan()
        _, human, _ = run("detect-secrets", self.projects["secrets"])
        _, with_ph, _ = run("detect-secrets", self.projects["secrets"], "--json", "--include-placeholders")
        for value in list(SECRETS.values()) + [ANON_JWT]:
            for output in (raw_json, human, with_ph):
                self.assertNotIn(value, output)
                self.assertNotIn(value[:12], output, "more than a short prefix leaked")

    def test_placeholders_hidden_by_default(self):
        _, data, _ = self.scan()
        files_lines = {(r["file"], r["line"]) for r in data["results"]}
        self.assertNotIn(("src/config.js", 7), files_lines)  # your-api-key-here
        self.assertNotIn(("src/config.js", 8), files_lines)  # changeme
        self.assertNotIn(("src/config.js", 6), files_lines)  # process.env reference
        self.assertNotIn(("src/config.js", 9), files_lines)  # identifier-like value
        self.assertFalse(any(r["file"] == "docs/example.md" for r in data["results"]))
        _, data2, _ = self.scan("--include-placeholders")
        self.assertTrue(any(r["classification"] == "placeholder" for r in data2["results"]))

    def test_test_path_values_downgraded(self):
        _, data, _ = self.scan()
        hits = [r for r in data["results"] if r["file"] == "tests/login.test.js"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["classification"], "test-credential")

    def test_jwt_roles(self):
        _, data, _ = self.scan()
        jwts = [r for r in data["results"] if r["rule"] == "jwt"]
        classes = {r["classification"] for r in jwts}
        self.assertIn("public-by-design", classes)
        self.assertTrue(any("service_role" in r["note"] and r["classification"] == "likely-secret" for r in jwts))

    def test_env_example_not_sensitive_file(self):
        _, data, _ = self.scan()
        sensitive = {r["file"] for r in data["results"] if r["classification"] == "sensitive-file"}
        self.assertIn(".env", sensitive)
        self.assertIn("keys/deploy.pem", sensitive)
        self.assertNotIn(".env.example", sensitive)

    def test_clean_project_exit_zero(self):
        code, out, _ = run("detect-secrets", self.projects["go-service"])
        self.assertEqual(code, 0)
        self.assertIn("No candidate secrets", out)

    def test_git_tracking_flag(self):
        if not shutil.which("git"):
            self.skipTest("git not installed")
        root = os.path.join(self.tmp, "git-secrets")
        write_tree(root, {"app.js": f"const k = '{SECRETS['github']}';\n", ".env": "X=1\n", ".gitignore": ".env\n"})
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        subprocess.run(["git", "init", "-q", root], check=True, env=env)
        subprocess.run(["git", "-C", root, "add", "app.js", ".gitignore"], check=True, env=env)
        code, out, _ = run("detect-secrets", root, "--json")
        data = json.loads(out)
        by_file = {r["file"]: r for r in data["results"]}
        self.assertTrue(data["git_repository"])
        self.assertIs(by_file["app.js"]["git_tracked"], True)
        self.assertIs(by_file[".env"]["git_tracked"], False)

    def test_bad_target(self):
        code, _, _ = run("detect-secrets", os.path.join(self.tmp, "nope"))
        self.assertEqual(code, 2)


class TestDependencyAudit(FixtureCase):
    def test_dry_run_plans_commands(self):
        code, out, err = run("dependency-audit", self.projects["node-monorepo"], "--json", "--dry-run", "--production-only")
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        cmds = [r["command"] for r in data["results"]]
        self.assertIn("npm audit --json --package-lock-only --omit=dev", cmds)
        self.assertTrue(all(r["status"] == "dry-run" for r in data["results"]))

    def test_missing_tools_reported_not_installed(self):
        env = dict(os.environ, PATH=os.path.join(self.tmp, "empty-bin"))
        os.makedirs(env["PATH"], exist_ok=True)
        code, out, _ = run("dependency-audit", self.projects["node-monorepo"], "--json", env=env)
        data = json.loads(out)
        self.assertEqual(code, 3)
        self.assertTrue(data["results"])
        self.assertTrue(all(r["status"] == "tool-missing" for r in data["results"]))

    def test_unpinned_requirements_skipped(self):
        code, out, _ = run("dependency-audit", self.projects["django-unpinned"], "--json")
        data = json.loads(out)
        self.assertEqual(code, 3)
        self.assertTrue(any("not fully pinned" in s["reason"] for s in data["skipped"]))

    def test_pinned_requirements_planned_with_no_install_flags(self):
        _, out, _ = run("dependency-audit", self.projects["python-fastapi"], "--json", "--dry-run")
        cmd = json.loads(out)["results"][0]["command"]
        self.assertIn("--no-deps", cmd)
        self.assertIn("--disable-pip", cmd)

    def test_repo_committed_yarn_binary_not_executed(self):
        code, out, _ = run("dependency-audit", self.projects["yarn-berry-repo-binary"], "--json")
        data = json.loads(out)
        self.assertEqual(code, 3)
        self.assertTrue(any("yarnPath" in s["reason"] for s in data["skipped"]))
        self.assertFalse(data["results"])

    def test_offline_skips_network(self):
        code, out, _ = run("dependency-audit", self.projects["node-monorepo"], "--json", "--offline")
        data = json.loads(out)
        self.assertEqual(code, 3)
        self.assertTrue(any("--offline" in s["reason"] for s in data["skipped"]))

    def test_no_manifests(self):
        code, out, _ = run("dependency-audit", self.projects["unsupported"])
        self.assertEqual(code, 3)
        self.assertIn("No supported manifests", out)

    def test_jvm_limitation_recorded(self):
        root = os.path.join(self.tmp, "jvm")
        write_tree(root, {"pom.xml": "<project><artifactId>spring-boot-starter-web</artifactId></project>"})
        _, out, _ = run("dependency-audit", root, "--json")
        self.assertTrue(any("Maven/Gradle" in s["reason"] for s in json.loads(out)["skipped"]))


class TestAuditSummary(unittest.TestCase):
    SAMPLE = os.path.join(REPO, "examples", "sample-audit-report.json")

    def load(self):
        with open(self.SAMPLE, encoding="utf-8") as fh:
            return json.load(fh)

    def write_tmp(self, obj):
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as fh:
            json.dump(obj, fh)
        self.addCleanup(os.remove, path)
        return path

    def test_sample_valid_and_stats(self):
        code, out, err = run("audit-summary", self.SAMPLE)
        self.assertEqual(code, 0, err)
        self.assertIn("Validation: OK", out)
        self.assertIn("Critical 1", out)

    def test_markdown_example_is_in_sync(self):
        code, out, _ = run("audit-summary", self.SAMPLE, "--format", "md")
        self.assertEqual(code, 0)
        with open(os.path.join(REPO, "examples", "sample-audit-report.md"), encoding="utf-8") as fh:
            self.assertEqual(out, fh.read(), "examples/sample-audit-report.md is stale; regenerate it")

    def test_formats_contain_equivalent_findings(self):
        report = self.load()
        _, md, _ = run("audit-summary", self.SAMPLE, "--format", "md")
        _, html_out, _ = run("audit-summary", self.SAMPLE, "--format", "html")
        _, js, _ = run("audit-summary", self.SAMPLE, "--format", "json")
        normalized = json.loads(js)
        self.assertEqual({f["id"] for f in normalized["findings"]}, {f["id"] for f in report["findings"]})
        for f in report["findings"]:
            for output in (md, html_out):
                self.assertIn(f["id"], output)
                self.assertIn(f["location"]["file"], output)
                self.assertIn(f["severity"], output)
        sev_order = [f["severity"] for f in normalized["findings"]]
        ranks = ["Critical", "High", "Medium", "Low", "Informational"]
        self.assertEqual(sev_order, sorted(sev_order, key=ranks.index))
        self.assertEqual(normalized["statistics"]["total_findings"], len(report["findings"]))

    def test_html_escapes_content(self):
        report = self.load()
        report["findings"][0]["title"] = "<script>alert(1)</script>"
        path = self.write_tmp(report)
        code, out, _ = run("audit-summary", path, "--format", "html")
        self.assertEqual(code, 0)
        self.assertNotIn("<script>alert(1)</script>", out)
        self.assertIn("&lt;script&gt;", out)

    def test_invalid_report_rejected(self):
        report = self.load()
        report["findings"][0]["severity"] = "Severe"
        report["findings"][1]["id"] = "SEC-1"
        del report["findings"][2]["verification"]
        report["audit"]["mode"] = "Vibe Check"
        path = self.write_tmp(report)
        code, _, err = run("audit-summary", path, "--format", "md")
        self.assertEqual(code, 1)
        for fragment in ("severity", "id", "verification", "audit.mode"):
            self.assertIn(fragment, err)

    def test_every_mode_accepted(self):
        for mode in ("Full Audit", "Security Audit", "Bug Hunt", "Deep Investigation", "Change Review"):
            report = self.load()
            report["audit"]["mode"] = mode
            code, _, err = run("audit-summary", self.write_tmp(report))
            self.assertEqual(code, 0, f"{mode}: {err}")

    def test_unredacted_secret_rejected(self):
        report = self.load()
        report["findings"][0]["evidence"]["code"] = "const k = '" + SECRETS["stripe_live"] + "';"
        code, _, err = run("audit-summary", self.write_tmp(report))
        self.assertEqual(code, 1)
        self.assertIn("unredacted secret", err)

    def test_absolute_security_claim_warned(self):
        report = self.load()
        report["summary"]["executive_summary"] = "The app is completely secure."
        path = self.write_tmp(report)
        code, _, err = run("audit-summary", path, "--strict")
        self.assertEqual(code, 1)
        self.assertIn("completely secure", err)

    def test_duplicate_ids_and_unknown_root_cause(self):
        report = self.load()
        report["findings"][1]["id"] = report["findings"][0]["id"]
        report["summary"]["root_causes"][0]["finding_ids"].append("DS-BUG-999")
        code, _, err = run("audit-summary", self.write_tmp(report))
        self.assertEqual(code, 1)
        self.assertIn("duplicate", err)
        self.assertIn("DS-BUG-999", err)

    def test_compare(self):
        prev = self.load()
        cur = self.load()
        cur["findings"] = cur["findings"][1:]  # first finding absent
        cur["summary"]["root_causes"] = []
        cur["findings"][0]["severity"] = "Critical"
        code, out, _ = run("audit-summary", self.write_tmp(cur), "--compare", self.write_tmp(prev))
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual([m["previous_id"] for m in data["absent_from_current"]], [prev["findings"][0]["id"]])
        self.assertIn("NOT automatically fixed", data["note"])
        self.assertTrue(any(m["severity_change"] for m in data["matched"]))

    def test_template_and_bad_input(self):
        code, out, _ = run("audit-summary", "--template")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["schema_version"], "1.0")
        code, _, _ = run("audit-summary", "/nonexistent/report.json")
        self.assertEqual(code, 2)
        code, _, _ = run("audit-summary")
        self.assertEqual(code, 2)

    def test_output_file(self):
        out_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out_dir)
        target = os.path.join(out_dir, "r.html")
        code, _, _ = run("audit-summary", self.SAMPLE, "--format", "html", "-o", target)
        self.assertEqual(code, 0)
        with open(target, encoding="utf-8") as fh:
            self.assertTrue(fh.read().startswith("<!doctype html>"))

    def test_schema_file_matches_validator_enums(self):
        with open(os.path.join(REPO, "schemas", "audit-report.schema.json"), encoding="utf-8") as fh:
            schema = json.load(fh)
        sys.path.insert(0, os.path.join(SCRIPTS, "lib"))
        import importlib.machinery
        import importlib.util
        loader = importlib.machinery.SourceFileLoader("audit_summary", os.path.join(SCRIPTS, "audit-summary"))
        spec = importlib.util.spec_from_loader("audit_summary", loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        d = schema["$defs"]
        self.assertEqual(d["finding"]["properties"]["severity"]["enum"], mod.SEVERITIES)
        self.assertEqual(d["finding"]["properties"]["confidence"]["enum"], mod.CONFIDENCES)
        self.assertEqual(d["finding"]["properties"]["status"]["enum"], mod.STATUSES)
        self.assertEqual(d["category"]["enum"], list(mod.CATEGORIES))
        self.assertEqual(schema["properties"]["audit"]["properties"]["mode"]["enum"], mod.MODES)
        self.assertEqual(schema["properties"]["audit"]["properties"]["depth"]["enum"], mod.DEPTHS)
        try:
            import jsonschema  # optional
        except ImportError:
            return
        jsonschema.validate(self.load(), schema)


class TestReadOnly(FixtureCase):
    def test_scripts_do_not_modify_targets(self):
        for name, root in self.projects.items():
            before = tree_digest(root)
            run("detect-stack", root, "--json")
            run("detect-secrets", root, "--json", "--include-placeholders")
            run("dependency-audit", root, "--json", "--dry-run")
            run("dependency-audit", root, "--json", "--offline")
            self.assertEqual(before, tree_digest(root), f"{name} was modified")


class TestSkillPackage(unittest.TestCase):
    def test_frontmatter(self):
        with open(os.path.join(REPO, "SKILL.md"), encoding="utf-8") as fh:
            text = fh.read()
        m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertIsNotNone(m, "SKILL.md must start with YAML frontmatter")
        fm = m.group(1)
        name = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE).group(1).strip()
        desc = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE).group(1).strip()
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)
        self.assertNotIn("anthropic", name)
        self.assertNotIn("claude", name)
        self.assertTrue(0 < len(desc) <= 1024)
        self.assertNotRegex(desc, r"[<>]")
        self.assertLess(len(text.splitlines()), 500, "keep SKILL.md under 500 lines; move detail to references/")

    def test_skill_md_documents_modes_and_phases(self):
        with open(os.path.join(REPO, "SKILL.md"), encoding="utf-8") as fh:
            text = fh.read()
        for mode in ("Full Audit", "Security Audit", "Bug Hunt", "Deep Investigation", "Change Review"):
            self.assertIn(mode, text)
        for n in range(1, 10):
            self.assertIn(f"## Phase {n} ", text)
        for depth in ("Quick", "Standard", "Deep"):
            self.assertIn(f"**{depth}**", text)

    def test_all_relative_links_resolve(self):
        link = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
        broken = []
        for dirpath, dirnames, filenames in os.walk(REPO):
            dirnames[:] = [d for d in dirnames if d not in (".git",)]
            for fn in filenames:
                if not fn.endswith(".md"):
                    continue
                path = os.path.join(dirpath, fn)
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
                text = re.sub(r"````.*?````", "", text, flags=re.DOTALL)
                text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
                for target in link.findall(text):
                    if re.match(r"^(https?:|mailto:|#)", target):
                        continue
                    target = target.split("#", 1)[0]
                    if not target:
                        continue
                    if not os.path.exists(os.path.normpath(os.path.join(dirpath, target))):
                        broken.append(f"{os.path.relpath(path, REPO)} -> {target}")
        self.assertEqual(broken, [])

    def test_markdown_code_fences_balanced(self):
        unbalanced = []
        for dirpath, dirnames, filenames in os.walk(REPO):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            for fn in filenames:
                if not fn.endswith(".md"):
                    continue
                path = os.path.join(dirpath, fn)
                stack = []
                with open(path, encoding="utf-8") as fh:
                    for line in fh:
                        m = re.match(r"^\s*(`{3,})(.*)$", line.rstrip("\n"))
                        if not m:
                            continue
                        ticks, rest = m.group(1), m.group(2).strip()
                        if stack and len(ticks) >= len(stack[-1]) and not rest:
                            stack.pop()
                        else:
                            stack.append(ticks)
                if stack:
                    unbalanced.append(os.path.relpath(path, REPO))
        self.assertEqual(unbalanced, [])

    def test_scripts_have_usage_and_shebang(self):
        for script in ("detect-stack", "detect-secrets", "dependency-audit", "audit-summary"):
            path = os.path.join(SCRIPTS, script)
            with open(path, encoding="utf-8") as fh:
                self.assertTrue(fh.readline().startswith("#!/usr/bin/env python3"))
            if os.name != "nt":
                self.assertTrue(os.access(path, os.X_OK), f"{script} is not executable")
            code, out, _ = run(script, "--help")
            self.assertEqual(code, 0)
            self.assertIn("usage:", out)

    def test_repository_has_no_likely_secrets(self):
        code, out, _ = run("detect-secrets", REPO, "--json", "--exclude", "tests")
        data = json.loads(out)
        bad = [r for r in data["results"] if r["classification"] in ("likely-secret", "sensitive-file")]
        self.assertEqual(bad, [], f"unexpected secret candidates in repository: {bad}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
