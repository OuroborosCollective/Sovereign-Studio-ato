"""Test tool for Sovereign Agent Runtime.

Provides test execution within workspace boundaries.
Supports running tests for various test frameworks.
"""

from __future__ import annotations

import os
import shlex
import subprocess
import json
from pathlib import Path
from typing import Any

from .base import ToolBase, ToolResult, ToolPolicyError


class TestTool(ToolBase):
    """Run tests in the workspace repository."""

    name = "test"
    description = "Run tests in the workspace repository"
    parameters = {
        "command": {
            "type": "string",
            "required": False,
            "description": "One allowlisted test command, without shell chaining. Examples: pnpm run test:unit, pnpm run test:integration, pnpm run test:release-gate, python3 -m pytest -q. Omit to auto-detect.",
        },
        "path": {
            "type": "string",
            "required": False,
            "description": "Specific path to run tests for",
        },
        "framework": {
            "type": "string",
            "required": False,
            "description": "Force specific test framework (pytest, jest, go test, etc.)",
        },
        "timeout": {
            "type": "integer",
            "required": False,
            "default": 120,
            "description": "Test timeout in seconds (default: 120)",
        },
        "verbose": {
            "type": "boolean",
            "required": False,
            "default": True,
            "description": "Verbose output (default: True)",
        },
    }
    requires_workspace = True

    def execute(self, params: dict[str, Any], workspace_path: str | None = None) -> ToolResult:
        if not workspace_path:
            return ToolResult(status="blocked", blocker="No workspace path provided")

        command = params.get("command")
        test_path = params.get("path")
        framework = params.get("framework")
        timeout = min(params.get("timeout", 120), 600)
        verbose = params.get("verbose", True)

        work_dir = Path(workspace_path)
        if test_path:
            work_dir = work_dir / test_path
            work_dir = work_dir.resolve()
            if not str(work_dir).startswith(str(Path(workspace_path).resolve())):
                return ToolResult(
                    status="blocked",
                    blocker="Test path outside workspace",
                )

        if command:
            return self._run_custom_command(command, str(work_dir), timeout, verbose)

        if framework:
            return self._run_framework(framework, str(work_dir), timeout, verbose)

        detected = self._detect_framework(workspace_path)
        if not detected:
            return ToolResult(
                status="blocked",
                blocker="No test framework detected. Specify 'command' or 'framework' parameter.",
            )

        return self._run_framework(detected, str(work_dir), timeout, verbose)

    def _detect_framework(self, workspace_path: str) -> str | None:
        """Auto-detect test framework from project files."""
        base = Path(workspace_path)

        if (base / "pytest.ini").exists():
            return "pytest"
        if (base / "pyproject.toml").exists():
            content = (base / "pyproject.toml").read_text(errors="replace")
            if "[tool.pytest" in content or "[tool.unittest" in content:
                return "pytest"
        if (base / "setup.py").exists():
            return "pytest"

        if (base / "package.json").exists():
            content = (base / "package.json").read_text(errors="replace")
            try:
                pkg = json.loads(content)
                if "jest" in str(pkg.get("dependencies", {})):
                    return "jest"
                if "vitest" in str(pkg.get("dependencies", {})):
                    return "vitest"
                if "scripts" in pkg:
                    scripts = pkg["scripts"]
                    if "test" in scripts:
                        return "npm"
            except Exception:
                pass

        if (base / "go.mod").exists():
            return "go test"

        if (base / "Cargo.toml").exists():
            return "cargo test"

        return None

    def _run_framework(
        self,
        framework: str,
        cwd: str,
        timeout: int,
        verbose: bool,
    ) -> ToolResult:
        """Run tests with a specific framework."""
        framework = framework.lower()

        if framework == "pytest":
            args = ["pytest", "-v"] if verbose else ["pytest"]
            args.extend(["--tb=short", "--color=no"])
        elif framework == "jest":
            args = ["npx", "jest"]
        elif framework == "vitest":
            args = ["npx", "vitest", "run"]
            if verbose:
                args.append("--reporter=verbose")
        elif framework == "go test":
            args = ["go", "test", "-v"] if verbose else ["go", "test"]
            args.extend(["./..."])
        elif framework == "cargo test":
            args = ["cargo", "test", "--", "--nocapture"] if verbose else ["cargo", "test"]
        elif framework == "npm":
            args = ["npm", "test"]
        else:
            return ToolResult(
                status="blocked",
                blocker=f"Unknown test framework: {framework}",
            )

        return self._run_command(args, cwd, timeout)

    def _run_custom_command(
        self,
        command: str,
        cwd: str,
        timeout: int,
        verbose: bool,
    ) -> ToolResult:
        """Run one allowlisted test command without a shell."""
        try:
            args = shlex.split(command)
        except ValueError as exc:
            return ToolResult(status="blocked", blocker=f"Invalid test command: {exc}")

        allowed_prefixes = (
            ("python", "-m", "pytest"),
            ("python3", "-m", "pytest"),
            ("pytest",),
            ("pnpm", "test"),
            ("pnpm", "run", "test"),
            ("pnpm", "run", "type-check"),
            ("pnpm", "run", "test:all"),
            ("pnpm", "run", "test:unit"),
            ("pnpm", "run", "test:smoke"),
            ("pnpm", "run", "test:integration"),
            ("pnpm", "run", "test:release-gate"),
            ("pnpm", "exec", "vitest", "run"),
            ("npm", "test"),
            ("npm", "run", "test"),
            ("npm", "run", "type-check"),
            ("npm", "run", "test:all"),
            ("npm", "run", "test:unit"),
            ("npm", "run", "test:smoke"),
            ("npm", "run", "test:integration"),
            ("npm", "run", "test:release-gate"),
            ("npx", "vitest", "run"),
            ("npx", "jest"),
            ("go", "test"),
            ("cargo", "test"),
            ("git", "diff", "--check"),
        )
        shell_control_tokens = {"&&", "||", ";", "|", ">", ">>", "<", "<<", "&"}
        if (
            not args
            or any(token in shell_control_tokens for token in args)
            or not any(tuple(args[: len(prefix)]) == prefix for prefix in allowed_prefixes)
        ):
            return ToolResult(
                status="blocked",
                blocker="Custom test command is not allowlisted",
                output=(
                    "No command was executed. Use one supported test invocation, for example "
                    "pnpm run test:unit, pnpm run test:smoke, pnpm run test:integration, "
                    "pnpm run test:release-gate, or python3 -m pytest -q. "
                    "Do not chain commands with shell operators. Read the repository test "
                    "configuration before choosing a command; do not repeat a rejected invocation."
                ),
                metadata={"failure_family": "TEST_COMMAND_NOT_ALLOWLISTED", "executed": False},
            )
        bootstrap = self._ensure_node_dependencies(cwd, timeout, args)
        if bootstrap is not None and not bootstrap.is_ok():
            return bootstrap

        if verbose:
            print(f"Running: {' '.join(args)}")

        try:
            result = subprocess.run(
                args,
                shell=False,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout,
                env={
                    "PATH": os.environ.get("PATH", ""),
                    "FORCE_COLOR": "0",
                    "CI": "1",
                },
            )

            output = result.stdout + "\n" + result.stderr if result.stderr else result.stdout
            normalized_output = output.strip()
            passed = result.returncode == 0

            return ToolResult(
                status="done" if passed else "error",
                output=normalized_output,
                error=None if passed else (
                    normalized_output or f"Test command failed with exit code {result.returncode}"
                ),
                metadata={
                    "exit_code": result.returncode,
                    "passed": passed,
                    "framework": "custom",
                },
                exit_code=result.returncode,
            )

        except subprocess.TimeoutExpired:
            return ToolResult(
                status="blocked",
                blocker=f"Test command timed out after {timeout}s",
            )
        except Exception as e:
            return ToolResult(
                status="error",
                error=f"Test execution failed: {e}",
            )

    def _ensure_node_dependencies(
        self,
        cwd: str,
        timeout: int,
        args: list[str],
    ) -> ToolResult | None:
        """Provision lockfile-bound Node dependencies before repository regression.

        Production workspaces are intentionally clean checkouts. Running a real
        pnpm/npm/npx regression without dependencies produces a false red even
        when Agent Zero made a valid change. Dependency installation is therefore
        bounded to the workspace, requires an exact lockfile, disables lifecycle
        scripts, and never falls back to an unlocked install.
        """
        if not args or args[0] not in {"pnpm", "npm", "npx"}:
            return None

        root = Path(cwd)
        package_json = root / "package.json"
        if not package_json.is_file() or (root / "node_modules").is_dir():
            return None

        pnpm_lock = root / "pnpm-lock.yaml"
        npm_lock = root / "package-lock.json"
        if pnpm_lock.is_file():
            git_config = root / ".git" / "config"
            trusted_sovereign_origin = False
            if git_config.is_file():
                config_text = git_config.read_text(encoding="utf-8", errors="replace")
                trusted_sovereign_origin = (
                    "https://github.com/OuroborosCollective/Sovereign-Studio-ato" in config_text
                    or "git@github.com:OuroborosCollective/Sovereign-Studio-ato" in config_text
                )
            install_args = ["pnpm", "install", "--frozen-lockfile"]
            bootstrap_kind = (
                "pnpm_frozen_lockfile_sovereign_policy"
                if trusted_sovereign_origin
                else "pnpm_frozen_lockfile_ignore_scripts"
            )
            if not trusted_sovereign_origin:
                install_args.append("--ignore-scripts")
        elif npm_lock.is_file():
            install_args = ["npm", "ci", "--ignore-scripts"]
            bootstrap_kind = "npm_ci_lockfile"
        else:
            return ToolResult(
                status="blocked",
                blocker="Node dependency bootstrap requires pnpm-lock.yaml or package-lock.json",
                metadata={"dependency_bootstrap": "lockfile_missing"},
            )

        install_timeout = min(max(timeout, 300), 600)
        env = {
            "PATH": os.environ.get("PATH", ""),
            "FORCE_COLOR": "0",
            "CI": "1",
            "COREPACK_ENABLE_DOWNLOAD_PROMPT": "0",
        }
        try:
            result = subprocess.run(
                install_args,
                shell=False,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=install_timeout,
                env=env,
            )
        except subprocess.TimeoutExpired:
            return ToolResult(
                status="blocked",
                blocker=f"Node dependency bootstrap timed out after {install_timeout}s",
                metadata={"dependency_bootstrap": bootstrap_kind},
            )
        except FileNotFoundError as exc:
            return ToolResult(
                status="blocked",
                blocker=f"Node dependency bootstrap command not found: {exc}",
                metadata={"dependency_bootstrap": bootstrap_kind},
            )
        except Exception as exc:
            return ToolResult(
                status="error",
                error=f"Node dependency bootstrap failed: {exc}",
                metadata={"dependency_bootstrap": bootstrap_kind},
            )

        output = (result.stdout + "\n" + result.stderr if result.stderr else result.stdout).strip()
        if result.returncode != 0:
            failure = f"Node dependency bootstrap failed with exit code {result.returncode}. Last output: {output[-800:]}"
            return ToolResult(
                status="error",
                output=failure + "\n\n" + output,
                error=failure,
                metadata={
                    "dependency_bootstrap": bootstrap_kind,
                    "exit_code": result.returncode,
                },
                exit_code=result.returncode,
            )

        return ToolResult(
            status="done",
            output="Node dependency bootstrap completed from the repository lockfile.",
            metadata={"dependency_bootstrap": bootstrap_kind, "exit_code": 0},
            exit_code=0,
        )

    def _run_command(
        self,
        args: list[str],
        cwd: str,
        timeout: int,
    ) -> ToolResult:
        """Run a test command with arguments."""
        bootstrap = self._ensure_node_dependencies(cwd, timeout, args)
        if bootstrap is not None and not bootstrap.is_ok():
            return bootstrap

        try:
            result = subprocess.run(
                args,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout,
                env={
                    "PATH": os.environ.get("PATH", ""),
                    "FORCE_COLOR": "0",
                    "CI": "1",
                },
            )

            output = result.stdout + "\n" + result.stderr if result.stderr else result.stdout
            normalized_output = output.strip()
            passed = result.returncode == 0

            return ToolResult(
                status="done" if passed else "error",
                output=normalized_output,
                error=None if passed else (
                    normalized_output or f"Tests failed with exit code {result.returncode}"
                ),
                metadata={
                    "exit_code": result.returncode,
                    "passed": passed,
                    "command": " ".join(args),
                },
                exit_code=result.returncode,
            )

        except subprocess.TimeoutExpired:
            return ToolResult(
                status="blocked",
                blocker=f"Tests timed out after {timeout}s",
            )
        except FileNotFoundError as e:
            return ToolResult(
                status="blocked",
                blocker=f"Test command not found: {e}",
            )
        except Exception as e:
            return ToolResult(
                status="error",
                error=f"Test execution failed: {e}",
            )
