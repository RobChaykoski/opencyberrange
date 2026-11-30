"""Decide whether a lab's flag may be rotated for a session.

The launcher grades a session against ``OCR{<base>_<hex>}`` when it rotates: a
render contract writes that value to ``flag_path``, a compose ``FLAG`` entry is
replaced, or a topology node serves it as ``OCR_FLAG``.

Rotation is only safe when the learner can reach the rotated value. It is not
safe when the base value survives somewhere else the learner looks -- a banner,
an access log, a pcap, a web comment, a split flag assembled from two files.
The learner then finds ``OCR{<base>}``, the platform expects
``OCR{<base>_<hex>}``, and a correct flag is refused.

Denying a correct flag is the worst outcome this platform can produce, worse
than a public static value. So the launcher asks this module first and falls
back to static grading whenever the answer is uncertain. The same module backs
``scripts/audit-flag-rotation.py``, so the tree and the runtime cannot drift.
"""

from __future__ import annotations

import json
import posixpath
import re
import shlex
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import yaml

FLAG_RE = re.compile(r"OCR\{[^}\n]{1,120}\}")
INNER_RE = re.compile(r"^[a-z0-9][a-z0-9_\-]{3,}$")
FRAGMENT = 6
TEXT_SUFFIXES = {
    ".yaml", ".yml", ".md", ".py", ".sh", ".json", ".txt", ".js", ".vue",
    ".conf", ".html", ".php", ".csv", ".xml", ".ini", ".cfg", ".j2", ".tpl",
}
SKIP_NAMES = {"lab.yaml", "README.md"}
TEMPLATE_MARKERS = (
    "<", "...", "your", "example", "sample", "xxx", "todo",
    "redacted", "token", "demo", "session_flag", "pytest", "test",
)
COPY_RE = re.compile(r"^\s*(COPY|ADD)\s+(.+)$", re.IGNORECASE)


@dataclass(frozen=True)
class Finding:
    kind: str
    file: str
    line: int
    detail: str


@dataclass(frozen=True)
class Rotation:
    flag: str
    mode: str  # render | topology | env | none
    sound: bool
    findings: tuple[Finding, ...] = field(default_factory=tuple)


def labs_root() -> Path:
    import os

    configured = Path(os.environ.get("LABS_DIR", "/labs"))
    if configured.is_dir():
        return configured
    return Path(__file__).resolve().parents[3] / "labs"


def find_lab_dir(slug: str) -> Path | None:
    root = labs_root()
    if not root.is_dir():
        return None
    for candidate in root.rglob(f"{slug}/lab.yaml"):
        return candidate.parent
    return None


@lru_cache(maxsize=512)
def allows_rotation(lab_dir: Path) -> bool:
    """True only when the rotated value is the value the learner can find."""
    return inspect(lab_dir).sound


def allows_rotation_for_slug(slug: str) -> bool:
    lab_dir = find_lab_dir(slug)
    if lab_dir is None:
        # Unknown lab: do not seed. A missing lab is already a spawn error.
        return False
    return allows_rotation(lab_dir)


@lru_cache(maxsize=512)
def inspect(lab_dir: Path) -> Rotation:
    lab_dir = Path(lab_dir)
    data = _load_yaml(lab_dir / "lab.yaml")
    compose = _load_yaml(lab_dir / "docker-compose.yml")
    flag = str(data.get("flag") or "").strip()
    path = str(data.get("flag_path") or "").strip()
    service = str(data.get("flag_service") or "").strip()
    command = data.get("flag_command") or []
    render = bool(path.startswith("/") and service and command)
    env = [
        (svc, key, value)
        for svc, key, value in _env_entries(compose)
        if (key.upper() == "FLAG" or key.upper().endswith("_FLAG")) and value == flag
    ]
    topology = [
        (name, str(node.get("service") or name), str(node["flag"]))
        for name, node in _topology_nodes(compose)
        if node.get("flag") and str(node["flag"]) == flag
    ]
    mode = (
        "render" if render
        else "topology" if topology
        else "env" if env
        else "none"
    )
    if mode == "none" or not _real(flag):
        return Rotation(flag=flag, mode=mode, sound=True)

    findings = list(
        _scan(lab_dir, flag, path if render else "", env, mode == "render")
    )
    return Rotation(
        flag=flag,
        mode=mode,
        sound=not findings,
        findings=tuple(findings),
    )


def _load_yaml(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {}
    return data if isinstance(data, dict) else {}


def is_real_flag(value: str) -> bool:
    """Public predicate: a graded flag rather than a template or demo value."""
    return _real(value)


def _real(value: str) -> bool:
    if not value.startswith("OCR{") or not value.endswith("}"):
        return False
    inner = value[4:-1]
    if not INNER_RE.match(inner):
        return False
    lowered = inner.lower()
    return not any(marker in lowered for marker in TEMPLATE_MARKERS)


def _env_entries(compose: dict) -> list[tuple[str, str, str]]:
    entries: list[tuple[str, str, str]] = []
    for name, service in (compose.get("services") or {}).items():
        if not isinstance(service, dict):
            continue
        environment = service.get("environment")
        if isinstance(environment, dict):
            entries.extend((str(name), str(k), str(v)) for k, v in environment.items())
        elif isinstance(environment, list):
            for item in environment:
                if isinstance(item, str) and "=" in item:
                    key, value = item.split("=", 1)
                    entries.append((str(name), key, value))
    return entries


def _topology_nodes(compose: dict):
    block = compose.get("x-ocr-topology")
    if not isinstance(block, dict):
        return []
    return [
        (str(name), node)
        for name, node in (block.get("nodes") or {}).items()
        if isinstance(node, dict)
    ]


def _scan(
    lab_dir: Path,
    flag: str,
    flag_path: str,
    env: list[tuple[str, str, str]],
    render: bool,
):
    inner = flag[4:-1]
    fragments = {inner[:FRAGMENT], inner[-FRAGMENT:]}
    copies = _copy_destinations(lab_dir)
    env_keys = {key for _svc, key, _value in env}
    if render:
        env_keys.add("LAB_FLAG")

    for path, text in _iter_text(lab_dir):
        rel = path.relative_to(lab_dir).as_posix()
        targets = copies.get(rel, [])
        at_declared_path = bool(
            render and any(_is_declared_path(t, flag_path) for t in targets)
        )
        in_compose = rel == "docker-compose.yml"
        for number, line in enumerate(text.splitlines(), 1):
            line = line.replace("{{", "{").replace("}}", "}")
            if flag in line:
                if at_declared_path:
                    continue
                if render and Path(rel).name.startswith("Dockerfile") and flag_path in line:
                    continue
                if Path(rel).name.startswith("Dockerfile") and _dockerfile_env_line(line, env_keys):
                    continue
                if in_compose and _compose_line_declared(line, env):
                    continue
                if _reads_rotated_env(line, env_keys):
                    continue
                yield Finding(
                    "static flag baked outside the rotation path",
                    rel,
                    number,
                    line.strip()[:180],
                )
                continue
            if "OCR{" not in line:
                continue
            if any(fragment in line for fragment in fragments):
                yield Finding(
                    "flag split across files",
                    rel,
                    number,
                    line.strip()[:180],
                )


def _compose_line_declared(line: str, env) -> bool:
    stripped = line.strip()
    if not any(key in stripped for key in ("FLAG", "flag")):
        return False
    return any(value in stripped for _svc, _key, value in env)


def _reads_rotated_env(line: str, env_keys: set[str]) -> bool:
    """True when the value is only a fallback for an environment variable.

    ``FLAG = os.environ.get("LAB_FLAG", "OCR{...}")`` and
    ``${LAB_FLAG:-OCR{...}}`` both render the rotated value at runtime; the
    literal is unreachable while the variable is set.
    """
    if not any(key in line for key in env_keys):
        return False
    return any(
        marker in line
        for marker in ("environ", "getenv", "${", "$LAB_FLAG", "$FLAG")
    )


def _dockerfile_env_line(line: str, env_keys: set[str]) -> bool:
    """``ENV FLAG=...`` or a continuation ``FLAG=...`` is replaced by compose."""
    stripped = line.strip().upper()
    return any(f"{key.upper()}=" in stripped for key in env_keys)


def _iter_text(lab_dir: Path):
    for path in sorted(lab_dir.rglob("*")):
        if not path.is_file() or path.name in SKIP_NAMES:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and not path.name.startswith("Dockerfile"):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if "OCR{" in text:
            yield path, text


def _copy_destinations(lab_dir: Path) -> dict[str, list[str]]:
    mapping: dict[str, list[str]] = {}
    for dockerfile in lab_dir.rglob("Dockerfile*"):
        try:
            lines = dockerfile.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        base = dockerfile.parent
        workdir = "/"
        for line in lines:
            stripped = line.strip()
            if stripped.upper().startswith("WORKDIR "):
                workdir = posixpath.normpath(
                    posixpath.join(workdir, stripped.split(None, 1)[1].strip())
                )
                continue
            match = COPY_RE.match(line)
            if not match:
                continue
            body = match.group(2).strip()
            if body.startswith("["):
                try:
                    parts = json.loads(body)
                except json.JSONDecodeError:
                    continue
            else:
                parts = [part for part in shlex.split(body) if not part.startswith("--")]
            if len(parts) < 2:
                continue
            *sources, destination = parts
            if not destination.startswith("/"):
                destination = posixpath.join(workdir, destination)
            destination = posixpath.normpath(destination) or "/"
            for source in sources:
                for path in _expand_source(base, source):
                    rel = path.relative_to(lab_dir).as_posix()
                    if len(sources) > 1 and path.is_file():
                        target = posixpath.join(destination, path.name)
                    else:
                        target = destination
                    mapping.setdefault(rel, []).append(target)
    return mapping


def _expand_source(base: Path, source: str) -> list[Path]:
    if any(ch in source for ch in "*?["):
        try:
            return [p for p in base.glob(source) if p.is_file() or p.is_dir()]
        except (OSError, ValueError):
            return []
    path = (base / source).resolve()
    if not path.exists():
        return []
    if path.is_file():
        return [path]
    return [p for p in path.rglob("*") if p.is_file()]


def _is_declared_path(target: str, flag_path: str) -> bool:
    if target == flag_path:
        return True
    return flag_path.startswith(target.rstrip("/") + "/")
