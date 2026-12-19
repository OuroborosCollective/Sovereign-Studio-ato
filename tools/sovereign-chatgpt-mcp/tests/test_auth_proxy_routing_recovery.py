from pathlib import Path
from contextlib import contextmanager, redirect_stdout
import importlib.util
import io
import unittest
from unittest.mock import call, patch
import json
import tempfile
import os

import yaml


PATH = Path(__file__).resolve().parents[1] / "deploy" / "repair-auth-proxy-routing.py"
SPEC = importlib.util.spec_from_file_location("auth_proxy_routing_recovery", PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
IMAGE = "sha256:" + "0" * 64
SOURCE = """services:
  sovereign-mcp-auth-proxy:
    image: sovereign-mcp-auth-proxy:candidate
    env_file:
      - ./proxy.env
    read_only: true
    networks:
      - mcp_public
      - mcp_broker_private
    labels:
      - traefik.enable=true
      - traefik.http.routers.sovereign-mcp.rule=Host(`arelogic.space`)
      - traefik.http.routers.sovereign-mcp.tls=true
networks:
  mcp_public:
    external: true
    name: areloria_arelorian-network
  mcp_broker_private:
    external: true
    name: sovereign-mcp-auth-internal
"""


class DedicatedProxyTests(unittest.TestCase):
    """External HTTP and Docker adapters only. Exercise the real validation code."""

    ident = "a" * 64
    origin = "https://mcp.arelogic.space"
    proxy = "sovereign-mcp-subdomain-proxy-1"

    def setUp(self):
        self.resource = {"resource": self.origin + "/mcp", "authorization_servers": [self.origin]}
        self.issuer = {"issuer": self.origin, "authorization_endpoint": self.origin + "/oauth/authorize",
                       "token_endpoint": self.origin + "/oauth/token",
                       "registration_endpoint": self.origin + "/oauth/register"}

    def verify(self, preflight=True, *, ident=None, state=None, upstream=True):
        expected = self.ident if ident is None else ident
        if state is None:
            state = self.ident + " host true healthy\n"
        self.output = io.StringIO()
        with (
            patch.object(MODULE.os, "geteuid", return_value=0),
            patch.object(MODULE, "public_metadata", side_effect=[self.resource, self.issuer]) as self.metadata,
            patch.object(MODULE, "run", side_effect=[state, json.dumps({"ok": upstream})]) as self.command,
            patch.object(MODULE, "render", side_effect=AssertionError("legacy Compose write")),
            redirect_stdout(self.output),
        ):
            MODULE.main(preflight=preflight, subdomain_container_id=expected)

    def test_both_phases_use_the_same_pinned_ingress_and_never_rewrite_the_apex(self):
        for preflight in (True, False):
            with self.subTest(preflight=preflight):
                self.verify(preflight)
                result = json.loads(self.output.getvalue())
                self.assertFalse(result["mutationPerformed"])
                self.assertEqual(self.metadata.call_args_list, [
                    call("/.well-known/oauth-protected-resource/mcp", origin=self.origin),
                    call("/.well-known/oauth-authorization-server", origin=self.origin),
                ])
                self.assertEqual(len(self.command.call_args_list), 2)
                inspect, execute = (c.args[0] for c in self.command.call_args_list)
                self.assertEqual(inspect[-1], self.proxy)
                self.assertEqual(execute[:5], ["docker", "exec", self.ident, "node", "-e"])

    def test_missing_stale_or_unhealthy_proxy_cannot_fall_back_to_legacy(self):
        for ident, state in (("", None), ("bad", None), ("b" * 64, None),
                             (self.ident, self.ident + " bridge true healthy"),
                             (self.ident, self.ident + " host true unhealthy\n"),
                             (self.ident, self.ident + " host true healthy\nextra\n")):
            with self.subTest(ident=ident, state=state), self.assertRaisesRegex(ValueError, "PROXY_IDENTITY"):
                self.verify(ident=ident, state=state)
            self.metadata.assert_not_called()
            self.assertEqual(self.output.getvalue(), "")

    def test_legacy_or_cross_origin_oauth_metadata_cannot_pass(self):
        for doc, key in ((self.resource, "resource"), (self.resource, "authorization_servers"),
                         *((self.issuer, key) for key in self.issuer)):
            original = doc[key]
            doc[key] = json.loads(json.dumps(original).replace("mcp.arelogic.space", "arelogic.space"))
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "METADATA_MISMATCH"):
                self.verify()
            doc[key] = original
            self.assertEqual(self.output.getvalue(), "")

    def test_missing_or_unreachable_upstream_fails_closed(self):
        for phase in (True, False):
            with self.subTest(preflight=phase), self.assertRaisesRegex(ValueError, "UPSTREAM_MCP_PROTOCOL"):
                self.verify(phase, upstream=False)
            self.assertEqual(self.output.getvalue(), "")

    def test_installer_binds_both_readbacks_to_one_proxy(self):
        script = (PATH.parent / "install-on-vps.sh").read_text("utf-8")
        preflight = script.index('INSTALL_STAGE="auth_proxy_public_routing_preflight"')
        backup = script.index('INSTALL_STAGE="backup_existing_control_plane"')
        check = script.index('INSTALL_STAGE="verify_auth_proxy_public_routing"')
        self.assertIn(self.proxy, script[preflight:backup])
        self.assertEqual(script.count("MCP_PROXY_ID="), 1)
        flag = '--subdomain-container-id "$MCP_PROXY_ID"'
        self.assertIn("--preflight " + flag, script[preflight:backup])
        self.assertIn(flag, script[check:])

    def test_readback_requires_owner_and_current_identity(self):
        with patch.object(MODULE.os, "geteuid", return_value=10001), patch.object(MODULE, "run") as docker:
            with self.assertRaisesRegex(ValueError, "AUTHORITY_INVALID"):
                MODULE.main(subdomain_container_id=self.ident)
            docker.assert_not_called()

    def test_http_reader_uses_only_the_selected_https_origin(self):
        for origin in ("https://arelogic.space", self.origin):
            with patch.object(MODULE.urllib.request, "build_opener") as factory:
                response = factory.return_value.open.return_value.__enter__.return_value
                response.status = 200
                response.headers = {"Content-Type": "application/json"}
                response.read.return_value = b'{"issuer": "ignored"}'
                MODULE.public_metadata("/.well-known/oauth-authorization-server", origin)
                request = factory.return_value.open.call_args.args[0]
                self.assertEqual(request.full_url, origin + "/.well-known/oauth-authorization-server")
                self.assertIsNone(factory.call_args.args[1].redirect_request(None, None, 302, "", {}, ""))
        with self.assertRaisesRegex(ValueError, "ORIGIN"):
            MODULE.public_metadata("/mcp", "https://other.invalid")


class AuthProxyRecoveryTests(unittest.TestCase):
    @contextmanager
    def preflight_sandbox(self, metadata):
        """Exercise the real preflight with isolated files and external adapter doubles."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "docker-compose.yml"
            original = SOURCE.encode()
            path.write_bytes(original)
            output = io.StringIO()
            with (
                patch.object(MODULE, "COMPOSE", path),
                patch.object(MODULE.os, "geteuid", return_value=0),
                patch.object(MODULE, "public_metadata", side_effect=metadata) as reader,
                patch.object(MODULE, "run") as docker,
                redirect_stdout(output),
            ):
                try:
                    yield output, reader
                finally:
                    docker.assert_not_called()
                    self.assertEqual(path.read_bytes(), original)
                    self.assertEqual(list(path.parent.iterdir()), [path])

    def test_actual_renderer_preserves_auth_settings_and_attached_external_network(self):
        extra = {"mcp_routing_traefik_public": "traefik-public"}
        result = yaml.safe_load(MODULE.render(SOURCE, IMAGE, extra))
        service = result["services"][MODULE.SERVICE]
        self.assertEqual(service["env_file"], ["./proxy.env"])
        self.assertTrue(service["read_only"])
        self.assertEqual(service["image"], IMAGE)
        self.assertEqual(service["networks"], ["mcp_public", "mcp_broker_private", "mcp_routing_traefik_public"])
        self.assertEqual(result["networks"]["mcp_routing_traefik_public"], {"external": True, "name": "traefik-public"})
        self.assertIn(MODULE.ROUTER + "rule=" + MODULE.RULE, service["labels"])
        self.assertIn(MODULE.ROUTER + "priority=2000", service["labels"])

    def test_admin_root_discovery_and_game_routes_are_excluded(self):
        self.assertNotIn("/admin-mcp", MODULE.ROUTES)
        self.assertNotIn("/", MODULE.ROUTES)
        self.assertNotIn("/.well-known/oauth-protected-resource", MODULE.ROUTES)
        self.assertNotIn("/.well-known/openid-configuration", MODULE.ROUTES)
        self.assertNotIn("PathPrefix", MODULE.RULE)

    def test_already_repaired_source_is_idempotent(self):
        repaired = MODULE.render(SOURCE, IMAGE, {})
        self.assertEqual(MODULE.render(repaired, IMAGE, {}), repaired)

    def test_quoted_compose_labels_keep_valid_yaml(self):
        quoted = SOURCE.replace("- " + MODULE.ROUTER + "rule=" + MODULE.HOST_RULE,
                                '- "' + MODULE.ROUTER + "rule=" + MODULE.HOST_RULE + '"')
        parsed = yaml.safe_load(MODULE.render(quoted, IMAGE, {}))
        self.assertIn(MODULE.ROUTER + "rule=" + MODULE.RULE, parsed["services"][MODULE.SERVICE]["labels"])

    def test_stale_routing_or_image_inputs_are_refused(self):
        for source in (SOURCE.replace(MODULE.HOST_RULE, "Host(`other.example`)"),
                       SOURCE.replace("sovereign-mcp-auth-proxy:candidate", "unrelated:candidate"),
                       SOURCE + "\n      - " + MODULE.ROUTER + "rule=" + MODULE.HOST_RULE + "\n"):
            with self.assertRaises(ValueError):
                MODULE.render(source, IMAGE, {})

    def test_cross_scope_network_and_mutable_image_inputs_are_refused(self):
        with self.assertRaises(ValueError):
            MODULE.render(SOURCE, "unrelated:latest", {})
        with self.assertRaises(ValueError):
            MODULE.render(SOURCE, IMAGE, {"mcp_routing_unrelated": "unrelated-network"})

    def test_config_guard_refuses_unrelated_auth_or_port_changes(self):
        before = {"services": {MODULE.SERVICE: {
            "image": "sovereign-mcp-auth-proxy:candidate", "labels": {MODULE.ROUTER + "rule": MODULE.HOST_RULE},
            "networks": {"mcp_public": None}, "env_file": ["./proxy.env"],
        }}, "networks": {"mcp_public": {"name": "areloria_arelorian-network", "external": True}}}
        after = __import__("json").loads(__import__("json").dumps(before))
        after["services"][MODULE.SERVICE]["image"] = IMAGE
        after["services"][MODULE.SERVICE]["labels"].update({MODULE.ROUTER + "rule": MODULE.RULE, MODULE.ROUTER + "priority": "2000"})
        MODULE.verify_config(before, after, IMAGE, {})
        after["services"][MODULE.SERVICE]["ports"] = ["8090:8090"]
        with self.assertRaises(ValueError):
            MODULE.verify_config(before, after, IMAGE, {})

    def test_permission_denial_occurs_before_any_docker_effect(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "docker-compose.yml"
            path.write_text(SOURCE)
            with patch.object(MODULE, "COMPOSE", path), patch.object(MODULE.os, "geteuid", return_value=10001), patch.object(MODULE, "run") as effect:
                with self.assertRaisesRegex(ValueError, "AUTHORITY_INVALID"):
                    MODULE.main()
                effect.assert_not_called()

    def test_metadata_preflight_is_read_only_when_endpoint_is_missing(self):
        mcp_path = "/.well-known/oauth-protected-resource/mcp"
        issuer_path = "/.well-known/oauth-authorization-server"
        for unavailable_path in (mcp_path, issuer_path):
            with self.subTest(unavailable_path=unavailable_path):
                def metadata(route):
                    if route == unavailable_path:
                        raise MODULE.urllib.error.HTTPError(
                            "https://arelogic.space" + route, 404, "Not Found", {}, None,
                        )
                    return {"resource": "https://arelogic.space/mcp",
                            "authorization_servers": ["https://arelogic.space"],
                            "issuer": "https://arelogic.space"}
                with self.preflight_sandbox(metadata) as (output, reader):
                    with self.assertRaises(MODULE.urllib.error.HTTPError):
                        MODULE.main(preflight=True)
                expected_paths = [mcp_path] if unavailable_path == mcp_path else [mcp_path, issuer_path]
                self.assertEqual(reader.call_args_list, [call(route) for route in expected_paths])
                self.assertEqual(output.getvalue(), "")

    def test_metadata_preflight_accepts_mcp_routes_when_root_discovery_is_missing(self):
        responses = {
            "/.well-known/oauth-protected-resource/mcp": {
                "resource": "https://arelogic.space/mcp",
                "authorization_servers": ["https://arelogic.space"],
            },
            "/.well-known/oauth-authorization-server": {"issuer": "https://arelogic.space"},
        }
        def metadata(route):
            if route == "/.well-known/oauth-protected-resource":
                raise MODULE.urllib.error.HTTPError(
                    "https://arelogic.space" + route, 404, "Not Found", {}, None,
                )
            return responses[route]
        with self.preflight_sandbox(metadata) as (output, reader):
            MODULE.main(preflight=True)
        self.assertEqual(reader.call_args_list, [call(route) for route in responses])
        self.assertEqual(json.loads(output.getvalue()), {
            "status": "PROXY_PUBLIC_METADATA_PREFLIGHT_VERIFIED", "mutationPerformed": False,
        })

    def test_metadata_preflight_rejects_misbound_resource_authorization_server_and_issuer(self):
        mcp_path = "/.well-known/oauth-protected-resource/mcp"
        issuer_path = "/.well-known/oauth-authorization-server"
        for route, key, wrong_value in (
            (mcp_path, "resource", "https://arelogic.space/admin-mcp"),
            (mcp_path, "authorization_servers", ["https://wrong-issuer.invalid"]),
            (issuer_path, "issuer", "https://wrong-issuer.invalid"),
        ):
            with self.subTest(key=key):
                responses = {
                    "/.well-known/oauth-protected-resource": {"resource": "https://arelogic.space/admin-mcp"},
                    mcp_path: {"resource": "https://arelogic.space/mcp",
                               "authorization_servers": ["https://arelogic.space"]},
                    issuer_path: {"issuer": "https://arelogic.space"},
                }
                responses[route][key] = wrong_value
                with self.preflight_sandbox(responses.__getitem__) as (output, reader):
                    with self.assertRaisesRegex(ValueError, "PROXY_PUBLIC_METADATA_MISMATCH"):
                        MODULE.main(preflight=True)
                self.assertEqual(reader.call_args_list, [call(mcp_path), call(issuer_path)])
                self.assertEqual(output.getvalue(), "")


    def test_external_alias_allows_only_empty_default_ipam_normalization(self):
        before = {"services": {MODULE.SERVICE: {"image": "sovereign-mcp-auth-proxy:candidate",
            "labels": {MODULE.ROUTER + "rule": MODULE.HOST_RULE}, "networks": {}}}, "networks": {}}
        alias = "mcp_routing_traefik_public"
        after = {"services": {MODULE.SERVICE: {"image": IMAGE,
            "labels": {MODULE.ROUTER + "rule": MODULE.RULE, MODULE.ROUTER + "priority": "2000"},
            "networks": {alias: None}}}, "networks": {alias: {"name": "traefik-public", "external": True, "ipam": {}}}}
        MODULE.verify_config(before, after, IMAGE, {alias: "traefik-public"})
        after["networks"][alias]["ipam"] = {"driver": "unapproved-driver"}
        with self.assertRaises(ValueError):
            MODULE.verify_config(before, after, IMAGE, {alias: "traefik-public"})

    def test_failed_recreation_restores_the_exact_compose_bytes(self):
        before = {"services": {MODULE.SERVICE: {
            "image": "sovereign-mcp-auth-proxy:candidate", "labels": {MODULE.ROUTER + "rule": MODULE.HOST_RULE},
            "networks": {"mcp_public": None, "mcp_broker_private": None}, "env_file": ["./proxy.env"],
        }}, "networks": {"mcp_public": {"name": "areloria_arelorian-network", "external": True},
                          "mcp_broker_private": {"name": "sovereign-mcp-auth-internal", "external": True}}}
        after = json.loads(json.dumps(before))
        after["services"][MODULE.SERVICE]["image"] = IMAGE
        after["services"][MODULE.SERVICE]["labels"].update({MODULE.ROUTER + "rule": MODULE.RULE, MODULE.ROUTER + "priority": "2000"})
        up_calls = []
        def external_command(argv, timeout=60):
            if argv[:3] == ["docker", "image", "inspect"]:
                return json.dumps([{"Id": IMAGE}])
            up_calls.append(argv)
            if len(up_calls) == 1:
                raise RuntimeError("COMMAND_FAILED:synthetic-test-diagnostic")
            return ""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "docker-compose.yml"
            path.write_bytes(SOURCE.encode())
            actual_stat = Path.stat
            def root_backup_directory_stat(target, *args, **kwargs):
                stat = actual_stat(target, *args, **kwargs)
                if target.name == "routing-recovery-backups":
                    fields = list(stat)
                    fields[4] = 0
                    return os.stat_result(fields)
                return stat
            previous = {"Image": IMAGE, "Config": {"Labels": {
                "com.docker.compose.project": MODULE.PROJECT,
                "com.docker.compose.project.config_files": str(path),
            }}, "NetworkSettings": {"Networks": {"areloria_arelorian-network": {}, "sovereign-mcp-auth-internal": {}}}}
            with patch.object(MODULE, "COMPOSE", path), patch.object(MODULE.os, "geteuid", return_value=0), patch.object(Path, "stat", root_backup_directory_stat), patch.object(MODULE, "inspect", return_value=previous), patch.object(MODULE, "compose_config", side_effect=[before, after]), patch.object(MODULE, "public_metadata", return_value={"resource": "https://arelogic.space/admin-mcp"}), patch.object(MODULE, "run", side_effect=external_command):
                with self.assertRaises(RuntimeError):
                    MODULE.main()
            self.assertEqual(path.read_bytes(), SOURCE.encode())
            self.assertEqual(len(up_calls), 2)
            self.assertEqual(len(list((path.parent / "routing-recovery-backups").glob("*.yml"))), 1)


    def test_live_proxy_checks_only_its_explicit_fusionauth_mcp_metadata_routes(self):
        """Root discovery belongs to a different service and is deliberately absent."""
        from urllib.error import HTTPError
        paths = []
        def metadata(path):
            paths.append(path)
            if path == "/.well-known/oauth-protected-resource":
                raise HTTPError("https://arelogic.space" + path, 404, "Not Found", {}, None)
            if path == "/.well-known/oauth-protected-resource/mcp":
                return {"resource": "https://arelogic.space/mcp",
                        "authorization_servers": ["https://arelogic.space"]}
            if path == "/.well-known/oauth-authorization-server":
                return {"issuer": "https://arelogic.space"}
            raise AssertionError("UNEXPECTED_OAUTH_PATH:" + path)
        present = {"Image": IMAGE, "State": {"Running": True},
                   "Config": {"Labels": {MODULE.ROUTER + "rule": MODULE.RULE,
                                          MODULE.ROUTER + "priority": "2000"}},
                   "NetworkSettings": {"Networks": {"sovereign-mcp-auth-internal": {}}}}
        with patch.object(MODULE, "inspect", return_value=present), \
             patch.object(MODULE, "public_metadata", side_effect=metadata), \
             patch.object(MODULE, "run", return_value='{"ok": true}'), \
             patch.object(MODULE.time, "sleep", side_effect=AssertionError("UNEXPECTED_RETRY")):
            MODULE.verify_runtime(IMAGE, {"sovereign-mcp-auth-internal"})
        self.assertEqual(paths, ["/.well-known/oauth-protected-resource/mcp",
                                 "/.well-known/oauth-authorization-server"])


    def test_misbound_authorization_server_issuer_fails_closed(self):
        paths = []
        def metadata(path):
            paths.append(path)
            if path == "/.well-known/oauth-protected-resource/mcp":
                return {"resource": "https://arelogic.space/mcp",
                        "authorization_servers": ["https://arelogic.space"]}
            if path == "/.well-known/oauth-authorization-server":
                return {"issuer": "https://wrong-issuer.invalid"}
            raise AssertionError("UNEXPECTED_OAUTH_PATH:" + path)
        present = {"Image": IMAGE, "State": {"Running": True},
                   "Config": {"Labels": {MODULE.ROUTER + "rule": MODULE.RULE,
                                          MODULE.ROUTER + "priority": "2000"}},
                   "NetworkSettings": {"Networks": {"sovereign-mcp-auth-internal": {}}}}
        with patch.object(MODULE, "inspect", return_value=present), \
             patch.object(MODULE, "public_metadata", side_effect=metadata), \
             patch.object(MODULE, "run", return_value='{"ok": true}'), \
             patch.object(MODULE.time, "sleep", side_effect=RuntimeError("EXPECTED_REJECT")):
            with self.assertRaisesRegex(RuntimeError, "EXPECTED_REJECT"):
                MODULE.verify_runtime(IMAGE, {"sovereign-mcp-auth-internal"})
        self.assertNotIn("/.well-known/oauth-protected-resource", paths)


if __name__ == "__main__":
    unittest.main()
