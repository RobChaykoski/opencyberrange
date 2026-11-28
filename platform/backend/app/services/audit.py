"""
Audit logging service for tracking administrative actions.
Provides comprehensive logging with actor information for security compliance.
"""

import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any
import json
import re

# Configure audit logger
logger = logging.getLogger("audit")
logger.setLevel(logging.INFO)

# Create file handler for audit log (if not already configured)
# In production, this would write to /var/log/opencyberrange/audit.log
# For development/containerized deployment, we'll also log to console
if not logger.handlers:
    # Console handler for containerized deployment
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(
        '%(asctime)s - AUDIT - %(message)s'
    ))
    logger.addHandler(console_handler)


_SENSITIVE_KEY = re.compile(
    r"(?:pass(?:word|wd)?|secret|token|api[_-]?key|credential|private[_-]?key)",
    re.IGNORECASE,
)


def _redact(value: Any) -> Any:
    """Recursively replace values under sensitive keys before audit logging."""
    if isinstance(value, dict):
        return {
            key: ("[redacted]" if _SENSITIVE_KEY.search(str(key)) else _redact(item))
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_redact(item) for item in value]
    return value


def log_admin_action(
    action: str,
    admin_user_id: int,
    admin_username: str,
    target_type: str,
    target_id: Optional[int] = None,
    target_identifier: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None
):
    """
    Log an administrative action for audit purposes.
    
    Args:
        action: The action performed (e.g., "USER_CREATED", "PASSWORD_RESET", "SESSION_TERMINATED")
        admin_user_id: ID of the admin performing the action
        admin_username: Username of the admin
        target_type: Type of target (e.g., "user", "lab", "session")
        target_id: ID of the target resource
        target_identifier: Human-readable identifier (e.g., username)
        details: Additional details about the action
        ip_address: IP address of the admin
    """
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "admin": {
            "id": admin_user_id,
            "username": admin_username
        },
        "target": {
            "type": target_type,
            "id": target_id,
            "identifier": target_identifier
        },
        "ip_address": ip_address,
        "details": _redact(details or {})
    }
    
    # Audit actions and boolean flags such as "password was reset" are not
    # credentials. The only credential-bearing values are removed by _redact().
    # codeql[py/clear-text-logging-sensitive-data]
    logger.info(json.dumps(log_entry))

    # Mirror the same action into the queryable, append-only store. A logging
    # failure must never block the administrative action itself.
    try:
        from app.services import security_events

        security_events.record(
            "admin.action",
            category="audit",
            severity="notice",
            actor_id=admin_user_id,
            actor_username=admin_username,
            target_type=target_type,
            target_id=target_id,
            target_label=target_identifier,
            action=action,
            ip_address=ip_address,
            detail=log_entry["details"],
        )
    except Exception:
        logger.exception("Could not mirror admin action into the security event store")


# Common audit actions
class AuditActions:
    """Standard audit action names for consistency"""
    # User management
    USER_CREATED = "USER_CREATED"
    USER_UPDATED = "USER_UPDATED"
    USER_DELETED = "USER_DELETED"
    USER_SELF_DELETED = "USER_SELF_DELETED"
    USER_DATA_EXPORTED = "USER_DATA_EXPORTED"
    USERS_EXPORTED = "USERS_EXPORTED"
    USERS_IMPORTED = "USERS_IMPORTED"
    USER_APPROVED = "USER_APPROVED"
    USER_UNLOCKED = "USER_UNLOCKED"
    PASSWORD_RESET = "PASSWORD_RESET"
    
    # Lab management
    LAB_ACTIVATED = "LAB_ACTIVATED"
    LAB_DEACTIVATED = "LAB_DEACTIVATED"
    LAB_UPDATED = "LAB_UPDATED"
    LAB_RESET = "LAB_RESET"
    LAB_FLAG_REVEALED = "LAB_FLAG_REVEALED"
    LAB_EXPORTED = "LAB_EXPORTED"
    LAB_IMPORTED = "LAB_IMPORTED"

    # Lab submission grading. A regrade reuses the same action with a
    # ``regrade`` detail flag so the history stays one query.
    SUBMISSION_GRADED = "SUBMISSION_GRADED"
    
    # Session management
    SESSION_TERMINATED = "SESSION_TERMINATED"
    ALL_SESSIONS_TERMINATED = "ALL_SESSIONS_TERMINATED"
    SESSION_HISTORY_CLEARED = "SESSION_HISTORY_CLEARED"
    STALE_SESSION_RESET = "STALE_SESSION_RESET"

    # VPN / Firewall management
    FIREWALL_RULES_APPLIED = "FIREWALL_RULES_APPLIED"
    VPN_PEER_RESYNCED = "VPN_PEER_RESYNCED"
    VPN_PEER_REGISTERED = "VPN_PEER_REGISTERED"
    VPN_PEER_REMOVED = "VPN_PEER_REMOVED"
    VPN_PEERS_SYNCED = "VPN_PEERS_SYNCED"
    
    # Container management
    CLEANUP_ORPHANED_CONTAINERS = "CLEANUP_ORPHANED_CONTAINERS"
    LAB_IMAGE_DELETED = "LAB_IMAGE_DELETED"
    IMAGES_PRUNED = "IMAGES_PRUNED"
    BUILD_CACHE_PRUNED = "BUILD_CACHE_PRUNED"

    # Network and registration access policy
    ACCESS_RULE_CREATED = "ACCESS_RULE_CREATED"
    ACCESS_RULE_DELETED = "ACCESS_RULE_DELETED"

    # Settings management
    SETTINGS_UPDATED = "SETTINGS_UPDATED"
    ACTIVITY_LOG_EXPORTED = "ACTIVITY_LOG_EXPORTED"
    ACTIVITY_LOG_CLEARED = "ACTIVITY_LOG_CLEARED"
    REPORT_EXPORTED = "REPORT_EXPORTED"
    REPORT_VIEWED = "REPORT_VIEWED"
    REPORT_LIBRARY_VIEWED = "REPORT_LIBRARY_VIEWED"
    REPORT_ACCESS_DENIED = "REPORT_ACCESS_DENIED"
    COURSE_STAFF_ASSIGNED = "COURSE_STAFF_ASSIGNED"
    COURSE_STAFF_REMOVED = "COURSE_STAFF_REMOVED"
    GOVERNANCE_VIEWED = "GOVERNANCE_VIEWED"
    BACKUP_DOWNLOADED = "BACKUP_DOWNLOADED"
    DATA_INTEGRITY_REVIEWED = "DATA_INTEGRITY_REVIEWED"

    # Curriculum management
    TRACK_CREATED = "TRACK_CREATED"
    TRACK_UPDATED = "TRACK_UPDATED"
    TRACK_DELETED = "TRACK_DELETED"
    LEVEL_CREATED = "LEVEL_CREATED"
    LEVEL_UPDATED = "LEVEL_UPDATED"
    LEVEL_DELETED = "LEVEL_DELETED"
    LAB_CREATED = "LAB_CREATED"

    # Setup
    SETUP_COMPLETED = "SETUP_COMPLETED"

