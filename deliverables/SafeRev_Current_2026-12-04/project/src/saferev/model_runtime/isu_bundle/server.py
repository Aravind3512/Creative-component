"""Private-folder Linux Ollama setup. Python 3.9+, stdlib only, no model operations."""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import http.client
import json
import os
import platform
import resource
import selectors
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tarfile
import time
import uuid
from collections.abc import Callable, Iterator
from pathlib import Path, PurePosixPath
from typing import IO, cast
from urllib.parse import urljoin, urlsplit

VERSION = "saferev-isu-isolated-v1"
RUNTIME_VERSION = "0.35.0"
ASSET_URL = "https://github.com/ollama/ollama/releases/download/v0.35.0/ollama-linux-amd64.tar.zst"
ASSET_BYTES = 1427765407
ASSET_SHA = "1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525"
GIB = 1024**3
DEFAULTS: dict[str, int] = {
    "port": 11435,
    "session_seconds": 900,
    "cpu_threads": 4,
    "address_space_bytes": 16 * GIB,
    "log_bytes": 8 * 1024**2,
}
DIRS = (
    "config",
    "runtime",
    "runtime/downloads",
    "volume",
    "volume/models",
    "volume/identity",
    "volume/tmp",
    "volume/cache",
    "outputs",
    "run",
)


def encoded(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def fresh(path: Path, data: bytes) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())


class Layout:
    def __init__(self, root: Path) -> None:
        self.root = root.absolute()
        if self.root != self.root.resolve() or self.root in (
            Path("/"),
            Path.home(),
            Path("/home"),
            Path("/tmp"),
            Path("/usr"),
            Path("/etc"),
        ):
            raise ValueError(
                "Choose a new canonical private bundle directory, never a system/home root"
            )
        if self.root.exists() and (
            not self.root.is_dir() or self.root.stat().st_uid != os.getuid()
        ):
            raise ValueError("Bundle root must be a directory owned by this user")

    def path(self, relative: str) -> Path:
        parts = PurePosixPath(relative)
        if parts.is_absolute() or ".." in parts.parts:
            raise ValueError("Path must stay within bundle")
        path = self.root.joinpath(*parts.parts)
        current = path
        while current != self.root:
            if current.is_symlink():
                raise ValueError("Symlinked managed path rejected")
            current = current.parent
        return path

    def initialize(self) -> None:
        if not self.root.exists():
            self.root.mkdir(mode=0o700)
        if self.root.stat().st_mode & 0o022:
            raise ValueError("Bundle root cannot be writable by group/others")
        marker = self.path("run/owner.json")
        if marker.exists():
            self.verify()
            return
        allowed = {"isu_bundle", "README.md", "PLAN.md", "PROMPT.md", "CODE_MANIFEST.json"}
        if set(p.name for p in self.root.iterdir()) - allowed:
            raise ValueError(
                "Refusing unmanaged nonempty directory; preserve it and choose a new root"
            )
        for name in DIRS:
            self.path(name).mkdir(mode=0o700, exist_ok=True)
        fresh(self.path("config/server.json"), encoded(DEFAULTS))
        fresh(marker, encoded({"version": VERSION, "root": str(self.root), "uid": os.getuid()}))

    def verify(self) -> dict[str, int]:
        marker = self.path("run/owner.json")
        if json.loads(marker.read_bytes()) != {
            "version": VERSION,
            "root": str(self.root),
            "uid": os.getuid(),
        }:
            raise ValueError("Owner marker differs; no adoption/reset")
        for name in DIRS:
            path = self.path(name)
            if (
                not path.is_dir()
                or path.stat().st_uid != os.getuid()
                or path.stat().st_mode & 0o077
            ):
                raise ValueError("Managed directories must be private and user-owned: " + name)
        value = json.loads(self.path("config/server.json").read_bytes())
        if not isinstance(value, dict) or set(value) != set(DEFAULTS):
            raise ValueError("Configuration keys differ")
        limits = {
            "port": (11435, 11435),
            "session_seconds": (5, 900),
            "cpu_threads": (1, 4),
            "address_space_bytes": (GIB, 16 * GIB),
            "log_bytes": (1024, 8 * 1024**2),
        }
        for key, (low, high) in limits.items():
            if type(value[key]) is not int or not low <= value[key] <= high:
                raise ValueError("Configuration bound invalid: " + key)
        return {key: int(value[key]) for key in DEFAULTS}

    def output(self, operation: str) -> Path:
        self.verify()
        path = self.path(
            "outputs/"
            + operation
            + "-"
            + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
            + "-"
            + uuid.uuid4().hex[:10]
        )
        path.mkdir(mode=0o700)
        return path

    @contextlib.contextmanager
    def lock(self) -> Iterator[None]:
        self.verify()
        fd = os.open(self.path("run/operation.lock"), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "r+b") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield


def safe_environment(layout: Layout) -> dict[str, str]:
    result = {
        k: v for k, v in os.environ.items() if k in {"HOME", "USER", "LOGNAME", "LANG", "LC_ALL"}
    }
    result.update(
        PATH="/usr/bin:/bin",
        PYTHONDONTWRITEBYTECODE="1",
        OLLAMA_HOST="127.0.0.1:11435",
        OLLAMA_NO_CLOUD="1",
        OLLAMA_MODELS=str(layout.path("volume/models")),
        OLLAMA_NUM_PARALLEL="1",
        OLLAMA_MAX_LOADED_MODELS="1",
        OLLAMA_MAX_QUEUE="1",
        OLLAMA_CONTEXT_LENGTH="8192",
        OLLAMA_KEEP_ALIVE="0",
        OLLAMA_DEBUG_LOG_REQUESTS="false",
        TMPDIR=str(layout.path("volume/tmp")),
        XDG_CACHE_HOME=str(layout.path("volume/cache")),
    )
    if not result.get("HOME") or Path(result["HOME"]).absolute() != Path.home().absolute():
        raise ValueError("Original HOME must be present and preserved")
    return result


def sandbox_command(layout: Layout, command: list[str], *, network: bool = False) -> list[str]:
    home = Path.home().absolute()
    if home in (Path("/"), layout.root) or home != home.resolve():
        raise ValueError("Unsupported home mapping")
    return [
        "bwrap",
        "--unshare-user",
        "--unshare-pid",
        "--unshare-ipc",
        "--unshare-uts",
        "--die-with-parent",
        "--new-session",
        "--cap-drop",
        "ALL",
        "--ro-bind",
        "/",
        "/",
        "--dev",
        "/dev",
        "--proc",
        "/proc",
        "--tmpfs",
        "/tmp",
        "--tmpfs",
        "/run",
        "--tmpfs",
        str(home),
        "--ro-bind",
        str(layout.root),
        str(layout.root),
        "--bind",
        str(layout.path("volume")),
        str(layout.path("volume")),
        "--bind",
        str(layout.path("outputs")),
        str(layout.path("outputs")),
        "--dir",
        str(home / ".ollama"),
        "--bind",
        str(layout.path("volume/identity")),
        str(home / ".ollama"),
        "--chdir",
        str(layout.root),
        *([] if network else ["--unshare-net"]),
        "--",
        *command,
    ]


def check_port(port: int) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", port))


def doctor(layout: Layout) -> dict[str, object]:
    config = layout.verify()
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "amd64"):
        raise RuntimeError("Actual runtime requires Linux x86_64; local unit tests are separate")
    if sys.version_info < (3, 9):  # noqa: UP036 -- standalone export supports Python3.9
        raise RuntimeError("Python3.9+ required")
    for tool in ("bwrap", "zstd"):
        if shutil.which(tool, path="/usr/bin:/bin") is None:
            raise RuntimeError("Required existing tool missing: " + tool)
    if not hasattr(os, "sched_getaffinity"):
        raise RuntimeError("Linux CPU affinity support required")
    check_port(config["port"])
    name = ".isolation-probe-" + uuid.uuid4().hex
    identity = layout.path("volume/identity/" + name)
    probe = r"""
import os,pathlib,re,sys
root=pathlib.Path(sys.argv[1]); name=sys.argv[2]; home=pathlib.Path.home()
for directory in ('/',str(root),str(root/'runtime'),str(root/'config')):
    assert os.statvfs(directory).f_flag & os.ST_RDONLY, directory
allowed=(root/'volume',root/'outputs',home/'.ollama')
for line in pathlib.Path('/proc/self/mountinfo').read_text().splitlines():
    fields=line.split(); separator=fields.index('-'); filesystem=fields[separator+1]
    target=pathlib.Path(re.sub(r'\\([0-7]{3})',lambda m:chr(int(m.group(1),8)),fields[4]))
    if 'rw' not in fields[5].split(','): continue
    if any(target==p or p in target.parents for p in allowed): continue
    ephemeral=(home,pathlib.Path('/tmp'),pathlib.Path('/run'),pathlib.Path('/dev'))
    if filesystem=='tmpfs' and target in ephemeral: continue
    devices=target==pathlib.Path('/proc') or str(target).startswith(('/dev/','/proc/'))
    if filesystem in ('proc','devpts','tmpfs') and devices: continue
    raise AssertionError('Unexpected writable mount: '+str(target))
(home/'.ollama'/name).write_text(name)
assert (root/'volume'/'identity'/name).read_text()==name
print('ISOLATED')
"""
    completed = subprocess.run(
        sandbox_command(layout, [sys.executable, "-B", "-c", probe, str(layout.root), name]),
        env=safe_environment(layout),
        capture_output=True,
        timeout=10,
        check=False,
    )
    proof = {
        "returncode": completed.returncode,
        "stdout": completed.stdout.decode(errors="replace"),
        "stderr": completed.stderr.decode(errors="replace"),
    }
    if completed.returncode or completed.stdout.strip() != b"ISOLATED" or not identity.is_file():
        raise RuntimeError("Filesystem sandbox unavailable; no unsandboxed fallback: " + str(proof))
    if identity.read_text() != name:
        raise RuntimeError("Identity mapping proof differs")
    identity.unlink()  # Only this freshly created owned probe, never a user identity file.
    return {
        "isolation": proof,
        "python": platform.python_version(),
        "kernel": platform.release(),
        "machine": platform.machine(),
        "available_affinity": allowed_cpus(),
        "free_filesystem_bytes": shutil.disk_usage(layout.root).free,
        "personal_quota": "UNKNOWN",
        "inference_authorized": False,
    }


def extract_stream(stream: IO[bytes], destination: Path, max_bytes: int = 8 * GIB) -> None:
    total, count = 0, 0
    links: list[tuple[Path, str, bool]] = []
    with tarfile.open(fileobj=stream, mode="r|") as archive:
        for member in archive:
            parts = PurePosixPath(member.name)
            count += 1
            if (
                parts.is_absolute()
                or ".." in parts.parts
                or count > 50000
                or len(member.name) > 4096
            ):
                raise ValueError("Unsafe archive member")
            path = destination.joinpath(*parts.parts)
            if path == destination:
                if not member.isdir():
                    raise ValueError("Archive root is not a directory")
                continue
            total += member.size
            if member.size < 0 or total > max_bytes:
                raise ValueError("Expanded archive byte bound exceeded")
            if member.issym() or member.islnk():
                target = (
                    path.parent / member.linkname
                    if member.issym()
                    else destination / member.linkname
                )
                if not target.resolve().is_relative_to(destination.resolve()):
                    raise ValueError("Archive link escapes staging directory")
                links.append((path, member.linkname, member.islnk()))
                continue
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            if member.isdir():
                path.mkdir(mode=0o700, exist_ok=True)
            elif member.isfile():
                source = archive.extractfile(member)
                if source is None:
                    raise ValueError("Missing archive payload")
                fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
                with os.fdopen(fd, "wb") as handle:
                    shutil.copyfileobj(source, handle, 1024 * 1024)
                path.chmod(0o700 if member.mode & 0o111 else 0o600)
            else:
                raise ValueError("Archive devices/FIFOs/special files rejected")
    while links:
        pending = []
        for path, name, hard in links:
            target = (destination / name if hard else path.parent / name).resolve()
            if not target.is_relative_to(destination.resolve()):
                raise ValueError("Archive link escapes")
            if not target.exists():
                pending.append((path, name, hard))
                continue
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            if hard:
                if not target.is_file():
                    raise ValueError("Hardlink target must be a regular file")
                os.link(target, path)
            else:
                path.symlink_to(name)
        if len(pending) == len(links):
            raise ValueError("Archive links have a cycle or missing target")
        links = pending


def tree_hashes(directory: Path) -> dict[str, str]:
    result = {}
    for path in sorted(directory.rglob("*")):
        relative = str(path.relative_to(directory))
        if path.is_symlink():
            if not path.resolve().is_relative_to(directory.resolve()):
                raise ValueError("Runtime symlink escapes installation")
            result[relative] = "link:" + os.readlink(path)
        elif path.is_file():
            result[relative] = sha(path) + ":" + oct(stat.S_IMODE(path.stat().st_mode))
    return result


def runtime(layout: Layout) -> Path:
    directory = layout.path("runtime/ollama-0.35.0")
    receipt = json.loads(layout.path("run/installed.json").read_bytes())
    if receipt != {
        "version": RUNTIME_VERSION,
        "archive_sha256": ASSET_SHA,
        "files": tree_hashes(directory),
    }:
        raise ValueError("Installed runtime differs; no silent repair/reinstall")
    binary = directory / "bin/ollama"
    if binary.is_symlink() or not binary.is_file() or not os.access(binary, os.X_OK):
        raise ValueError("Pinned runtime executable missing/invalid")
    return binary


def allowed_cpus() -> list[int]:
    operation = "sched_getaffinity"
    getter = cast(Callable[[int], set[int]], getattr(os, operation))
    return sorted(getter(0))


def download_archive(partial: Path, output: Path) -> None:
    """At most3 HTTPS GETs including redirects; bounded body/time, no retry/proxy."""
    url = ASSET_URL
    observed = 0
    digest = hashlib.sha256()
    with partial.open("xb") as handle, wall_limit(600):
        for hop in range(3):
            parsed = urlsplit(url)
            if (
                parsed.scheme != "https"
                or parsed.hostname
                not in {
                    "github.com",
                    "release-assets.githubusercontent.com",
                    "objects.githubusercontent.com",
                }
                or parsed.username
                or parsed.password
                or parsed.port not in (None, 443)
            ):
                raise ValueError("Runtime redirect left the approved HTTPS hosts")
            connection = http.client.HTTPSConnection(parsed.hostname, timeout=10)
            try:
                path = parsed.path + (("?" + parsed.query) if parsed.query else "")
                connection.request("GET", path, headers={"User-Agent": "SafeRev-isolated-setup-v1"})
                response = connection.getresponse()
                if response.status in (301, 302, 303, 307, 308):
                    location = response.getheader("Location")
                    if not location or hop == 2:
                        raise ValueError("Runtime redirect missing or limit exceeded")
                    url = urljoin(url, location)
                    continue
                if response.status != 200:
                    raise ValueError("Runtime download HTTP status: " + str(response.status))
                length = response.getheader("Content-Length")
                if length is not None and int(length) != ASSET_BYTES:
                    raise ValueError("Runtime Content-Length differs")
                while True:
                    chunk = response.read(min(65536, ASSET_BYTES - observed + 1))
                    if not chunk:
                        break
                    if observed + len(chunk) > ASSET_BYTES:
                        raise ValueError("Runtime decoded body byte bound exceeded")
                    handle.write(chunk)
                    digest.update(chunk)
                    observed += len(chunk)
                handle.flush()
                os.fsync(handle.fileno())
                if observed != ASSET_BYTES or digest.hexdigest() != ASSET_SHA:
                    raise ValueError("Runtime archive size/hash differs; partial retained")
                fresh(
                    output / "download.json",
                    encoded(
                        {
                            "bytes": observed,
                            "sha256": ASSET_SHA,
                            "https_requests": hop + 1,
                            "retries": 0,
                        }
                    ),
                )
                return
            finally:
                connection.close()
        raise ValueError("Runtime redirect bound exhausted")


def install(layout: Layout, output: Path) -> dict[str, object]:
    doctor(layout)  # Prove isolation before spending the runtime download.
    if layout.path("run/installed.json").exists():
        return {"runtime": str(runtime(layout)), "cached": True, "downloads": 0}
    target = layout.path("runtime/ollama-0.35.0")
    if target.exists():
        raise ValueError("Unreceipted runtime exists; preserve it, do not overwrite")
    archive = layout.path("runtime/downloads/ollama-0.35.0.tar.zst")
    partial = layout.path("runtime/downloads/ollama-0.35.0.partial")
    if not archive.exists():
        if partial.exists():
            raise ValueError("Prior partial retained; no automatic retry/resume")
        if shutil.disk_usage(layout.root).free < 10 * GIB:
            raise RuntimeError(
                "Need at least10GiB filesystem headroom; personal quota still unknown"
            )
        download_archive(partial, output)
        partial.rename(archive)
    if archive.stat().st_size != ASSET_BYTES or sha(archive) != ASSET_SHA:
        raise ValueError("Cached archive differs; no network/replacement")
    staging = layout.path("runtime/staging-" + uuid.uuid4().hex)
    staging.mkdir(mode=0o700)
    with (
        (output / "decompress.log").open("xb") as log,
        subprocess.Popen(
            ["zstd", "-dc", str(archive)],
            stdout=subprocess.PIPE,
            stderr=log,
            env=safe_environment(layout),
        ) as process,
    ):
        try:
            if process.stdout is None:
                raise RuntimeError("Decompressor stdout missing")
            with wall_limit(600):
                extract_stream(process.stdout, staging)
                if process.wait(timeout=5) != 0:
                    raise ValueError("Runtime decompressor failed")
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
    binary = staging / "bin/ollama"
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise ValueError("Archive lacks executable bin/ollama; staging retained")
    receipt = {
        "version": RUNTIME_VERSION,
        "archive_sha256": ASSET_SHA,
        "files": tree_hashes(staging),
    }
    staging.rename(target)
    fresh(layout.path("run/installed.json"), encoded(receipt))
    return {
        "runtime": str(runtime(layout)),
        "cached": False,
        "bundle_dispatched_inference_calls": 0,
    }


@contextlib.contextmanager
def wall_limit(seconds: float) -> Iterator[None]:
    def expired(signum: int, frame: object) -> None:
        raise TimeoutError("Operation wall deadline exceeded")

    old = signal.signal(signal.SIGALRM, expired)
    previous = signal.getitimer(signal.ITIMER_REAL)
    began, failed = time.monotonic(), False
    effective = min(seconds, previous[0]) if previous[0] else seconds
    signal.setitimer(signal.ITIMER_REAL, effective)
    try:
        yield
    except BaseException:
        failed = True
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)
        remaining = previous[0] - (time.monotonic() - began)
        if previous[0] and (remaining > 0 or not failed):
            signal.setitimer(signal.ITIMER_REAL, max(0.000001, remaining), previous[1])


def child_limits(config: dict[str, int]) -> None:
    resource.setrlimit(resource.RLIMIT_AS, (config["address_space_bytes"],) * 2)
    affinity = allowed_cpus()[: config["cpu_threads"]]
    operation = "sched_setaffinity"
    setter = cast(Callable[[int, list[int]], None], getattr(os, operation))
    setter(0, affinity)
    os.nice(10)


def terminate_owned(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is None:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)


def watch_process(
    command: list[str],
    output: Path,
    config: dict[str, int],
    environment: dict[str, str],
    *,
    enforce_limits: bool = True,
) -> dict[str, object]:
    began = time.monotonic()
    log_bytes, disposition = 0, "EXITED"
    with (
        (output / "server.log").open("xb") as log,
        subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=environment,
            start_new_session=True,
            preexec_fn=(lambda: child_limits(config)) if enforce_limits else None,
        ) as process,
    ):
        try:
            if process.stdout is None:
                raise RuntimeError("Server log pipe missing")
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                while True:
                    if time.monotonic() - began >= config["session_seconds"]:
                        disposition = "WINDOW_ENDED"
                        break
                    events = selector.select(timeout=0.2)
                    if events:
                        data = os.read(process.stdout.fileno(), 65536)
                        if not data:
                            break
                        kept = data[: max(0, config["log_bytes"] - log_bytes)]
                        log.write(kept)
                        log.flush()
                        log_bytes += len(kept)
                        if len(kept) != len(data):
                            disposition = "LOG_LIMIT_STOPPED"
                            break
                    elif process.poll() is not None:
                        break
        except BaseException:
            disposition = "INTERRUPTED_OR_FAILED"
            raise
        finally:
            terminate_owned(process)
            lifecycle = {
                "disposition": disposition,
                "exit_code": process.returncode,
                "log_bytes": log_bytes,
                "seconds": time.monotonic() - began,
                "owned_wrapper_exited": process.poll() is not None,
                "descendants": "BWRAP_DEATH_POLICY_NOT_DIRECTLY_ENUMERATED",
                "bundle_dispatched_inference_calls": 0,
            }
            fresh(output / "lifecycle.json", encoded(lifecycle))
        return lifecycle


def serve(layout: Layout, output: Path) -> dict[str, object]:
    proof = doctor(layout)
    binary = runtime(layout)
    fresh(output / "isolation.json", encoded(proof))
    lifecycle = watch_process(
        sandbox_command(layout, [str(binary), "serve"], network=True),
        output,
        layout.verify(),
        safe_environment(layout),
    )
    if lifecycle["disposition"] != "WINDOW_ENDED":
        raise RuntimeError(
            "Server exited early or hit log limit; retained lifecycle/log explains it"
        )
    return lifecycle


def health(layout: Layout, output: Path) -> dict[str, object]:
    port = layout.verify()["port"]
    records: dict[str, object] = {}
    for endpoint in ("version", "tags", "ps"):
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            with wall_limit(6):
                connection.request("GET", "/api/" + endpoint)
                response = connection.getresponse()
                raw = response.read(1_000_001)
            fresh(output / (endpoint + ".raw.json"), raw)
            if response.status != 200 or len(raw) > 1_000_000:
                raise ValueError("Metadata HTTP status/byte bound failed")
            value = json.loads(raw)
            if not isinstance(value, dict):
                raise ValueError("Metadata JSON must be an object")
            if endpoint == "version" and value.get("version") != RUNTIME_VERSION:
                raise ValueError("Remote runtime version differs")
            if endpoint in ("tags", "ps") and not isinstance(value.get("models"), list):
                raise ValueError("Model inventory shape missing")
            records[endpoint] = value
        finally:
            connection.close()
    return {
        "metadata": records,
        "bundle_dispatched_inference_calls": 0,
        "model_readiness": "NOT_QUALIFIED",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("init", "doctor", "install", "serve", "health"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    os.umask(0o077)
    layout = Layout(args.root)
    if args.operation == "init":
        layout.initialize()
        print("Initialized private layout; no download/model/server")
        return
    output = layout.output(args.operation)
    result: dict[str, object] = {"operation": args.operation, "inference_authorized": False}
    try:
        # Metadata may run alongside the foreground server; mutations share one lock.
        with contextlib.nullcontext() if args.operation == "health" else layout.lock():
            actions = {
                "doctor": lambda: doctor(layout),
                "install": lambda: install(layout, output),
                "serve": lambda: serve(layout, output),
                "health": lambda: health(layout, output),
            }
            limits = {"doctor": 20, "install": 1500, "serve": 1140, "health": 18}
            with wall_limit(limits[args.operation]):
                result.update(status="COMPLETED", result=actions[args.operation]())
    except BaseException as failure:
        result.update(status="FAILED", error=type(failure).__name__ + ": " + str(failure))
        fresh(output / "result.json", encoded(result))
        print(str(output), file=sys.stderr)
        raise
    fresh(output / "result.json", encoded(result))
    print(str(output))


if __name__ == "__main__":
    main()
