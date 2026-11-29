"""Owner-controlled one-time server input requests.

The request record contains metadata only. The protected value is accepted only
from the authenticated owner endpoint, written directly to one allowlisted
server destination and never returned, audited or stored in PostgreSQL.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import json
import os
import re
import stat
import time
import uuid
from pathlib import Path
from typing import Any, Callable

from flask import jsonify, make_response, request
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from freellm_provider_credentials import (
    FREELLM_PROVIDER_SPECS,
    FREELLM_RUNTIME_GID,
    FREELLM_RUNTIME_UID,
    provider_secret_path,
    provider_target_id,
)

ConnectionFactory = Callable[[], Any]

DEFAULT_TTL_SECONDS = 900
MAX_TTL_SECONDS = 3600
MAX_COMMENT_CHARS = 1000
DEFAULT_ROOT = Path("/opt/sovereign-owner-managed")
RETIRED_TARGET_IDS = frozenset({"github_pat"})
FIXED_ACTION_TARGET_IDS = frozenset({"hf_cag_staging_publish_request"})
FIXED_CREDENTIAL_TARGET_IDS = frozenset({"neuro_openai_api_key"})
DIRECT_UPLOAD_TARGET_IDS = frozenset({"github_token"})
DIRECT_UPLOAD_MAX_TTL_SECONDS = 300
DIRECT_UPLOAD_TOKEN_RE = re.compile(r"^(?P<expires>[0-9]{10,13})\.(?P<mac>[0-9a-f]{64})$")
DEFAULT_TARGETS: dict[str, dict[str, Any]] = {
    "github_token": {
        "label": "GitHub Owner recovery credential",
        "fieldLabel": "GitHub Zugriffsschlüssel / PAT",
        "path": "/opt/sovereign-owner-managed/github_owner_token.txt",
        "maxBytes": 8192,
        "kind": "credential",
    },
    "neuro_openai_api_key": {
        "label": "OpenAI-Zugang für den Neuro-Fachberater",
        "fieldLabel": "Neuro OpenAI API-Key",
        "path": "/opt/sovereign-owner-managed/neuro_openai_api_key.txt",
        "maxBytes": 8192,
        "kind": "credential",
    },
    "openrouter_api_key": {
        "label": "Direkter OpenRouter-Zugang für bezahlte Agenten",
        "fieldLabel": "OpenRouter API-Key",
        "path": "/opt/sovereign-owner-managed/openrouter_api_key.txt",
        "maxBytes": 8192,
        "kind": "credential",
    },
    "openrouter_free_api_key": {
        "label": "OpenRouter-Ausführungsschlüssel nur für kostenlose Modelle",
        "fieldLabel": "OpenRouter Free API-Key",
        "path": "/opt/sovereign-owner-managed/openrouter_free_api_key.txt",
        "maxBytes": 8192,
        "kind": "credential",
    },
    "openrouter_management_api_key": {
        "label": "OpenRouter Management API Key nur für Schlüsselverwaltung",
        "fieldLabel": "OpenRouter Management API Key",
        "path": "/opt/sovereign-owner-managed/openrouter_management_api_key.txt",
        "maxBytes": 8192,
        "kind": "management_credential",
    },
    "agent_zero_api_key": {
        "label": "Agent Zero External API für Sovereign Capability Expansion",
        "fieldLabel": "Agent Zero API-Key",
        "path": "/opt/sovereign-owner-managed/agent_zero_api_key.txt",
        "maxBytes": 8192,
        "kind": "credential",
    },
    "revolver_provider_key": {
        "label": "Einmaliger Free-Revolver Provider-Zugang",
        "fieldLabel": "Free-Provider API-Key",
        "path": "/opt/sovereign-owner-managed/revolver_provider_key.txt",
        "maxBytes": 8192,
        "kind": "credential",
    },
    "notion_integration_token": {
        "label": "Notion Evidence Observatory Sync",
        "fieldLabel": "Notion Integration Token",
        "path": "/opt/sovereign-owner-managed/notion_integration_token.txt",
        "maxBytes": 8192,
        "kind": "credential",
    },
    "wolfram_cag_api_key": {
        "label": "Wolfram CAG component API access",
        "fieldLabel": "Wolfram CAG API-Key",
        "path": "/opt/sovereign-owner-managed/wolfram_cag_api_key.txt",
        "maxBytes": 8192,
        "kind": "credential",
    },
    "n8n_sovereign_api_key": {
        "label": "n8n Public API für Sovereign Studio",
        "fieldLabel": "n8n Public API-Key für Sovereign Studio",
        "path": "/opt/sovereign-owner-managed/n8n_sovereign_api_key.txt",
        "maxBytes": 8192,
        "kind": "root_owned_credential",
        "ownerUid": 0,
        "ownerGid": 0,
    },
    "n8n_aurion_api_key": {
        "label": "n8n Public API für Echoes of Aurion",
        "fieldLabel": "n8n Public API-Key für Echoes of Aurion",
        "path": "/opt/sovereign-owner-managed/n8n_aurion_api_key.txt",
        "maxBytes": 8192,
        "kind": "root_owned_credential",
        "ownerUid": 0,
        "ownerGid": 0,
    },
    "hf_publication_rights": {
        "label": "Evidence Observatory Hugging Face publication rights",
        "fieldLabel": "Exaktes HF-Publikationsrechte-JSON-Receipt",
        "path": "/opt/sovereign-owner-managed/hf_publication_rights.json",
        "maxBytes": 64000,
        "kind": "approval_receipt",
    },
    "hf_cag_staging_publish_request": {
        "label": "Wolfram CAG benchmark nach Hugging Face Staging publizieren",
        "fieldLabel": "Zum Publizieren exakt PUBLISH eingeben",
        "path": "/opt/sovereign-owner-managed/hf_cag_staging_publish.action",
        "maxBytes": 16,
        "kind": "action_confirmation",
    },
    "proven_learning_confirmation": {
        "label": "Evidence-geprüftes Learning Pattern",
        "fieldLabel": "Exakten 64-stelligen Plan-Hash eingeben",
        "path": "/opt/sovereign-owner-managed/proven_learning_confirmation.txt",
        "maxBytes": 80,
        "kind": "approval_receipt",
    },
}
SENSITIVE_COMMENT_PATTERNS = (
    re.compile(r"\b(?:ghp_|github_pat_|sk-proj-|Bearer\s+)[A-Za-z0-9_./+=-]{8,}", re.IGNORECASE),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


def _close(conn: Any) -> None:
    close = getattr(conn, "close", None)
    if callable(close):
        close()


def _root() -> Path:
    return Path(os.getenv("SOVEREIGN_OWNER_INPUT_ROOT", str(DEFAULT_ROOT))).resolve()


def _target_map() -> dict[str, dict[str, Any]]:
    targets = {key: dict(value) for key, value in DEFAULT_TARGETS.items()}
    targets["github_token"]["path"] = str(_root() / "github_owner_token.txt")
    targets["neuro_openai_api_key"]["path"] = str(_root() / "neuro_openai_api_key.txt")
    targets["openrouter_api_key"]["path"] = str(_root() / "openrouter_api_key.txt")
    targets["openrouter_free_api_key"]["path"] = str(
        _root() / "openrouter_free_api_key.txt"
    )
    targets["openrouter_management_api_key"]["path"] = str(
        _root() / "openrouter_management_api_key.txt"
    )
    targets["agent_zero_api_key"]["path"] = str(_root() / "agent_zero_api_key.txt")
    targets["revolver_provider_key"]["path"] = str(_root() / "revolver_provider_key.txt")
    targets["notion_integration_token"]["path"] = str(_root() / "notion_integration_token.txt")
    targets["wolfram_cag_api_key"]["path"] = str(_root() / "wolfram_cag_api_key.txt")
    targets["n8n_sovereign_api_key"]["path"] = str(_root() / "n8n_sovereign_api_key.txt")
    targets["n8n_aurion_api_key"]["path"] = str(_root() / "n8n_aurion_api_key.txt")
    targets["hf_publication_rights"]["path"] = str(_root() / "hf_publication_rights.json")
    targets["hf_cag_staging_publish_request"]["path"] = str(_root() / "hf_cag_staging_publish.action")
    targets["proven_learning_confirmation"]["path"] = str(_root() / "proven_learning_confirmation.txt")
    for provider_id, provider in FREELLM_PROVIDER_SPECS.items():
        if bool(provider.get("keyless")):
            continue
        target_id = provider_target_id(provider_id)
        targets[target_id] = {
            "label": f"FreeLLMAPI · {provider['label']}",
            "fieldLabel": f"{provider['label']} API-Key",
            "path": str(provider_secret_path(_root(), provider_id)),
            "maxBytes": 8192,
            "kind": "freellm_provider_credential",
        }
    configured = os.getenv("SOVEREIGN_OWNER_INPUT_TARGETS_JSON", "").strip()
    if configured:
        parsed = json.loads(configured)
        if not isinstance(parsed, dict):
            raise RuntimeError("SOVEREIGN_OWNER_INPUT_TARGETS_JSON must be an object")
        for target_id, raw in parsed.items():
            normalized_target_id = str(target_id)
            if normalized_target_id in RETIRED_TARGET_IDS:
                raise RuntimeError("Owner input target configuration restores a retired target")
            if normalized_target_id in FIXED_ACTION_TARGET_IDS:
                raise RuntimeError("Owner input target configuration overrides a fixed action target")
            if normalized_target_id in FIXED_CREDENTIAL_TARGET_IDS:
                raise RuntimeError("Owner input target configuration overrides a fixed credential target")
            if not re.fullmatch(r"[a-z][a-z0-9_]{2,63}", normalized_target_id) or not isinstance(raw, dict):
                raise RuntimeError("Owner input target configuration is invalid")
            targets[normalized_target_id] = dict(raw)

    root = _root()
    validated: dict[str, dict[str, Any]] = {}
    for target_id, raw in targets.items():
        configured_path = Path(str(raw.get("path") or ""))
        path = configured_path.parent.resolve() / configured_path.name
        if root != path.parent and root not in path.parents:
            continue
        max_bytes = max(1, min(int(raw.get("maxBytes") or 8192), 65536))
        validated[target_id] = {
            "id": target_id,
            "label": str(raw.get("label") or target_id)[:120],
            "fieldLabel": str(raw.get("fieldLabel") or "Geschützter Serverwert")[:120],
            "path": path,
            "maxBytes": max_bytes,
            "kind": str(raw.get("kind") or "credential")[:40],
            "ownerUid": int(raw.get("ownerUid", -1)),
            "ownerGid": int(raw.get("ownerGid", -1)),
        }
    return validated


def _owner_matches(admin: dict[str, Any] | None) -> bool:
    current = admin or {}
    expected_id = os.getenv("SOVEREIGN_OWNER_ADMIN_ID", "").strip()
    expected_email = os.getenv("SOVEREIGN_OWNER_ADMIN_EMAIL", "").strip().lower()
    if expected_id:
        return hmac.compare_digest(str(current.get("id") or ""), expected_id)
    if expected_email:
        return hmac.compare_digest(str(current.get("email") or "").lower(), expected_email)
    return False


def _service_authorized() -> bool:
    expected = os.getenv("SOVEREIGN_OWNER_REQUEST_KEY", "").strip()
    supplied = request.headers.get("X-Sovereign-Owner-Request-Key", "").strip()
    return bool(expected and supplied and hmac.compare_digest(expected, supplied))


def _direct_upload_signing_key() -> bytes:
    value = os.getenv("SOVEREIGN_OWNER_REQUEST_KEY", "").strip()
    if len(value) < 32:
        raise RuntimeError("SOVEREIGN_OWNER_REQUEST_KEY ist nicht ausreichend konfiguriert")
    return value.encode("utf-8")


def _direct_upload_token(request_id: str, target_id: str, expires_epoch: int) -> str:
    normalized_request = str(uuid.UUID(str(request_id)))
    normalized_target = str(target_id or "").strip()
    expiry = int(expires_epoch)
    message = f"owner-direct-upload-v1:{normalized_request}:{normalized_target}:{expiry}".encode("utf-8")
    digest = hmac.new(_direct_upload_signing_key(), message, hashlib.sha256).hexdigest()
    return f"{expiry}.{digest}"


def _direct_upload_authorized(request_id: str, target_id: str, supplied: str) -> bool:
    match = DIRECT_UPLOAD_TOKEN_RE.fullmatch(str(supplied or "").strip())
    if not match:
        return False
    expires_epoch = int(match.group("expires"))
    now = int(time.time())
    if expires_epoch < now or expires_epoch > now + DIRECT_UPLOAD_MAX_TTL_SECONDS + 30:
        return False
    try:
        expected = _direct_upload_token(request_id, target_id, expires_epoch)
    except (RuntimeError, ValueError):
        return False
    return hmac.compare_digest(expected, str(supplied).strip())


def _b64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _b64url_decode(value: str, *, max_chars: int) -> bytes:
    encoded = str(value or "").strip()
    if not encoded or len(encoded) > max_chars or not re.fullmatch(r"[A-Za-z0-9_-]+", encoded):
        raise ValueError("Ungültige verschlüsselte Upload-Daten")
    padding = "=" * ((4 - len(encoded) % 4) % 4)
    try:
        return base64.urlsafe_b64decode(encoded + padding)
    except (ValueError, TypeError) as exc:
        raise ValueError("Ungültige verschlüsselte Upload-Daten") from exc


def _direct_upload_encryption_private_key() -> X25519PrivateKey:
    private_material = hashlib.sha256(
        b"sovereign-owner-direct-upload-x25519-v1\x00" + _direct_upload_signing_key()
    ).digest()
    return X25519PrivateKey.from_private_bytes(private_material)


def _direct_upload_public_key() -> str:
    public_bytes = _direct_upload_encryption_private_key().public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return _b64url_encode(public_bytes)


def _direct_upload_aes_key(request_id: str, target_id: str, sender_public: bytes) -> bytes:
    if len(sender_public) != 32:
        raise ValueError("Ungültiger Sender-Public-Key")
    try:
        shared_secret = _direct_upload_encryption_private_key().exchange(
            X25519PublicKey.from_public_bytes(sender_public)
        )
    except ValueError as exc:
        raise ValueError("Ungültiger Sender-Public-Key") from exc
    salt = hashlib.sha256(
        f"{str(uuid.UUID(request_id))}:{target_id}".encode("utf-8")
    ).digest()
    return HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=b"sovereign-owner-direct-upload-aesgcm-v1",
    ).derive(shared_secret)


def _decrypt_direct_upload_payload(
    request_id: str,
    target_id: str,
    sender_public_b64: str,
    nonce_b64: str,
    ciphertext_b64: str,
) -> bytearray:
    sender_public = _b64url_decode(sender_public_b64, max_chars=64)
    nonce = _b64url_decode(nonce_b64, max_chars=32)
    ciphertext = _b64url_decode(ciphertext_b64, max_chars=12000)
    if len(sender_public) != 32 or len(nonce) != 12 or len(ciphertext) < 17 or len(ciphertext) > 8208:
        raise ValueError("Ungültige verschlüsselte Upload-Daten")
    key = _direct_upload_aes_key(request_id, target_id, sender_public)
    aad = f"{str(uuid.UUID(request_id))}:{target_id}".encode("utf-8")
    try:
        return bytearray(AESGCM(key).decrypt(nonce, ciphertext, aad))
    except Exception as exc:
        raise ValueError("Verschlüsselter Upload konnte nicht authentifiziert werden") from exc


def _luhn_valid(digits: str) -> bool:
    total = 0
    parity = len(digits) % 2
    for index, character in enumerate(digits):
        value = int(character)
        if index % 2 == parity:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return total % 10 == 0


def _contains_payment_card_number(value: str) -> bool:
    for candidate in re.findall(r"(?:\d[ -]?){13,19}", value):
        digits = re.sub(r"\D", "", candidate)
        if 13 <= len(digits) <= 19 and _luhn_valid(digits):
            return True
    return False


def _contains_payment_card_bytes(value: bytes | bytearray) -> bool:
    for candidate in re.findall(rb"(?:\d[ -]?){13,19}", bytes(value)):
        digits = re.sub(rb"\D", b"", candidate).decode("ascii")
        if 13 <= len(digits) <= 19 and _luhn_valid(digits):
            return True
    return False


def _comment_is_safe(comment: str) -> bool:
    if _contains_payment_card_number(comment):
        return False
    return not any(pattern.search(comment) for pattern in SENSITIVE_COMMENT_PATTERNS)


def _no_store(response: Any) -> Any:
    response.headers["Cache-Control"] = "no-store, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def _atomic_write(target: dict[str, Any], protected_value: bytes | bytearray | str) -> None:
    encoded = protected_value if isinstance(protected_value, bytearray) else bytearray(
        protected_value.encode("utf-8") if isinstance(protected_value, str) else protected_value
    )
    if not encoded or len(encoded) > int(target["maxBytes"]):
        raise ValueError("Der geschützte Wert fehlt oder überschreitet das Ziel-Limit")
    path = Path(target["path"])
    root = _root()
    kind = str(target.get("kind") or "")
    root_owned = kind == "root_owned_credential"
    owner_uid = int(target.get("ownerUid", -1))
    owner_gid = int(target.get("ownerGid", -1))
    if root_owned:
        if owner_uid != 0 or owner_gid != 0:
            raise ValueError("Root-geschütztes Ziel hat einen ungültigen Eigentümer-Vertrag")
        if os.geteuid() != 0:
            raise ValueError("Root-geschütztes Ziel benötigt Root-Eigentümerwechsel")
    if path.is_symlink():
        raise ValueError("Das geschützte Ziel darf kein Symlink sein")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if kind == "freellm_provider_credential":
        if os.geteuid() != 0:
            raise ValueError("FreeLLM Provider-Key-Ziel benötigt Root-Eigentümerwechsel")
        os.chown(path.parent, FREELLM_RUNTIME_UID, FREELLM_RUNTIME_GID)
        os.chmod(path.parent, 0o700)
    resolved_parent = path.parent.resolve()
    if resolved_parent != root and root not in resolved_parent.parents:
        raise ValueError("Das Ziel liegt außerhalb des Owner-Verzeichnisses")
    if root_owned and resolved_parent != root:
        raise ValueError("Root-geschützte Ziele müssen direkt im Owner-Verzeichnis liegen")
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    open_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    open_flags |= getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(temporary, open_flags, 0o600)
        try:
            if root_owned:
                os.fchown(descriptor, owner_uid, owner_gid)
            os.fchmod(descriptor, 0o600)
            view = memoryview(encoded)
            written = 0
            while written < len(view):
                written += os.write(descriptor, view[written:])
            os.fsync(descriptor)
            descriptor_stat = os.fstat(descriptor)
            if root_owned and (
                descriptor_stat.st_uid != owner_uid or descriptor_stat.st_gid != owner_gid
            ):
                raise ValueError("Das geschützte Ziel erfüllt den Root-Eigentümer-Vertrag nicht")
        finally:
            os.close(descriptor)
        if path.is_symlink():
            raise ValueError("Das geschützte Ziel darf kein Symlink sein")
        os.replace(temporary, path)
        if kind == "freellm_provider_credential":
            os.chown(path, FREELLM_RUNTIME_UID, FREELLM_RUNTIME_GID)
        os.chmod(path, 0o600)
        written_stat = os.lstat(path)
        if not stat.S_ISREG(written_stat.st_mode) or stat.S_IMODE(written_stat.st_mode) != 0o600:
            path.unlink(missing_ok=True)
            raise ValueError("Das geschützte Ziel erfüllt den Regular-File-/Mode-Vertrag nicht")
        if root_owned and (
            written_stat.st_uid != owner_uid or written_stat.st_gid != owner_gid
        ):
            path.unlink(missing_ok=True)
            raise ValueError("Das geschützte Ziel erfüllt den finalen Root-Eigentümer-Vertrag nicht")
    finally:
        temporary.unlink(missing_ok=True)
        for index in range(len(encoded)):
            encoded[index] = 0


def _owner_resolution_conflict(row: dict[str, Any] | None) -> dict[str, str]:
    """Project terminal owner-request states without conflating failure and expiry."""
    current = row or {}
    status = str(current.get("status") or "")
    if status == "failed":
        return {
            "error": "Anfrage ist fehlgeschlagen; das geschützte Ziel wurde nicht aktualisiert",
            "status": "failed",
            "resultCode": str(current.get("result_code") or "target_update_failed"),
        }
    if status == "expired":
        return {"error": "Anfrage ist abgelaufen", "status": "expired"}
    return {
        "error": "Anfrage ist bereits entschieden oder nicht vorhanden",
        "status": status or "missing",
    }


def _request_api(row: dict[str, Any], targets: dict[str, dict[str, Any]]) -> dict[str, Any]:
    target = targets.get(str(row.get("target_id") or ""), {})
    return {
        "id": str(row.get("id") or ""),
        "targetId": str(row.get("target_id") or ""),
        "targetLabel": str(target.get("label") or row.get("target_id") or ""),
        "fieldLabel": str(row.get("field_label") or target.get("fieldLabel") or "Geschützter Serverwert"),
        "title": str(row.get("title") or ""),
        "reason": str(row.get("reason") or ""),
        "status": str(row.get("status") or ""),
        "ownerComment": str(row.get("owner_comment") or ""),
        "requestedAt": str(row.get("requested_at") or ""),
        "expiresAt": str(row.get("expires_at") or ""),
        "resolvedAt": str(row.get("resolved_at") or ""),
        "resultCode": str(row.get("result_code") or ""),
        "targetKind": str(target.get("kind") or "credential"),
    }


def register_owner_input_routes(
    app: Any,
    *,
    require_admin: Callable,
    get_connection: ConnectionFactory,
    get_current_admin: Callable[[], dict[str, Any] | None],
) -> None:
    @app.route("/api/internal/neuro/advice", methods=["POST"])
    def neuro_advice():
        if not _service_authorized():
            return _no_store(jsonify({"error": "Nicht autorisiert"})), 401
        if request.content_length is None or request.content_length > 40_000:
            return _no_store(jsonify({"error": "Invalid content length"})), 413
        from neuro_advice_runtime import advise

        result = asyncio.run(advise(request.get_json(silent=True), _root() / "neuro_openai_api_key.txt"))
        return _no_store(jsonify(result))

    @app.route("/api/internal/owner-input/requests", methods=["POST"])
    def owner_input_request_create():
        if not _service_authorized():
            return _no_store(jsonify({"error": "Nicht autorisiert"})), 401
        body = request.get_json(force=True, silent=True)
        if not isinstance(body, dict):
            return _no_store(jsonify({"error": "Malformed payload; dictionary required"})), 400
        targets = _target_map()
        target_id = str(body.get("targetId") or "").strip()
        if target_id not in targets:
            return _no_store(jsonify({"error": "Owner-Ziel ist nicht allowlistet"})), 400
        title = str(body.get("title") or "Geschützte Servereingabe erforderlich").strip()[:160]
        reason = str(body.get("reason") or "").strip()[:1000]
        field_label = str(body.get("fieldLabel") or targets[target_id]["fieldLabel"]).strip()[:120]
        if target_id in FIXED_CREDENTIAL_TARGET_IDS:
            title = targets[target_id]["label"]
            field_label = targets[target_id]["fieldLabel"]
            reason = "Schlüssel für den Neuro-Pilot hinterlegen. Das Speichern löst keinen Modellaufruf aus."
        ttl = max(60, min(int(body.get("expiresInSeconds") or DEFAULT_TTL_SECONDS), MAX_TTL_SECONDS))
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests
                       SET status='expired', resolved_at=NOW(), result_code='expired'
                       WHERE target_id=%s AND status='pending' AND expires_at <= NOW()""",
                    (target_id,),
                )
                cur.execute(
                    """INSERT INTO owner_input_requests
                       (target_id, title, reason, field_label, expires_at)
                       VALUES (%s, %s, %s, %s, NOW() + (%s * INTERVAL '1 second'))
                       ON CONFLICT (target_id) WHERE status IN ('pending','processing') DO NOTHING
                       RETURNING id::text, target_id, title, reason, field_label, status,
                                 requested_at, expires_at, resolved_at, owner_comment, result_code""",
                    (target_id, title, reason, field_label, ttl),
                )
                row = cur.fetchone()
                if not row:
                    cur.execute(
                        """SELECT id::text, target_id, title, reason, field_label, status,
                                  requested_at, expires_at, resolved_at, owner_comment, result_code
                           FROM owner_input_requests
                           WHERE target_id=%s AND status IN ('pending','processing')
                           ORDER BY requested_at DESC LIMIT 1""",
                        (target_id,),
                    )
                    row = cur.fetchone()
            conn.commit()
            if not row:
                return _no_store(jsonify({"error": "Offene Owner-Anfrage konnte nicht bestätigt werden"})), 409
            request_payload = _request_api(dict(row), targets)
            if target_id in DIRECT_UPLOAD_TARGET_IDS:
                upload_expires = int(time.time()) + min(ttl, DIRECT_UPLOAD_MAX_TTL_SECONDS)
                request_payload["directUpload"] = {
                    "method": "POST",
                    "path": f"/api/owner-input/direct-upload/{request_payload['id']}",
                    "authorizationScheme": "Bearer",
                    "token": _direct_upload_token(request_payload["id"], target_id, upload_expires),
                    "expiresAtEpoch": upload_expires,
                    "contentType": "application/octet-stream",
                    "singleUse": True,
                    "encryptedGetPath": f"/api/owner-input/direct-upload-encrypted/{request_payload['id']}",
                    "encryptedTransport": "X25519-HKDF-SHA256+AES-256-GCM",
                    "serverPublicKey": _direct_upload_public_key(),
                }
            return _no_store(jsonify({"ok": True, "request": request_payload})), 201
        finally:
            _close(conn)

    @app.route("/api/owner-input/direct-upload/<request_id>", methods=["POST"])
    def owner_input_direct_upload(request_id: str):
        try:
            normalized_request_id = str(uuid.UUID(str(request_id)))
        except (ValueError, TypeError, AttributeError):
            return _no_store(jsonify({"error": "Ungültige Anfrage-ID"})), 400
        authorization = request.headers.get("Authorization", "").strip()
        supplied_token = authorization[7:].strip() if authorization.startswith("Bearer ") else ""
        target_id = "github_token"
        if not _direct_upload_authorized(normalized_request_id, target_id, supplied_token):
            return _no_store(jsonify({"error": "Direkt-Upload ist nicht autorisiert oder abgelaufen"})), 401
        if request.mimetype != "application/octet-stream":
            return _no_store(jsonify({"error": "Direkt-Upload erwartet application/octet-stream"})), 415

        targets = _target_map()
        target = targets.get(target_id)
        if not target or target_id not in DIRECT_UPLOAD_TARGET_IDS:
            return _no_store(jsonify({"error": "Direkt-Upload-Ziel ist nicht allowlistet"})), 400
        content_length = int(request.content_length or 0)
        if content_length < 1 or content_length > int(target["maxBytes"]):
            return _no_store(jsonify({"error": "Der geschützte Wert fehlt oder überschreitet das Ziel-Limit"})), 400

        conn = get_connection()
        claimed = False
        protected_buffer = bytearray()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests
                       SET status='processing', owner_comment='direct_binary_upload'
                       WHERE id=%s::uuid AND target_id=%s AND status='pending' AND expires_at > NOW()
                       RETURNING id::text""",
                    (normalized_request_id, target_id),
                )
                row = cur.fetchone()
            conn.commit()
            if not row:
                return _no_store(jsonify({"error": "Anfrage ist nicht mehr für Direkt-Upload verfügbar"})), 409
            claimed = True
            protected_buffer = bytearray(request.get_data(cache=False, as_text=False) or b"")
            if not protected_buffer or len(protected_buffer) > int(target["maxBytes"]):
                raise ValueError("Der geschützte Wert fehlt oder überschreitet das Ziel-Limit")
            if _contains_payment_card_bytes(protected_buffer):
                raise ValueError("Rohe Kartennummern sind nicht zulässig")
            _atomic_write(target, protected_buffer)
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests
                       SET status='consumed', resolved_at=NOW(), consumed_at=NOW(), result_code='target_updated'
                       WHERE id=%s::uuid AND status='processing'""",
                    (normalized_request_id,),
                )
            conn.commit()
            return _no_store(jsonify({
                "ok": True,
                "status": "consumed",
                "targetId": target_id,
                "protectedValueReturned": False,
            }))
        except Exception:
            conn.rollback()
            if claimed:
                with conn.cursor() as cur:
                    cur.execute(
                        """UPDATE owner_input_requests
                           SET status='failed', resolved_at=NOW(), result_code='target_update_failed'
                           WHERE id=%s::uuid AND status='processing'""",
                        (normalized_request_id,),
                    )
                conn.commit()
            return _no_store(jsonify({"error": "Direkt-Upload konnte das geschützte Ziel nicht aktualisieren"})), 400
        finally:
            for index in range(len(protected_buffer)):
                protected_buffer[index] = 0
            _close(conn)

    @app.route("/api/owner-input/direct-upload-encrypted/<request_id>", methods=["GET"])
    def owner_input_direct_upload_encrypted(request_id: str):
        try:
            normalized_request_id = str(uuid.UUID(str(request_id)))
        except (ValueError, TypeError, AttributeError):
            return _no_store(jsonify({"error": "Ungültige Anfrage-ID"})), 400
        target_id = "github_token"
        supplied_token = str(request.args.get("cap") or "").strip()
        if not _direct_upload_authorized(normalized_request_id, target_id, supplied_token):
            return _no_store(jsonify({"error": "Verschlüsselter Direkt-Upload ist nicht autorisiert oder abgelaufen"})), 401

        targets = _target_map()
        target = targets.get(target_id)
        if not target or target_id not in DIRECT_UPLOAD_TARGET_IDS:
            return _no_store(jsonify({"error": "Direkt-Upload-Ziel ist nicht allowlistet"})), 400

        protected_buffer = bytearray()
        conn = get_connection()
        claimed = False
        try:
            protected_buffer = _decrypt_direct_upload_payload(
                normalized_request_id,
                target_id,
                str(request.args.get("senderPublicKey") or ""),
                str(request.args.get("nonce") or ""),
                str(request.args.get("ciphertext") or ""),
            )
            if not protected_buffer or len(protected_buffer) > int(target["maxBytes"]):
                raise ValueError("Der geschützte Wert fehlt oder überschreitet das Ziel-Limit")
            if _contains_payment_card_bytes(protected_buffer):
                raise ValueError("Rohe Kartennummern sind nicht zulässig")
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests
                       SET status='processing', owner_comment='encrypted_capability_upload'
                       WHERE id=%s::uuid AND target_id=%s AND status='pending' AND expires_at > NOW()
                       RETURNING id::text""",
                    (normalized_request_id, target_id),
                )
                row = cur.fetchone()
            conn.commit()
            if not row:
                return _no_store(jsonify({"error": "Anfrage ist nicht mehr für Direkt-Upload verfügbar"})), 409
            claimed = True
            _atomic_write(target, protected_buffer)
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests
                       SET status='consumed', resolved_at=NOW(), consumed_at=NOW(), result_code='target_updated'
                       WHERE id=%s::uuid AND status='processing'""",
                    (normalized_request_id,),
                )
            conn.commit()
            return _no_store(jsonify({
                "ok": True,
                "status": "consumed",
                "targetId": target_id,
                "encryptedTransport": "X25519-HKDF-SHA256+AES-256-GCM",
                "protectedValueReturned": False,
            }))
        except Exception:
            conn.rollback()
            if claimed:
                with conn.cursor() as cur:
                    cur.execute(
                        """UPDATE owner_input_requests
                           SET status='failed', resolved_at=NOW(), result_code='target_update_failed'
                           WHERE id=%s::uuid AND status='processing'""",
                        (normalized_request_id,),
                    )
                conn.commit()
            return _no_store(jsonify({"error": "Verschlüsselter Direkt-Upload konnte das geschützte Ziel nicht aktualisieren"})), 400
        finally:
            for index in range(len(protected_buffer)):
                protected_buffer[index] = 0
            _close(conn)

    @app.route("/api/internal/owner-input/requests/<request_id>", methods=["GET"])
    def owner_input_request_status(request_id: str):
        if not _service_authorized():
            return _no_store(jsonify({"error": "Nicht autorisiert"})), 401
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests
                       SET status='expired', resolved_at=NOW(), result_code='expired'
                       WHERE id=%s::uuid AND status='pending' AND expires_at <= NOW()""",
                    (request_id,),
                )
                cur.execute(
                    """SELECT id::text, target_id, title, reason, field_label, status,
                              requested_at, expires_at, resolved_at, owner_comment, result_code
                       FROM owner_input_requests WHERE id=%s::uuid LIMIT 1""",
                    (request_id,),
                )
                row = cur.fetchone()
            conn.commit()
            if not row:
                return _no_store(jsonify({"error": "Anfrage nicht gefunden"})), 404
            return _no_store(jsonify({"ok": True, "request": _request_api(dict(row), _target_map())}))
        finally:
            _close(conn)

    @app.route("/api/admin/owner-input/requests", methods=["GET"])
    @require_admin
    def owner_input_requests_list():
        if not _owner_matches(get_current_admin()):
            return _no_store(jsonify({"error": "Nur die konfigurierte Owner-Instanz darf diese Anfragen sehen"})), 403
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests SET status='expired', resolved_at=NOW(), result_code='expired'
                       WHERE status='pending' AND expires_at <= NOW()"""
                )
                cur.execute(
                    """SELECT id::text, target_id, title, reason, field_label, status,
                              requested_at, expires_at, resolved_at, owner_comment, result_code
                       FROM owner_input_requests
                       WHERE status IN ('pending','processing')
                       ORDER BY requested_at ASC LIMIT 20"""
                )
                rows = cur.fetchall()
            conn.commit()
            targets = _target_map()
            return _no_store(jsonify({"requests": [_request_api(dict(row), targets) for row in rows]}))
        finally:
            _close(conn)

    @app.route("/api/admin/owner-input/requests/<request_id>/resolve", methods=["POST"])
    @require_admin
    def owner_input_request_resolve(request_id: str):
        admin = get_current_admin()
        if not _owner_matches(admin):
            return _no_store(jsonify({"error": "Nur die konfigurierte Owner-Instanz darf entscheiden"})), 403
        decision = str(request.args.get("decision") or "").strip().lower()
        comment = str(request.args.get("comment") or "").strip()[:MAX_COMMENT_CHARS]
        protected_buffer = bytearray()
        if decision not in {"yes", "no"}:
            return _no_store(jsonify({"error": "decision muss yes oder no sein"})), 400
        if not _comment_is_safe(comment):
            return _no_store(jsonify({"error": "Der Kommentar darf keine Zugangsdaten oder Zahlungsdaten enthalten"})), 400

        targets = _target_map()
        conn = get_connection()
        claimed: dict[str, Any] | None = None
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests
                       SET status='processing', owner_admin_id=%s::uuid, owner_comment=%s
                       WHERE id=%s::uuid AND status='pending' AND expires_at > NOW()
                       RETURNING id::text, target_id""",
                    (str((admin or {}).get("id") or ""), comment, request_id),
                )
                row = cur.fetchone()
            conn.commit()
            if not row:
                with conn.cursor() as cur:
                    cur.execute(
                        """SELECT status, result_code FROM owner_input_requests
                           WHERE id=%s::uuid LIMIT 1""",
                        (request_id,),
                    )
                    current = cur.fetchone()
                return _no_store(jsonify(_owner_resolution_conflict(dict(current) if current else None))), 409
            claimed = dict(row)

            if decision == "no":
                with conn.cursor() as cur:
                    cur.execute(
                        """UPDATE owner_input_requests
                           SET status='denied', resolved_at=NOW(), result_code='owner_denied'
                           WHERE id=%s::uuid AND status='processing'""",
                        (request_id,),
                    )
                conn.commit()
                return _no_store(jsonify({"ok": True, "status": "denied"}))

            target = targets.get(str(claimed["target_id"]))
            if not target:
                raise ValueError("Das bestätigte Ziel ist nicht mehr allowlistet")
            target = dict(target)
            if target["id"] == "revolver_provider_key":
                safe_request_id = str(uuid.UUID(request_id))
                target["path"] = _root() / f"revolver_provider_key.{safe_request_id}.txt"
            content_length = int(request.content_length or 0)
            if content_length < 1 or content_length > int(target["maxBytes"]):
                raise ValueError("Der geschützte Wert fehlt oder überschreitet das Ziel-Limit")
            protected_buffer = bytearray(request.get_data(cache=False, as_text=False) or b"")
            if _contains_payment_card_bytes(protected_buffer):
                raise ValueError("Rohe Kartennummern sind nicht zulässig; verwende einen tokenisierten Zahlungsanbieter-Flow")

            action_result: dict[str, Any] | None = None
            result_code = "target_updated"
            if target.get("kind") == "action_confirmation":
                if target["id"] != "hf_cag_staging_publish_request":
                    raise ValueError("Die Owner-Aktion ist nicht implementiert")
                if bytes(protected_buffer) != b"PUBLISH":
                    raise ValueError("Für diese Owner-Aktion muss exakt PUBLISH eingegeben werden")
                from wolfram_cag_staging_publication import publish_wolfram_cag_benchmark_staging

                action_result = publish_wolfram_cag_benchmark_staging(
                    get_connection=get_connection,
                    admin_id=str((admin or {}).get("id") or ""),
                )
                action_status = str(action_result.get("status") or "")
                if action_status not in {"PUBLISHED_VERIFIED", "DUPLICATE_NOOP"}:
                    raise RuntimeError("Owner-Aktion endete ohne verifizierten Publikationszustand")
                result_code = (
                    "action_published_verified"
                    if action_status == "PUBLISHED_VERIFIED"
                    else "action_duplicate_noop"
                )
            else:
                _atomic_write(target, protected_buffer)

            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE owner_input_requests
                       SET status='consumed', resolved_at=NOW(), consumed_at=NOW(), result_code=%s
                       WHERE id=%s::uuid AND status='processing'""",
                    (result_code, request_id),
                )
            conn.commit()
            response_payload: dict[str, Any] = {
                "ok": True,
                "status": "consumed",
                "targetId": target["id"],
                "resultCode": result_code,
                "protectedValueReturned": False,
            }
            if action_result is not None:
                response_payload["action"] = {
                    "status": action_result.get("status"),
                    "batchId": action_result.get("batchId"),
                    "commitOid": action_result.get("commitOid"),
                    "batchSha256": action_result.get("batchSha256"),
                    "readbackVerified": bool(action_result.get("readbackVerified")),
                    "persistenceVerified": bool(action_result.get("persistenceVerified")),
                    "publishedCaseIds": action_result.get("publishedCaseIds") or [],
                    "skippedCaseIds": action_result.get("skippedCaseIds") or [],
                }
            return _no_store(jsonify(response_payload))
        except Exception as exc:
            conn.rollback()
            action_failed = bool(
                claimed
                and str(claimed.get("target_id") or "") == "hf_cag_staging_publish_request"
            )
            failed_result_code = "action_failed" if action_failed else "target_update_failed"
            if claimed:
                with conn.cursor() as cur:
                    cur.execute(
                        """UPDATE owner_input_requests
                           SET status='failed', resolved_at=NOW(), result_code=%s
                           WHERE id=%s::uuid AND status='processing'""",
                        (failed_result_code, request_id),
                    )
                conn.commit()
            if action_failed:
                return _no_store(jsonify({
                    "error": "Owner-Aktion konnte nicht verifiziert abgeschlossen werden",
                    "status": "failed",
                    "resultCode": failed_result_code,
                    "protectedValueReturned": False,
                })), 400
            return _no_store(jsonify({"error": str(exc)[:300]})), 400
        finally:
            for index in range(len(protected_buffer)):
                protected_buffer[index] = 0
            _close(conn)

    @app.route("/owner-approvals", methods=["GET"])
    def owner_input_page():
        response = make_response(_OWNER_PAGE)
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
            "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
        )
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return _no_store(response)


_OWNER_PAGE = r"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sovereign Owner-Freigaben</title>
<style>
:root{color-scheme:dark;--bg:#0d1117;--card:#161b22;--border:#30363d;--text:#e6edf3;--muted:#8b949e;--yes:#238636;--no:#da3633;--accent:#58a6ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,sans-serif;padding:max(1rem,env(safe-area-inset-top)) max(1rem,env(safe-area-inset-right)) max(1rem,env(safe-area-inset-bottom)) max(1rem,env(safe-area-inset-left))}.wrap{width:min(100%,42rem);margin:auto}.card{background:var(--card);border:1px solid var(--border);border-radius:1rem;padding:clamp(1rem,4vw,1.5rem);margin-block:1rem}label{display:block;color:var(--muted);font-size:.85rem;margin:.75rem 0 .35rem}input,textarea,button{font:inherit}input,textarea{width:100%;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:.65rem;padding:.8rem;min-height:2.75rem}textarea{min-height:5rem}button{min-width:2.75rem;min-height:2.75rem;border:0;border-radius:.65rem;padding:.7rem 1rem;font-weight:700;cursor:pointer}.yes{background:var(--yes);color:white}.no{background:var(--no);color:white}.ghost{background:#21262d;color:var(--text);border:1px solid var(--border)}.row{display:flex;gap:.75rem;flex-wrap:wrap;margin-top:1rem}.muted{color:var(--muted);font-size:.85rem}.error{color:#ff7b72}.ok{color:#7ee787}h1{font-size:clamp(1.25rem,5vw,1.8rem)}pre{white-space:pre-wrap;overflow-wrap:anywhere}@media(hover:hover){button:hover{filter:brightness(1.12)}}
</style></head><body><main class="wrap"><h1>Owner-Freigaben</h1><p class="muted">Der geschützte Wert gehört ausschließlich in das dafür vorgesehene Feld – niemals in Kommentar oder Chat.</p>
<section id="login" class="card"><label for="adminKey">Admin-Zugang</label><input id="adminKey" type="password" autocomplete="off"><button class="yes" id="loginButton">Anmelden</button><p id="loginMessage" class="error"></p></section>
<section id="requestCard" class="card" hidden><h2 id="requestTitle"></h2><p id="requestReason"></p><p class="muted" id="requestMeta"></p><label for="comment">Optionaler Kommentar ohne sensible Daten</label><textarea id="comment" maxlength="1000"></textarea><label for="protectedValue" id="valueLabel"></label><input id="protectedValue" type="password" autocomplete="new-password" spellcheck="false"><div class="row"><button class="yes" id="yesButton">Ja – sicher eintragen</button><button class="no" id="noButton">Nein</button><button class="ghost" id="reloadButton">Neu laden</button></div><p id="result"></p></section>
<section id="empty" class="card" hidden><p>Keine offene Anfrage.</p><button class="ghost" id="emptyReload">Neu laden</button></section></main>
<script>
let adminKey='';let current=null;const byId=id=>document.getElementById(id);const requestedId=new URLSearchParams(window.location.search).get('request_id')||'';
function headers(){return {'Authorization':'Bearer '+adminKey};}
async function load(){const response=await fetch('/api/admin/owner-input/requests',{headers:headers(),cache:'no-store',credentials:'same-origin',mode:'same-origin',redirect:'error'});const data=await response.json();if(!response.ok)throw new Error(data.error||'Anfrage fehlgeschlagen');const requests=data.requests||[];current=requestedId?(requests.find(item=>item.id===requestedId)||null):(requests[0]||null);render();}
function render(){byId('login').hidden=Boolean(adminKey);byId('requestCard').hidden=!current;byId('empty').hidden=Boolean(current)||!adminKey;if(!current)return;const isAction=current.targetKind==='action_confirmation';byId('requestTitle').textContent=current.title;byId('requestReason').textContent=current.reason;byId('requestMeta').textContent=current.targetLabel+' · gültig bis '+current.expiresAt;byId('valueLabel').textContent=current.fieldLabel;byId('yesButton').textContent=isAction?'Ja – Aktion ausführen':'Ja – sicher eintragen';byId('protectedValue').value='';byId('comment').value='';byId('result').textContent='';}
async function resolve(decision){if(!current)return;const encoded=decision==='yes'?new TextEncoder().encode(byId('protectedValue').value):new Uint8Array();const url='/api/admin/owner-input/requests/'+encodeURIComponent(current.id)+'/resolve?decision='+encodeURIComponent(decision)+'&comment='+encodeURIComponent(byId('comment').value);try{const response=await fetch(url,{method:'POST',headers:{'Authorization':'Bearer '+adminKey,'Content-Type':'application/octet-stream'},cache:'no-store',credentials:'same-origin',mode:'same-origin',redirect:'error',body:encoded});encoded.fill(0);byId('protectedValue').value='';const data=await response.json();if(!response.ok)throw new Error(data.error||'Entscheidung fehlgeschlagen');byId('result').className='ok';byId('result').textContent=decision==='yes'?(current.targetKind==='action_confirmation'?'Aktion bestätigt und ausgeführt.':'Sicher eingetragen und Transportfeld geleert.'):'Abgelehnt.';current=null;setTimeout(load,700);}catch(error){encoded.fill(0);byId('protectedValue').value='';byId('result').className='error';byId('result').textContent=error instanceof TypeError?'HTTPS-Übertragung nicht bestätigt. Bitte nicht erneut eingeben und die Verbindung prüfen.':error.message;}}
byId('loginButton').onclick=async()=>{adminKey=byId('adminKey').value.trim();byId('adminKey').value='';try{await load();}catch(error){adminKey='';byId('loginMessage').textContent=error.message;render();}};byId('yesButton').onclick=()=>resolve('yes');byId('noButton').onclick=()=>resolve('no');byId('reloadButton').onclick=load;byId('emptyReload').onclick=load;
</script></body></html>"""
