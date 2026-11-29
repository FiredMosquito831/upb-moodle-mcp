"""OpenCode 2 preview: serverul MCP se scrie in `mcp.servers` din opencode.json.

Atenție: OpenCode 1 folosește `mcp.<nume>`, iar OpenCode 2 folosește `mcp.servers.<nume>`.
Ambele folosesc același fișier (`~/.config/opencode/opencode.json`, respectiv `<proiect>/opencode.json`),
deci adaptorul atinge **doar** cheia `mcp.servers` și lasă celelalte chei (inclusiv `mcp.<nume>`) intacte.
Astfel cele două versiuni pot fi instalate simultan, fără să se suprascrie.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .base import PLUGIN, Capabilities, Ctx, Harness, Step, server_command

KEY = f"mcp.servers.{PLUGIN}"


def _read(path: Path) -> dict:
    if not path.exists():
        return {"$schema": "https://opencode.ai/config.json"}
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _backup(path: Path) -> None:
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))


def _drop(path: Path) -> bool:
    """Scoate doar `mcp.servers.upb-moodle`; păstrează `mcp.<nume>` folosit de OpenCode 1."""
    if not path.exists():
        return False
    data = _read(path)
    servers = data.get("mcp", {}).get("servers")
    if not isinstance(servers, dict) or PLUGIN not in servers:
        return False
    del servers[PLUGIN]
    if not servers:
        del data["mcp"]["servers"]
    _backup(path)
    _write(path, data)
    return True


class Opencode2Harness(Harness):
    name = "opencode2"
    cli = None  # configurat prin fișier; `opencode2` e folosit doar la verificare, dacă există
    modes = ("auto", "mcp")
    capabilities = Capabilities(
        scopes=("global", "project"),
        needs_restart=True,
        notes="global = ~/.config/opencode/opencode.json (mcp.servers); project = opencode.json în folder",
    )

    def _global_cfg(self, ctx: Ctx) -> Path:
        return ctx.home / ".config" / "opencode" / "opencode.json"

    def _project_cfg(self, ctx: Ctx) -> Path:
        return ctx.project_dir / "opencode.json"

    def install(self, ctx: Ctx, scope: str) -> list[Step]:
        self.check_scope(scope)
        self.check_mode(ctx)
        cfg = self._global_cfg(ctx) if scope == "global" else self._project_cfg(ctx)
        try:
            data = _read(cfg)
        except json.JSONDecodeError as exc:
            return [Step(self.name, "config", "error", f"{cfg} nu este JSON valid: {exc}")]
        _backup(cfg)
        servers = data.setdefault("mcp", {}).setdefault("servers", {})
        servers[PLUGIN] = {"type": "local", "command": server_command(ctx.python)}
        _write(cfg, data)
        steps = [Step(self.name, f"{scope} mcp", "ok", f"{cfg}: {KEY}")]

        # Un singur server, în locul dorit: curăță celălalt scop și varianta OpenCode 1 nu e atinsă.
        other = self._project_cfg(ctx) if scope == "global" else self._global_cfg(ctx)
        if other != cfg and _drop(other):
            steps.append(Step(self.name, "alt scop curatat", "ok", f"scos {KEY} din {other}"))
        self.forget(ctx, "project" if scope == "global" else "global")
        self.record(ctx, scope, {"kind": "json-key", "path": str(cfg), "key": KEY})
        steps.append(Step(self.name, "restart", "ok", "repornește OpenCode 2 ca să încarce serverul"))
        return steps

    def uninstall(self, ctx: Ctx, scope: str = "all") -> list[Step]:
        steps: list[Step] = []
        for sc in self.expand(scope):
            cfg = self._global_cfg(ctx) if sc == "global" else self._project_cfg(ctx)
            if _drop(cfg):
                steps.append(Step(self.name, f"{sc} uninstall", "ok", f"scos {KEY} din {cfg}"))
            else:
                steps.append(Step(self.name, f"{sc} uninstall", "skipped", f"nu era instalat în {cfg}"))
            self.forget(ctx, sc)
        return steps

    def doctor(self, ctx: Ctx) -> list[Step]:
        steps: list[Step] = []
        present: list[str] = []
        for sc, cfg in (("global", self._global_cfg(ctx)), ("project", self._project_cfg(ctx))):
            try:
                ok = PLUGIN in _read(cfg).get("mcp", {}).get("servers", {})
            except (OSError, json.JSONDecodeError) as exc:
                steps.append(Step(self.name, sc, "error", f"{cfg}: {exc}"))
                continue
            if ok:
                present.append(sc)
            steps.append(Step(self.name, sc, "ok" if ok else "skipped",
                              f"instalat ({cfg}: {KEY})" if ok else f"nu e instalat în {cfg}"))
        if ctx.which("opencode2") is not None:
            code, out = ctx.run(["opencode2", "mcp", "list"])
            steps.append(Step(self.name, "cli mcp list", "ok" if code == 0 and PLUGIN in out else "warning",
                              "serverul apare în 'opencode2 mcp list'" if code == 0 and PLUGIN in out
                              else "nu apare în 'opencode2 mcp list' (repornește clientul)"))
        if not present:
            steps.append(Step(self.name, "status", "error", "nu e instalat nici global, nici în folderul proiectului"))
        return steps
