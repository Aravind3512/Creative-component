"""Offline setup self-tests. No real Ollama, downloads, external API or model calls."""

from __future__ import annotations

import argparse
import ast
import http.client
import io
import json
import os
import platform
import re
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from . import server

TEST_PARENT: Path | None = None


def archive(items: list[tuple[str, bytes, bytes, str]]) -> io.BytesIO:
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as handle:
        for name, data, kind, link in items:
            item = tarfile.TarInfo(name)
            item.type, item.linkname = kind, link
            item.size = len(data) if kind == tarfile.REGTYPE else 0
            item.mode = 0o4755
            handle.addfile(item, io.BytesIO(data) if item.size else None)
    stream.seek(0)
    return stream


class BundleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(dir=TEST_PARENT)
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.layout = server.Layout(self.base / "bundle")
        self.layout.initialize()

    def test_init_idempotent_preserves_volume(self) -> None:
        model = self.layout.path("volume/models/owned")
        model.write_bytes(b"EXISTING_LOCAL_BYTES")
        initial = self.layout.path("config/server.json").read_bytes()
        self.layout.initialize()
        self.assertEqual(model.read_bytes(), b"EXISTING_LOCAL_BYTES")
        self.assertEqual(initial, self.layout.path("config/server.json").read_bytes())

    def test_unmanaged_directory_is_not_adopted(self) -> None:
        foreign = self.base / "foreign"
        foreign.mkdir()
        (foreign / "user-file").write_text("keep")
        with self.assertRaisesRegex(ValueError, "unmanaged"):
            server.Layout(foreign).initialize()
        self.assertEqual((foreign / "user-file").read_text(), "keep")

    def test_symlink_and_system_roots_rejected(self) -> None:
        link = self.base / "link"
        link.symlink_to(self.layout.root, target_is_directory=True)
        for root in (link, Path.home(), Path("/")):
            with self.subTest(root=root), self.assertRaises(ValueError):
                server.Layout(root)
        outside = self.base / "outside"
        outside.mkdir()
        modeldir = self.layout.path("volume/models")
        modeldir.rmdir()
        modeldir.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.layout.verify()
        self.assertEqual(list(outside.iterdir()), [])

    def test_private_directory_and_marker_required(self) -> None:
        self.layout.path("volume").chmod(0o777)
        with self.assertRaises(ValueError):
            self.layout.verify()
        self.layout.path("volume").chmod(0o700)
        self.layout.path("run/owner.json").write_text("{}")
        with self.assertRaises(ValueError):
            self.layout.verify()

    def test_paths_cannot_escape(self) -> None:
        for name in ("../escape", "/etc/passwd", "volume/../../escape"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.layout.path(name)

    def test_config_rejects_public_binding_extra_keys_bool_and_excess(self) -> None:
        for changes in (
            {"port": 0},
            {"port": True},
            {"host": "0.0.0.0"},
            {"session_seconds": 901},
            {"cpu_threads": 40},
            {"address_space_bytes": 1024 * server.GIB},
            {"log_bytes": 0},
        ):
            value = {**server.DEFAULTS, **changes}
            self.layout.path("config/server.json").write_bytes(server.encoded(value))
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.layout.verify()

    def test_output_receipts_unique_and_no_overwrite(self) -> None:
        a, b = self.layout.output("test"), self.layout.output("test")
        self.assertNotEqual(a, b)
        server.fresh(a / "result", b"kept")
        with self.assertRaises(FileExistsError):
            server.fresh(a / "result", b"changed")
        self.assertEqual((a / "result").read_bytes(), b"kept")

    def test_single_operation_lock(self) -> None:
        with self.layout.lock(), self.assertRaises(BlockingIOError), self.layout.lock():
            self.fail("concurrent mutation should not enter")

    def test_environment_keeps_home_but_excludes_credentials(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "OLLAMA_API_KEY": "SECRET_SENTINEL",
                "SSH_AUTH_SOCK": "PRIVATE_SOCKET",
                "LD_PRELOAD": "BAD",
                "HTTP_PROXY": "BAD",
            },
        ):
            environment = server.safe_environment(self.layout)
        self.assertEqual(environment["HOME"], os.environ["HOME"])
        self.assertEqual(environment["OLLAMA_NO_CLOUD"], "1")
        self.assertEqual(environment["OLLAMA_MODELS"], str(self.layout.path("volume/models")))
        self.assertTrue(
            all(
                k not in environment
                for k in ("OLLAMA_API_KEY", "SSH_AUTH_SOCK", "LD_PRELOAD", "HTTP_PROXY")
            )
        )

    def test_sandbox_home_mounts_network_and_readonly_code(self) -> None:
        command = server.sandbox_command(self.layout, ["/bin/true"])
        self.assertIn("--unshare-net", command)
        self.assertIn("--die-with-parent", command)
        self.assertIn("--unshare-pid", command)
        for target in ("/tmp", "/run", str(Path.home())):
            self.assertIn(
                ["--tmpfs", target], [command[i : i + 2] for i in range(len(command) - 1)]
            )
        self.assertNotIn("--unshare-net", server.sandbox_command(self.layout, ["x"], network=True))
        self.assertNotIn("--setenv", command)
        self.assertIn(str(self.layout.path("volume/identity")), command)
        self.assertNotIn("0.0.0.0", command)

    def test_probe_syntax_and_mount_regex_are_valid(self) -> None:
        tree = ast.parse(Path(server.__file__).read_text())
        assignment = next(
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "probe" for t in n.targets)
        )
        value = assignment.value
        assert isinstance(value, ast.Constant) and isinstance(value.value, str)
        probe = value.value
        child = ast.parse(probe)
        call = next(
            n
            for n in ast.walk(child)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr == "sub"
        )
        pattern_node = call.args[0]
        assert isinstance(pattern_node, ast.Constant) and isinstance(pattern_node.value, str)
        pattern = pattern_node.value
        self.assertEqual(
            re.sub(pattern, lambda m: chr(int(m.group(1), 8)), r"/path\040space"), "/path space"
        )
        self.assertIn("Unexpected writable mount", probe)

    def test_other_os_cannot_claim_runtime_ready(self) -> None:
        with (
            mock.patch.object(platform, "system", return_value="Darwin"),
            self.assertRaisesRegex(RuntimeError, "Linux"),
        ):
            server.doctor(self.layout)

    def test_busy_port_is_not_taken_or_killed(self) -> None:
        with socket.socket() as owner:
            owner.bind(("127.0.0.1", 0))
            owner.listen()
            port = owner.getsockname()[1]
            with self.assertRaises(OSError):
                server.check_port(port)
            self.assertEqual(owner.getsockname()[1], port)

    def test_safe_archive_preserves_binary_and_internal_link(self) -> None:
        stage = self.base / "stage"
        stage.mkdir()
        stream = archive(
            [
                ("bin/ollama", b"fake", tarfile.REGTYPE, ""),
                ("lib/model", b"data", tarfile.REGTYPE, ""),
                ("lib/alias", b"", tarfile.SYMTYPE, "model"),
            ]
        )
        server.extract_stream(stream, stage)
        self.assertEqual((stage / "lib/alias").read_bytes(), b"data")
        self.assertEqual((stage / "bin/ollama").stat().st_mode & 0o7777, 0o700)

    def test_archive_escape_devices_fifo_duplicate_and_expansion_rejected(self) -> None:
        attacks = [
            ("../escape", b"x", tarfile.REGTYPE, ""),
            ("/outside", b"x", tarfile.REGTYPE, ""),
            ("lib/link", b"", tarfile.SYMTYPE, "../../outside"),
            ("device", b"", tarfile.CHRTYPE, ""),
            ("fifo", b"", tarfile.FIFOTYPE, ""),
            ("large", b"abc", tarfile.REGTYPE, ""),
        ]
        for index, item in enumerate(attacks):
            stage = self.base / f"attack-{index}"
            stage.mkdir()
            with self.subTest(item=item), self.assertRaises(ValueError):
                server.extract_stream(archive([item]), stage, max_bytes=2)
        stage = self.base / "duplicate"
        stage.mkdir()
        with self.assertRaises(FileExistsError):
            server.extract_stream(
                archive([("same", b"a", tarfile.REGTYPE, ""), ("same", b"b", tarfile.REGTYPE, "")]),
                stage,
            )
        self.assertFalse((self.base / "escape").exists())

    def make_runtime(self) -> Path:
        directory = self.layout.path("runtime/ollama-0.35.0")
        (directory / "bin").mkdir(parents=True)
        binary = directory / "bin/ollama"
        binary.write_bytes(b"FAKE")
        binary.chmod(0o700)
        receipt = {
            "version": server.RUNTIME_VERSION,
            "archive_sha256": server.ASSET_SHA,
            "files": server.tree_hashes(directory),
        }
        server.fresh(self.layout.path("run/installed.json"), server.encoded(receipt))
        return binary

    def test_cached_runtime_no_download_and_tamper_fails(self) -> None:
        binary = self.make_runtime()
        with (
            mock.patch.object(server, "doctor", return_value={"mock": True}),
            mock.patch.object(
                server, "download_archive", side_effect=AssertionError("no download")
            ),
        ):
            result = server.install(self.layout, self.layout.output("install"))
        self.assertTrue(result["cached"])
        self.assertEqual(result["downloads"], 0)
        binary.write_bytes(b"CHANGED")
        with self.assertRaises(ValueError):
            server.runtime(self.layout)

    def test_partial_download_is_retained_without_retry(self) -> None:
        partial = self.layout.path("runtime/downloads/ollama-0.35.0.partial")
        partial.write_bytes(b"INTERRUPTED")
        with (
            mock.patch.object(server, "doctor", return_value={}),
            mock.patch.object(server, "download_archive", side_effect=AssertionError("no repeat")),
            self.assertRaisesRegex(ValueError, "partial retained"),
        ):
            server.install(self.layout, self.layout.output("install"))
        self.assertEqual(partial.read_bytes(), b"INTERRUPTED")

    def test_bad_cache_is_retained_without_network(self) -> None:
        cached = self.layout.path("runtime/downloads/ollama-0.35.0.tar.zst")
        cached.write_bytes(b"BAD")
        with (
            mock.patch.object(server, "doctor", return_value={}),
            mock.patch.object(server, "download_archive", side_effect=AssertionError("no network")),
            self.assertRaisesRegex(ValueError, "Cached archive differs"),
        ):
            server.install(self.layout, self.layout.output("install"))
        self.assertEqual(cached.read_bytes(), b"BAD")

    def test_download_body_limit_and_https_redirect_policy(self) -> None:
        class Response:
            status = 200

            def getheader(self, key: str) -> str | None:
                return None

            def read(self, n: int) -> bytes:
                return b"oversized"

        connection = mock.Mock()
        connection.getresponse.return_value = Response()
        with (
            mock.patch.object(http.client, "HTTPSConnection", return_value=connection),
            mock.patch.object(server, "ASSET_BYTES", 2),
            self.assertRaisesRegex(ValueError, "byte bound"),
        ):
            server.download_archive(self.base / "partial", self.layout.output("install"))
        self.assertEqual((self.base / "partial").read_bytes(), b"")
        self.assertEqual(connection.request.call_count, 1)
        with (
            mock.patch.object(server, "ASSET_URL", "http://unapproved.test/asset"),
            self.assertRaisesRegex(ValueError, "approved HTTPS"),
        ):
            server.download_archive(self.base / "otherpartial", self.layout.output("install"))

    def test_download_exact_hash_and_redirect_bound(self) -> None:
        import hashlib

        connection = mock.Mock()
        response = connection.getresponse.return_value
        response.status = 200
        response.getheader.return_value = "3"
        response.read.side_effect = [b"abc", b""]
        output = self.layout.output("download")
        with (
            mock.patch.object(http.client, "HTTPSConnection", return_value=connection),
            mock.patch.object(server, "ASSET_BYTES", 3),
            mock.patch.object(server, "ASSET_SHA", hashlib.sha256(b"abc").hexdigest()),
        ):
            server.download_archive(self.base / "good", output)
        self.assertEqual((self.base / "good").read_bytes(), b"abc")
        self.assertEqual(json.loads((output / "download.json").read_bytes())["bytes"], 3)
        response.status = 302
        response.getheader.return_value = server.ASSET_URL
        with (
            mock.patch.object(http.client, "HTTPSConnection", return_value=connection),
            self.assertRaisesRegex(ValueError, "limit exceeded"),
        ):
            server.download_archive(self.base / "redirect", self.layout.output("redirect"))
        self.assertEqual(connection.request.call_count, 4)  # One success plus three redirects.

    def test_metadata_get_only_and_raw_retained_before_validation(self) -> None:
        values = [{"version": server.RUNTIME_VERSION}, {"models": []}, {"models": []}]
        connection = mock.Mock()
        response = connection.getresponse.return_value
        response.status = 200
        response.read.side_effect = [json.dumps(v).encode() for v in values]
        with mock.patch.object(http.client, "HTTPConnection", return_value=connection):
            result = server.health(self.layout, self.layout.output("health"))
        self.assertEqual(result["bundle_dispatched_inference_calls"], 0)
        self.assertEqual(
            connection.request.call_args_list,
            [mock.call("GET", "/api/" + name) for name in ("version", "tags", "ps")],
        )
        for raw in (b"not json", b'{"version":"wrong"}', b"x" * 1_000_001):
            output = self.layout.output("bad-health")
            response.read.side_effect = None
            response.read.return_value = raw
            with (
                mock.patch.object(http.client, "HTTPConnection", return_value=connection),
                self.assertRaises(ValueError),
            ):
                server.health(self.layout, output)
            self.assertEqual((output / "version.raw.json").read_bytes(), raw)

    def test_timeout_log_bound_and_owned_cleanup_with_real_fake_processes(self) -> None:
        for label, program in [
            ("window", "import time;time.sleep(10)"),
            ("logs", 'import sys;sys.stdout.write("x"*10000);sys.stdout.flush()'),
        ]:
            with self.subTest(label=label):
                config = {**server.DEFAULTS, "session_seconds": 1, "log_bytes": 100}
                out = self.layout.output(label)
                result = server.watch_process(
                    [sys.executable, "-B", "-c", program],
                    out,
                    config,
                    server.safe_environment(self.layout),
                    enforce_limits=False,
                )
                self.assertTrue(result["owned_wrapper_exited"])
                self.assertLessEqual((out / "server.log").stat().st_size, 100)
                self.assertIn(result["disposition"], ("WINDOW_ENDED", "LOG_LIMIT_STOPPED"))
                self.assertEqual(json.loads((out / "lifecycle.json").read_bytes()), result)

    def test_fake_launch_failure_does_not_kill_unrelated_process(self) -> None:
        other = subprocess.Popen([sys.executable, "-B", "-c", "import time;time.sleep(10)"])
        self.addCleanup(other.wait)
        self.addCleanup(other.terminate)
        with self.assertRaises(FileNotFoundError):
            server.watch_process(
                ["/not/a/program"],
                self.layout.output("serve"),
                server.DEFAULTS,
                server.safe_environment(self.layout),
                enforce_limits=False,
            )
        self.assertIsNone(other.poll())

    @unittest.skipUnless(
        platform.system() == "Linux", "real Linux resource limits require target run"
    )
    def test_linux_resource_limits_on_fake_child(self) -> None:
        out = self.layout.output("limits")
        config = {**server.DEFAULTS, "cpu_threads": 1}
        program = (
            "import os,resource;print(len(os.sched_getaffinity(0)));"
            "print(resource.getrlimit(resource.RLIMIT_AS)[0])"
        )
        result = server.watch_process(
            [sys.executable, "-B", "-c", program], out, config, server.safe_environment(self.layout)
        )
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual((out / "server.log").read_text().splitlines(), ["1", str(16 * server.GIB)])

    def test_forward_symlink_chain_and_cycle(self) -> None:
        stage = self.base / "chain"
        stage.mkdir()
        server.extract_stream(
            archive(
                [
                    ("lib/a", b"", tarfile.SYMTYPE, "b"),
                    ("lib/b", b"", tarfile.SYMTYPE, "real"),
                    ("lib/real", b"payload", tarfile.REGTYPE, ""),
                ]
            ),
            stage,
        )
        self.assertEqual((stage / "lib/a").read_bytes(), b"payload")
        bad = self.base / "cycle"
        bad.mkdir()
        with self.assertRaisesRegex(ValueError, "cycle"):
            server.extract_stream(
                archive([("a", b"", tarfile.SYMTYPE, "b"), ("b", b"", tarfile.SYMTYPE, "a")]), bad
            )

    def test_nested_deadline_does_not_extend_outer_bound(self) -> None:
        with self.assertRaises(TimeoutError), server.wall_limit(0.02), server.wall_limit(1):
            time.sleep(0.1)

    def test_shutdown_exit_race_still_waits(self) -> None:
        process = mock.Mock()
        process.poll.return_value = None
        with mock.patch.object(os, "killpg", side_effect=ProcessLookupError):
            server.terminate_owned(process)
        process.wait.assert_called_once_with(timeout=5)

    def test_probe_allows_proc_root_but_rejects_unexpected_writable_mount(self) -> None:
        # Inspect the actual embedded assertion program without executing its writes.
        tree = ast.parse(Path(server.__file__).read_text())
        assignment = next(
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "probe" for t in n.targets)
        )
        value = assignment.value
        assert isinstance(value, ast.Constant) and isinstance(value.value, str)
        program = value.value
        check = program.split("(home/'.ollama'/name).write_text", 1)[0]
        proc_line = "1 0 0:1 / /proc rw - proc proc rw"
        unexpected = "2 0 0:2 / /outside rw - nfs host:/ rw"
        fake = mock.Mock()
        fake.f_flag = os.ST_RDONLY
        arguments = ["probe", str(self.layout.root), "mock-name"]
        with (
            mock.patch.object(sys, "argv", arguments),
            mock.patch.object(os, "statvfs", return_value=fake),
            mock.patch.object(Path, "read_text", return_value=proc_line),
        ):
            exec(compile(check, "<probe assertions>", "exec"), {})
        with (
            mock.patch.object(sys, "argv", arguments),
            mock.patch.object(os, "statvfs", return_value=fake),
            mock.patch.object(Path, "read_text", return_value=proc_line + "\n" + unexpected),
            self.assertRaisesRegex(AssertionError, "Unexpected writable mount"),
        ):
            exec(compile(check, "<probe assertions>", "exec"), {})

    def test_nested_wall_deadline(self) -> None:
        with self.assertRaises(TimeoutError), server.wall_limit(0.02):
            time.sleep(0.1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    layout = server.Layout(args.root)
    layout.verify()
    global TEST_PARENT
    TEST_PARENT = layout.path("volume/tmp")
    output = layout.output("selftest")
    with (output / "selftest.txt").open("x") as log:
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(BundleTests)
        )
    server.fresh(
        output / "result.json",
        server.encoded(
            {
                "passed": result.wasSuccessful(),
                "tests": result.testsRun,
                "skips": len(result.skipped),
                "platform": platform.system(),
                "python": platform.python_version(),
                "model_calls": 0,
                "namespace_proof": "NOT_TESTED_BY_MOCK_SUITE; RUN_DOCTOR",
            }
        ),
    )
    print(output)
    if not result.wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
