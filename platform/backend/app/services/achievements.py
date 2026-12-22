"""
Achievement checking and awarding logic.
Called after successful flag submissions to award micro-credentials.
"""

import logging
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.models import (
    Achievement, CourseEnrollment, CourseLabAssignment,
    CourseCompletionReset, Lab, Level, LabCompletion, CustomAchievement, Track,
    Competition, CompetitionLab, CompetitionParticipant,
    ExerciseQuizAttempt,
)
from app.database import retry_on_deadlock
from app.services.activity import log_activity, EventTypes
from app.services.course_planning import visible_course_lab_ids

logger = logging.getLogger(__name__)

# Achievement type constants
FIRST_BLOOD = "first_blood"
NO_HINTS = "no_hints"
PERFECTIONIST = "perfectionist"
SPEED_DEMON = "speed_demon"
CLEAN_SWEEP = "clean_sweep"
STREAK = "streak"
SHELL_SHOCKED = "shell_shocked"
SOURCE_WHISPERER = "source_whisperer"
MEMORY_MINER = "memory_miner"
GHOST_IN_THE_RAM = "ghost_in_the_ram"
VOICE_FROM_THE_WIRE = "voice_from_the_wire"
SIP_WHISPERER = "sip_whisperer"
RANGEBOX_ROOKIE = "rangebox_rookie"
FILE_HUNTER = "file_hunter"
HEADER_HUNTER = "header_hunter"
SOURCE_SLEUTH = "source_sleuth"
LOG_DETECTIVE = "log_detective"
LOG_REVIEWER = "log_reviewer"
EVIDENCE_EXPLORER = "evidence_explorer"
STAGE2_EXPLORER = "stage2_explorer"
RANGEBOX_RANGER = "rangebox_ranger"
FORENSICS_PATHFINDER = "forensics_pathfinder"
MFA_RECOVERY_ACE = "mfa_recovery_ace"
PROVENANCE_ANALYST = "provenance_analyst"
LIQUIDITY_TRACKER = "liquidity_tracker"
DIGITAL_FRONTIER = "digital_frontier"
AD_PATHFINDER = "ad_pathfinder"
APPSEC_ARCHITECT = "appsec_architect"
AI_PATHFINDER = "ai_pathfinder"
IDENTITY_GUARDIAN = "identity_guardian"
OT_DEFENDER = "ot_defender"
MALWARE_ANALYST = "malware_analyst"
METASPLOIT_OPERATOR = "metasploit_operator"
HIGH_SCHOOL_EXPLORER = "high_beginner_explorer"
FORENSICS_CHAMPION = "forensics_champion"
OSINT_INVESTIGATOR = "osint_investigator"
QUIZ_ACE = "quiz_ace"
QUIZ_EXPLORER = "quiz_explorer"
QUIZ_SCHOLAR = "quiz_scholar"
QUIZ_COMEBACK = "quiz_comeback"
# SWOCTS-specific sampled-quiz ladder. These reward a short, relevant
# three-question check rather than a long exam, so a learner can earn a
# platinum badge from the exercise they just finished.
QUIZ_PLATINUM = "quiz_platinum"
QUIZ_RELEVANCE_ACE = "quiz_relevance_ace"
QUIZ_HAT_TRICK = "quiz_hat_trick"
QUIZ_FIVE_STREAK = "quiz_five_streak"
QUIZ_TIER_CLIMB = "quiz_tier_climb"
QUIZ_POLYMATH = "quiz_polymath"
DEVFEST_DISCOVERY = "devfest_2027_discovery"
# Learning-time and sign-in streak badges are global (course_id NULL).
HIDDEN_ACHIEVEMENT_TYPES = {
    SHELL_SHOCKED,
    SOURCE_WHISPERER,
    MEMORY_MINER,
    GHOST_IN_THE_RAM,
    VOICE_FROM_THE_WIRE,
    SIP_WHISPERER,
    RANGEBOX_ROOKIE,
    FILE_HUNTER,
    HEADER_HUNTER,
    SOURCE_SLEUTH,
    LOG_DETECTIVE,
    LOG_REVIEWER,
    EVIDENCE_EXPLORER,
    STAGE2_EXPLORER,
    RANGEBOX_RANGER,
    FORENSICS_PATHFINDER,
    MFA_RECOVERY_ACE,
    PROVENANCE_ANALYST,
    LIQUIDITY_TRACKER,
    DIGITAL_FRONTIER,
}

LEARNING_1H = "learning_hours_1"
LEARNING_5H = "learning_hours_5"
LEARNING_15H = "learning_hours_15"
LEARNING_30H = "learning_hours_30"
LOGIN_STREAK_3 = "login_streak_3"
LOGIN_STREAK_7 = "login_streak_7"
LOGIN_STREAK_30 = "login_streak_30"

LEARNING_ACHIEVEMENTS = (
    (1 * 60, LEARNING_1H),
    (5 * 60, LEARNING_5H),
    (15 * 60, LEARNING_15H),
    (30 * 60, LEARNING_30H),
)
LOGIN_STREAK_ACHIEVEMENTS = (
    (3, LOGIN_STREAK_3),
    (7, LOGIN_STREAK_7),
    (30, LOGIN_STREAK_30),
)

ACHIEVEMENT_LABELS = {
    FIRST_BLOOD: "First Blood",
    NO_HINTS: "Self-Reliant",
    PERFECTIONIST: "Perfectionist",
    SPEED_DEMON: "Speed Demon",
    CLEAN_SWEEP: "Clean Sweep",
    STREAK: "On a Roll",
    SHELL_SHOCKED: "Shell Shocked",
    SOURCE_WHISPERER: "Source Whisperer",
    MEMORY_MINER: "Memory Miner",
    GHOST_IN_THE_RAM: "Ghost in the RAM",
    VOICE_FROM_THE_WIRE: "Voice from the Wire",
    SIP_WHISPERER: "SIP Whisperer",
    RANGEBOX_ROOKIE: "RangeBox Rookie",
    FILE_HUNTER: "File Hunter",
    HEADER_HUNTER: "Header Hunter",
    SOURCE_SLEUTH: "Source Sleuth",
    LOG_DETECTIVE: "Log Detective",
    LOG_REVIEWER: "Log Reviewer",
    EVIDENCE_EXPLORER: "Evidence Explorer",
    STAGE2_EXPLORER: "Stage 2 Explorer",
    RANGEBOX_RANGER: "RangeBox Ranger",
    FORENSICS_PATHFINDER: "Forensics Pathfinder",
    MFA_RECOVERY_ACE: "Recovery Architect",
    PROVENANCE_ANALYST: "Provenance Analyst",
    LIQUIDITY_TRACKER: "Liquidity Tracker",
    DIGITAL_FRONTIER: "Digital Frontier",
    AD_PATHFINDER: "Directory Pathfinder",
    APPSEC_ARCHITECT: "AppSec Architect",
    AI_PATHFINDER: "AI Pathfinder",
    IDENTITY_GUARDIAN: "Identity Guardian",
    OT_DEFENDER: "OT Defender",
    MALWARE_ANALYST: "Malware Analyst",
    METASPLOIT_OPERATOR: "Metasploit Operator",
    HIGH_SCHOOL_EXPLORER: "Cyber Foundations Explorer",
    FORENSICS_CHAMPION: "Forensics Champion",
    OSINT_INVESTIGATOR: "OSINT Investigator",
    LEARNING_1H: "Curious Mind",
    LEARNING_5H: "Deep Dive",
    LEARNING_15H: "Dedicated Learner",
    LEARNING_30H: "Scholar",
    LOGIN_STREAK_3: "Checking In",
    LOGIN_STREAK_7: "Week Strong",
    LOGIN_STREAK_30: "Month of Momentum",
    QUIZ_ACE: "Quiz Ace",
    QUIZ_EXPLORER: "Quiz Explorer",
    QUIZ_SCHOLAR: "Quiz Scholar",
    QUIZ_COMEBACK: "Quiz Comeback",
    QUIZ_PLATINUM: "Platinum Check",
    QUIZ_RELEVANCE_ACE: "Relevance Ace",
    QUIZ_HAT_TRICK: "Hat Trick",
    QUIZ_FIVE_STREAK: "Five in a Row",
    QUIZ_TIER_CLIMB: "Tier Climb",
    QUIZ_POLYMATH: "Quiz Polymath",
    DEVFEST_DISCOVERY: "DevFest Cyber Discovery",
}

ACHIEVEMENT_DESCRIPTIONS = {
    FIRST_BLOOD: "First student in the course to complete this lab",
    NO_HINTS: "Completed a lab without using any hints",
    PERFECTIONIST: "Completed a lab on the first flag attempt",
    SPEED_DEMON: "Completed a lab in under half the estimated time",
    CLEAN_SWEEP: "Completed every visible assigned lab in the course",
    STREAK: "Completed 3+ labs in a row with no hints and first attempt",
    SHELL_SHOCKED: "Found the command-injection bug and captured the flag on the first attempt without hints",
    SOURCE_WHISPERER: "Found the hidden export route without using hints",
    MEMORY_MINER: "Completed the Windows memory analysis lab",
    GHOST_IN_THE_RAM: "Completed the memory lab without using hints",
    VOICE_FROM_THE_WIRE: "Reconstructed the VoIP call and captured the flag",
    SIP_WHISPERER: "Completed the VoIP lab without hints on the first attempt",
    RANGEBOX_ROOKIE: "Completed the first RangeBox exercise",
    FILE_HUNTER: "Completed the RangeBox file hunt",
    HEADER_HUNTER: "Completed the RangeBox network basics lab",
    SOURCE_SLEUTH: "Completed the RangeBox browser and source lab",
    LOG_DETECTIVE: "Read the access log and captured the flag",
    LOG_REVIEWER: "Completed the beginner log review and recorded the evidence",
    EVIDENCE_EXPLORER: "Completed the beginner challenge with evidence, confidence, and an alternative explanation",
    STAGE2_EXPLORER: "Completed all six Stage 2 beginner command-line, network, log, and evidence labs",
    RANGEBOX_RANGER: "Completed all four RangeBox basics exercises",
    FORENSICS_PATHFINDER: "Completed both Digital Forensics exercises",
    MFA_RECOVERY_ACE: "Recovered an MFA-protected account through a public recovery answer",
    PROVENANCE_ANALYST: "Identified synthetic media from provenance evidence rather than visual clues",
    LIQUIDITY_TRACKER: "Traced a simulated rug pull to the drained wallet",
    DIGITAL_FRONTIER: "Completed the MFA, media provenance, and crypto rug-pull labs",
    AD_PATHFINDER: "Completed all nine Active Directory pathway exercises",
    APPSEC_ARCHITECT: "Completed all ten Modern Application Security pathway exercises",
    AI_PATHFINDER: "Completed all three AI security exercises",
    IDENTITY_GUARDIAN: "Completed all three identity and access exercises",
    OT_DEFENDER: "Completed all four OT and industrial protocol exercises",
    MALWARE_ANALYST: "Completed every malware analysis exercise",
    METASPLOIT_OPERATOR: "Completed every Metasploit operations exercise",
    HIGH_SCHOOL_EXPLORER: "Completed all eight Beginning Cybersecurity level 1 foundation exercises",
    FORENSICS_CHAMPION: "Completed all five Digital Forensics exercises, including topology and live memory",
    OSINT_INVESTIGATOR: "Completed all eight OSINT exercises",
    LEARNING_1H: "Spent at least 1 hour learning on exercises",
    LEARNING_5H: "Spent at least 5 hours learning on exercises",
    LEARNING_15H: "Spent at least 15 hours learning on exercises",
    LEARNING_30H: "Spent at least 30 hours learning on exercises",
    LOGIN_STREAK_3: "Signed in on 3 consecutive days",
    LOGIN_STREAK_7: "Signed in on 7 consecutive days",
    LOGIN_STREAK_30: "Signed in on 30 consecutive days",
    QUIZ_ACE: "Scored 100% on an exercise knowledge check",
    QUIZ_EXPLORER: "Completed knowledge checks across five exercises",
    QUIZ_SCHOLAR: "Reached 80% or better on ten exercise knowledge checks",
    QUIZ_COMEBACK: "Improved a knowledge-check score by 30 points or more",
    QUIZ_PLATINUM: "Answered all three sampled questions correctly on an exercise check",
    QUIZ_RELEVANCE_ACE: "Earned a perfect sampled check on an advanced or expert exercise",
    QUIZ_HAT_TRICK: "Earned perfect sampled checks on three different exercises",
    QUIZ_FIVE_STREAK: "Passed five exercise knowledge checks in a row",
    QUIZ_TIER_CLIMB: "Climbed from below 70% to a perfect sampled check",
    QUIZ_POLYMATH: "Earned perfect sampled checks across three different tracks",
    DEVFEST_DISCOVERY: "Completed the DevFest Cyber Discovery Experience across four disciplines",
}

# The three browser-first DevFest starter exercises. These slugs are stable;
# the hidden DevFest achievement uses them rather than a track-wide count.
DEVFEST_LAB_SLUGS = (
    "beginning-cybersecurity-4-1-devfest-community-portal",
    "software-security-1-1-hidden-export-route",
    "software-security-2-1-diagnostics-command-injection",
)

# RangeBox basics and Digital Forensics collections. The collection badges are
# global, so they are reachable whether the exercises are assigned to a course
# or played as standalone labs.
RANGEBOX_BASIC_LAB_SLUGS = (
    "beginning-cybersecurity-1-1-rangebox-first-steps",
    "beginning-cybersecurity-1-2-rangebox-file-hunt",
    "beginning-cybersecurity-2-1-rangebox-network-basics",
    "beginning-cybersecurity-2-2-rangebox-browser-and-source",
)

# The six Stage 2 beginner labs form the first full command-line, network,
# log, and evidence sequence. The collection badge is global.
STAGE2_LAB_SLUGS = (
    "beginning-cybersecurity-2-1-rangebox-network-basics",
    "beginning-cybersecurity-2-2-rangebox-browser-and-source",
    "beginning-cybersecurity-2-3-email-metadata",
    "beginning-cybersecurity-2-4-mfa-lost-phone",
    "beginning-cybersecurity-2-5-rangebox-log-review",
    "beginning-cybersecurity-2-6-rangebox-beginner-challenge",
)

FORENSICS_LAB_SLUGS = (
    "forensics-1-1-windows-memory-volatility",
    "forensics-2-1-voip-call-reconstruction",
)

# Beginning Cybersecurity Digital Frontier collection. Each lab also awards its own badge.
DIGITAL_FRONTIER_LAB_SLUGS = (
    "beginning-cybersecurity-2-4-mfa-lost-phone",
    "beginning-cybersecurity-3-2-media-provenance",
    "beginning-cybersecurity-4-2-crypto-rug-pull",
)

# Level 11 pathways. A pathway badge is global, so a learner earns it whether
# the exercises are assigned to a course or played from the catalogue.
AD_PATHWAY_LAB_SLUGS = (
    "windows-11-1-ad-domain-enumeration",
    "windows-11-2-kerberoasting",
    "windows-11-3-asrep-spray",
    "windows-11-4-acl-dacl-abuse",
    "windows-11-5-delegation-abuse",
    "windows-11-6-adcs-abuse",
    "windows-11-7-dcsync-tickets",
    "windows-11-8-gpo-laps-defence",
    "windows-11-9-ad-capstone",
)

APPSEC_PATHWAY_LAB_SLUGS = (
    "web-11-1-api-inventory",
    "web-11-2-api-bola-bfla",
    "web-11-3-graphql-security",
    "web-11-4-jwt-security",
    "web-11-5-oauth-abuse",
    "web-11-6-devsecops-pipeline",
    "web-11-7-container-security",
    "web-11-8-kubernetes-security",
    "web-11-9-supply-chain-integrity",
    "web-11-10-modern-appsec-capstone",
)

# Newer tracks and themed collections. Each tuple is the full published set at
# the time of the release; the award requires every slug to resolve, so a
# missing lab cannot quietly shorten the badge.
AI_LAB_SLUGS = (
    "ai-1-1-prompt-injection-basics",
    "ai-1-2-jailbreak-policy-bypass",
    "ai-1-3-indirect-prompt-injection",
)

IDENTITY_LAB_SLUGS = (
    "identity-1-1-secure-authentication",
    "identity-1-2-oauth-oidc-sso",
    "identity-2-1-identity-lifecycle",
)

OT_LAB_SLUGS = (
    "ot-1-1-modbus-register-analysis",
    "ot-1-2-modbus-setpoint-tampering",
    "ot-1-3-modbus-gateway-bypass",
    "ot-2-1-s7comm-register-access",
)

MALWARE_LAB_SLUGS = (
    "malware-1-1-eicar-triage",
    "malware-1-2-strings-static-analysis",
    "malware-1-3-ghidra-static-reversing",
    "malware-1-4-c2-pcap-wireshark",
    "malware-1-5-inetsim-c2-detection",
    "malware-1-6-email-attachment-analysis",
    "malware-1-7-embedded-js-worddoc-inetsim",
    "malware-2-1-pe-header-analysis",
    "malware-2-2-yara-fundamentals",
    "malware-2-3-yara-incident-triage",
)

METASPLOIT_LAB_SLUGS = (
    "metasploit-1-1-workspace-and-modules",
    "metasploit-1-2-service-discovery",
    "metasploit-1-3-validate-before-exploit",
    "metasploit-1-4-first-shell",
    "metasploit-2-1-meterpreter-session",
    "metasploit-2-2-database-credentials",
    "metasploit-2-3-pivot-to-local-service",
    "metasploit-2-4-persistence-and-reporting",
)

HIGH_SCHOOL_GRADE9_LAB_SLUGS = (
    "beginning-cybersecurity-1-1-rangebox-first-steps",
    "beginning-cybersecurity-1-2-rangebox-file-hunt",
    "beginning-cybersecurity-1-3-cyberchef-base64-basics",
    "beginning-cybersecurity-1-4-cyberchef-caesar-shift",
    "beginning-cybersecurity-1-5-cyberchef-layered-message",
    "beginning-cybersecurity-1-6-read-the-link",
    "beginning-cybersecurity-1-7-know-the-file",
    "beginning-cybersecurity-1-8-forwarded-message",
)

FORENSICS_ALL_LAB_SLUGS = (
    "forensics-1-1-windows-memory-volatility",
    "forensics-2-1-voip-call-reconstruction",
    "forensics-2-2-topology-forensics-guided",
    "forensics-2-3-topology-forensics-independent",
    "forensics-3-1-live-linux-memory",
)

OSINT_LAB_SLUGS = (
    "osint-1-1-public-footprint",
    "osint-1-2-image-intelligence",
    "osint-1-3-exif-metadata",
    "osint-2-1-source-code-intelligence",
    "osint-2-2-public-homepage",
    "osint-2-3-responsive-leak",
    "osint-2-4-public-profile",
    "osint-2-5-public-banner",
)

# Triggers available to admin-defined achievements. The value is what the
# settings UI shows; the evaluator below implements each one.
CUSTOM_ACHIEVEMENT_TRIGGERS = {
    "labs_completed": "Complete N exercises in the course",
    "no_hint_labs": "Complete N exercises without using hints",
    "perfect_labs": "Complete N exercises on the first attempt",
    "course_completed": "Complete every visible exercise assigned to the course",
    "osint_labs_completed": "Complete N OSINT exercises in the course",
    "osint_no_hint_labs": "Complete N OSINT exercises without using hints",
    "osint_perfect_labs": "Complete N OSINT exercises on the first attempt",
    "osint_track_completed": "Complete every assigned OSINT exercise in the course",
    "software_security_labs": "Complete N Software Security exercises",
    "software_security_no_hint_labs": "Complete N Software Security exercises without hints",
    "devfest_labs": "Complete N DevFest starter exercises",
    "devfest_no_hint_labs": "Complete N DevFest starter exercises without hints",
    "comeback_labs": "Complete N exercises after 5 or more flag attempts",
    "night_labs": "Complete N exercises between 00:00 and 05:00",
    "all_tracks_completed": "Complete at least one exercise in every active track",
}

BUILTIN_ACHIEVEMENT_ICONS = {
    FIRST_BLOOD: "\U0001F3AF",
    NO_HINTS: "\U0001F9E0",
    PERFECTIONIST: "\u2B50",
    SPEED_DEMON: "\u26A1",
    CLEAN_SWEEP: "\U0001F3C6",
    STREAK: "\U0001F525",
    SHELL_SHOCKED: "\U0001F4A5",
    SOURCE_WHISPERER: "\U0001F50E",
    MEMORY_MINER: "\U0001F9E0",
    GHOST_IN_THE_RAM: "\U0001F47B",
    VOICE_FROM_THE_WIRE: "\U0001F399\uFE0F",
    SIP_WHISPERER: "\U0001F4DE",
    RANGEBOX_ROOKIE: "\U0001F579\uFE0F",
    FILE_HUNTER: "\U0001F5C2\uFE0F",
    HEADER_HUNTER: "\U0001F4E1",
    SOURCE_SLEUTH: "\U0001F50E",
    LOG_DETECTIVE: "\U0001F4DC",
    LOG_REVIEWER: "\U0001F4C4",
    EVIDENCE_EXPLORER: "\U0001F9ED",
    STAGE2_EXPLORER: "\U0001F680",
    RANGEBOX_RANGER: "\U0001F3D5\uFE0F",
    FORENSICS_PATHFINDER: "\U0001F9ED",
    MFA_RECOVERY_ACE: "\U0001F511",
    PROVENANCE_ANALYST: "\U0001F50E",
    LIQUIDITY_TRACKER: "\U0001F4B8",
    DIGITAL_FRONTIER: "\U0001F9ED",
    AD_PATHFINDER: "\U0001F5DD\uFE0F",
    APPSEC_ARCHITECT: "\U0001F6E1\uFE0F",
    AI_PATHFINDER: "\U0001F916",
    IDENTITY_GUARDIAN: "\U0001F510",
    OT_DEFENDER: "\U0001F3ED",
    MALWARE_ANALYST: "\U0001F9A0",
    METASPLOIT_OPERATOR: "\U0001F6E0\uFE0F",
    HIGH_SCHOOL_EXPLORER: "\U0001F392",
    FORENSICS_CHAMPION: "\U0001F50E",
    OSINT_INVESTIGATOR: "\U0001F575\uFE0F",
    LEARNING_1H: "\U0001F331",
    LEARNING_5H: "\U0001F50D",
    LEARNING_15H: "\U0001F4DA",
    LEARNING_30H: "\U0001F393",
    LOGIN_STREAK_3: "\U0001F4C5",
    LOGIN_STREAK_7: "\U0001F5D3\uFE0F",
    LOGIN_STREAK_30: "\U0001F3C5",
    QUIZ_ACE: "\U0001F3AF",
    QUIZ_EXPLORER: "\U0001F9ED",
    QUIZ_SCHOLAR: "\U0001F393",
    QUIZ_COMEBACK: "\U0001F4C8",
    QUIZ_PLATINUM: "\U0001F48E",
    QUIZ_RELEVANCE_ACE: "\U0001F3C6",
    QUIZ_HAT_TRICK: "\U0001F3A9",
    QUIZ_FIVE_STREAK: "\U0001F525",
    QUIZ_TIER_CLIMB: "\U0001F4C8",
    QUIZ_POLYMATH: "\U0001F9E0",
    DEVFEST_DISCOVERY: "\U0001F9ED",
}

# --- Competition-specific achievements -------------------------------------
# Awards earned inside a time-boxed event are stored with the same Achievement
# table, but the event id is part of the type. This keeps the unique index and
# needs no schema change while still letting a learner win the same badge in
# different competitions. Codes are short so the type fits VARCHAR(30).
COMPETITION_PREFIX = "comp_"

COMPETITION_BADGE_INFO = {
    "c": ("Competitor", "Solved at least one exercise in the event", "\U0001F3BD"),
    "fb": ("Event First Blood", "First participant to solve an exercise in the event", "\U0001F3AF"),
    "cs": ("Event Clean Sweep", "Solved every exercise in the event", "\U0001F3C6"),
    "pr": ("Perfect Event", "Solved every event exercise without hints and on the first attempt", "\U0001F48E"),
    "ch": ("Champion", "Finished first in the event", "\U0001F947"),
    "ru": ("Runner-up", "Finished second in the event", "\U0001F948"),
    "tp": ("Third Place", "Finished third in the event", "\U0001F949"),
}

COMPETITION_PLACEMENT_CODES = {1: "ch", 2: "ru", 3: "tp"}


def competition_achievement_type(competition_id: int, code: str) -> str:
    """Build the stored type for an event badge."""
    return f"{COMPETITION_PREFIX}{competition_id}_{code}"


def competition_achievement_parts(achievement_type: str) -> tuple[int, str] | None:
    """Return (competition_id, badge_code) for an event award type."""
    if not achievement_type.startswith(COMPETITION_PREFIX):
        return None
    parts = achievement_type.split("_")
    if len(parts) != 3:
        return None
    try:
        competition_id = int(parts[1])
    except ValueError:
        return None
    if parts[2] not in COMPETITION_BADGE_INFO:
        return None
    return competition_id, parts[2]


def competition_achievement_display(
    achievement_type: str, competition_name: str | None
) -> tuple[str, str, str] | None:
    """Return (label, icon, description) for an event badge."""
    parts = competition_achievement_parts(achievement_type)
    if not parts:
        return None
    label, description, icon = COMPETITION_BADGE_INFO[parts[1]]
    if competition_name:
        label = f"{competition_name}: {label}"
        description = f"{description} ({competition_name})"
    return label, icon, description



def custom_achievement_type(custom_id: int) -> str:
    """Achievement type stored for an admin-defined achievement."""
    return f"custom_{custom_id}"


def custom_achievement_id(achievement_type: str) -> int | None:
    """Return the definition ID for a ``custom_<id>`` award type."""
    if not achievement_type.startswith("custom_"):
        return None
    try:
        return int(achievement_type.split("_", 1)[1])
    except (ValueError, IndexError):
        return None


# Kept for the existing internal call sites; new code should use the public
# helper above.
_custom_id_from_type = custom_achievement_id


def resolve_achievement_label(db: Session, achievement_type: str) -> str:
    """Human label for a built-in, competition, or admin-defined achievement."""
    if achievement_type in ACHIEVEMENT_LABELS:
        return ACHIEVEMENT_LABELS[achievement_type]
    competition_parts = competition_achievement_parts(achievement_type)
    if competition_parts:
        competition = db.query(Competition).filter(
            Competition.id == competition_parts[0]
        ).first()
        display = competition_achievement_display(
            achievement_type, competition.name if competition else None
        )
        if display:
            return display[0]
    custom_id = _custom_id_from_type(achievement_type)
    if custom_id is not None:
        row = db.query(CustomAchievement).filter(
            CustomAchievement.id == custom_id
        ).first()
        if row:
            return row.name
    return achievement_type


def resolve_achievement_icon(db: Session, achievement_type: str) -> str:
    """Emoji icon for a built-in, competition, or admin-defined achievement."""
    if achievement_type in BUILTIN_ACHIEVEMENT_ICONS:
        return BUILTIN_ACHIEVEMENT_ICONS[achievement_type]
    competition_parts = competition_achievement_parts(achievement_type)
    if competition_parts:
        return COMPETITION_BADGE_INFO[competition_parts[1]][2]
    custom_id = _custom_id_from_type(achievement_type)
    if custom_id is not None:
        row = db.query(CustomAchievement).filter(
            CustomAchievement.id == custom_id
        ).first()
        if row and row.icon:
            return row.icon
    return "\U0001F3C5"


def _award(db: Session, user_id: int, course_id: int | None, lab_id: int | None, achievement_type: str):
    """Award an achievement if not already awarded (idempotent)."""
    query = db.query(Achievement).filter(
        Achievement.user_id == user_id,
        Achievement.course_id == course_id,
        Achievement.achievement_type == achievement_type,
    )
    if lab_id is not None:
        query = query.filter(Achievement.lab_id == lab_id)
    else:
        query = query.filter(Achievement.lab_id.is_(None))

    if query.first():
        return

    db.add(Achievement(
        user_id=user_id,
        course_id=course_id,
        lab_id=lab_id,
        achievement_type=achievement_type,
    ))
    logger.info(
        f"Awarded {achievement_type} to user {user_id} "
        f"(course {course_id}) for lab {lab_id}"
    )
    log_activity(db, EventTypes.ACHIEVEMENT_AWARDED,
                  actor_id=user_id, target_type="achievement",
                  target_id=lab_id,
                  target_label=resolve_achievement_label(db, achievement_type),
                  commit=False)


def _award_learning_achievements(db: Session, user_id: int):
    """Award global learning-hour badges from the shared time calculation."""
    from app.services.learning_time import total_learning_minutes

    minutes = total_learning_minutes(db, user_id)
    for threshold, achievement_type in LEARNING_ACHIEVEMENTS:
        if minutes >= threshold:
            _award(db, user_id, None, None, achievement_type)


@retry_on_deadlock
def check_learning_achievements(db: Session, user_id: int):
    """Public entry point for callers that are not completing an exercise."""
    _award_learning_achievements(db, user_id)
    db.commit()


@retry_on_deadlock
def check_quiz_achievements(
    db: Session,
    user_id: int,
    lab_id: int,
    score: int,
    previous_best: int | None,
    *,
    total: int | None = None,
    quiz_source: str | None = None,
):
    """Award the optional knowledge-check badges.

    Quizzes are a benchmark, not a gate. The badges reward curiosity and
    improvement; they never affect lab access or certificates.

    The sampled-check badges are SWOCTS-specific: a learner can earn a platinum
    badge from a short three-question check drawn from the exercise's own bank,
    so the reward is tied to the work they just finished rather than a separate
    exam. ``total`` and ``quiz_source`` are optional for older callers.
    """
    if score >= 100:
        _award(db, user_id, None, None, QUIZ_ACE)
        if total and total >= 3 and quiz_source in {"lab", "certification"}:
            _award(db, user_id, None, None, QUIZ_PLATINUM)
            lab = db.query(Lab).filter(Lab.id == lab_id).first()
            if lab and str(lab.difficulty or "").lower() in {"advanced", "expert"}:
                _award(db, user_id, None, None, QUIZ_RELEVANCE_ACE)
    if previous_best is not None and score - previous_best >= 30:
        _award(db, user_id, None, None, QUIZ_COMEBACK)
    if previous_best is not None and previous_best < 70 and score >= 100:
        _award(db, user_id, None, None, QUIZ_TIER_CLIMB)

    rows = db.query(
        ExerciseQuizAttempt.lab_id,
        func.max(ExerciseQuizAttempt.score),
    ).filter(
        ExerciseQuizAttempt.user_id == user_id,
    ).group_by(ExerciseQuizAttempt.lab_id).all()
    if len(rows) >= 5:
        _award(db, user_id, None, None, QUIZ_EXPLORER)
    if sum(1 for _, best in rows if (best or 0) >= 80) >= 10:
        _award(db, user_id, None, None, QUIZ_SCHOLAR)

    perfect_lab_ids = [
        row[0]
        for row in db.query(ExerciseQuizAttempt.lab_id)
        .filter(
            ExerciseQuizAttempt.user_id == user_id,
            ExerciseQuizAttempt.completed_at.isnot(None),
            ExerciseQuizAttempt.score >= 100,
            ExerciseQuizAttempt.total >= 3,
        )
        .distinct()
        .all()
    ]
    if len(perfect_lab_ids) >= 3:
        _award(db, user_id, None, None, QUIZ_HAT_TRICK)
        labs = (
            db.query(Lab)
            .options(joinedload(Lab.level).joinedload(Level.track))
            .filter(Lab.id.in_(perfect_lab_ids))
            .all()
        )
        tracks = {
            lab.level.track.slug
            for lab in labs
            if lab.level and lab.level.track and lab.level.track.slug
        }
        if len(tracks) >= 3:
            _award(db, user_id, None, None, QUIZ_POLYMATH)

    recent = (
        db.query(ExerciseQuizAttempt.passed)
        .filter(
            ExerciseQuizAttempt.user_id == user_id,
            ExerciseQuizAttempt.completed_at.isnot(None),
        )
        .order_by(ExerciseQuizAttempt.id.desc())
        .limit(5)
        .all()
    )
    if len(recent) == 5 and all(row[0] for row in recent):
        _award(db, user_id, None, None, QUIZ_FIVE_STREAK)

    db.commit()


@retry_on_deadlock
def check_login_streak_achievements(db: Session, user_id: int, streak_days: int):
    """Award global badges when a sign-in streak reaches a threshold."""
    for days, achievement_type in LOGIN_STREAK_ACHIEVEMENTS:
        if streak_days >= days:
            _award(db, user_id, None, None, achievement_type)
    db.commit()


def _check_lab_badges(
    db: Session,
    user_id: int,
    course_id: int | None,
    lab: Lab,
    completion: LabCompletion,
):
    """Award the hidden per-lab badges for the RangeBox and Forensics labs."""
    if lab.slug == "forensics-1-1-windows-memory-volatility":
        _award(db, user_id, course_id, lab.id, MEMORY_MINER)
        if completion.hints_used == 0:
            _award(db, user_id, course_id, lab.id, GHOST_IN_THE_RAM)
    elif lab.slug == "forensics-2-1-voip-call-reconstruction":
        _award(db, user_id, course_id, lab.id, VOICE_FROM_THE_WIRE)
        if completion.hints_used == 0 and completion.attempts == 1:
            _award(db, user_id, course_id, lab.id, SIP_WHISPERER)
    elif lab.slug == "beginning-cybersecurity-1-1-rangebox-first-steps":
        _award(db, user_id, course_id, lab.id, RANGEBOX_ROOKIE)
    elif lab.slug == "beginning-cybersecurity-1-2-rangebox-file-hunt":
        _award(db, user_id, course_id, lab.id, FILE_HUNTER)
    elif lab.slug == "beginning-cybersecurity-2-1-rangebox-network-basics":
        _award(db, user_id, course_id, lab.id, HEADER_HUNTER)
    elif lab.slug == "beginning-cybersecurity-2-2-rangebox-browser-and-source":
        _award(db, user_id, course_id, lab.id, SOURCE_SLEUTH)
    elif lab.slug == "beginning-cybersecurity-3-1-rangebox-log-detective":
        _award(db, user_id, course_id, lab.id, LOG_DETECTIVE)
    elif lab.slug == "beginning-cybersecurity-2-5-rangebox-log-review":
        _award(db, user_id, course_id, lab.id, LOG_REVIEWER)
    elif lab.slug == "beginning-cybersecurity-2-6-rangebox-beginner-challenge":
        _award(db, user_id, course_id, lab.id, EVIDENCE_EXPLORER)
    elif lab.slug == "beginning-cybersecurity-2-4-mfa-lost-phone":
        _award(db, user_id, course_id, lab.id, MFA_RECOVERY_ACE)
    elif lab.slug == "beginning-cybersecurity-3-2-media-provenance":
        _award(db, user_id, course_id, lab.id, PROVENANCE_ANALYST)
    elif lab.slug == "beginning-cybersecurity-4-2-crypto-rug-pull":
        _award(db, user_id, course_id, lab.id, LIQUIDITY_TRACKER)

    # Existing hidden software-security badges.
    if (lab.slug == "software-security-2-1-diagnostics-command-injection"
            and completion.hints_used == 0
            and completion.attempts == 1):
        _award(db, user_id, course_id, lab.id, SHELL_SHOCKED)
    if (lab.slug == "software-security-1-1-hidden-export-route"
            and completion.hints_used == 0):
        _award(db, user_id, course_id, lab.id, SOURCE_WHISPERER)


def _check_collection_achievements(db: Session, user_id: int):
    """Award global collection badges for the new lab families."""
    completed = {
        row[0] for row in db.query(LabCompletion.lab_id).filter(
            LabCompletion.user_id == user_id,
            LabCompletion.flag_submitted.isnot(None),
            LabCompletion.flag_submitted != "",
        ).all()
    }
    if not completed:
        return

    def _lab_ids(slugs):
        return {
            row[0] for row in db.query(Lab.id).filter(Lab.slug.in_(slugs)).all()
        }

    def _complete(slugs):
        """True only when every published slug resolves and was completed."""
        unique = set(slugs)
        ids = _lab_ids(unique)
        return len(ids) == len(unique) and ids.issubset(completed)

    collections = (
        (RANGEBOX_BASIC_LAB_SLUGS, RANGEBOX_RANGER),
        (STAGE2_LAB_SLUGS, STAGE2_EXPLORER),
        (FORENSICS_LAB_SLUGS, FORENSICS_PATHFINDER),
        (FORENSICS_ALL_LAB_SLUGS, FORENSICS_CHAMPION),
        (DIGITAL_FRONTIER_LAB_SLUGS, DIGITAL_FRONTIER),
        (AD_PATHWAY_LAB_SLUGS, AD_PATHFINDER),
        (APPSEC_PATHWAY_LAB_SLUGS, APPSEC_ARCHITECT),
        (AI_LAB_SLUGS, AI_PATHFINDER),
        (IDENTITY_LAB_SLUGS, IDENTITY_GUARDIAN),
        (OT_LAB_SLUGS, OT_DEFENDER),
        (MALWARE_LAB_SLUGS, MALWARE_ANALYST),
        (METASPLOIT_LAB_SLUGS, METASPLOIT_OPERATOR),
        (HIGH_SCHOOL_GRADE9_LAB_SLUGS, HIGH_SCHOOL_EXPLORER),
        (OSINT_LAB_SLUGS, OSINT_INVESTIGATOR),
    )
    for slugs, badge in collections:
        if _complete(slugs):
            _award(db, user_id, None, None, badge)


def _check_competition_achievements(
    db: Session,
    user_id: int,
    lab: Lab,
    completion: LabCompletion,
):
    """Award event badges for a completion inside a competition window.

    Competitions are opt-in and time-boxed, so the same lab can be practised
    outside the event without producing an event badge. Placement badges are
    awarded separately once the event has ended (see
    :func:`award_competition_placements`).
    """
    if not completion or not completion.completed_at:
        return

    events = (
        db.query(Competition)
        .join(
            CompetitionParticipant,
            CompetitionParticipant.competition_id == Competition.id,
        )
        .join(
            CompetitionLab,
            CompetitionLab.competition_id == Competition.id,
        )
        .filter(
            CompetitionParticipant.user_id == user_id,
            CompetitionLab.lab_id == lab.id,
            Competition.start_at <= completion.completed_at,
            Competition.end_at >= completion.completed_at,
            Competition.is_active == True,
            Competition.is_archived == False,
        )
        .all()
    )

    for competition in events:
        event_lab_ids = {
            row[0] for row in db.query(CompetitionLab.lab_id).filter(
                CompetitionLab.competition_id == competition.id
            ).all()
        }
        if not event_lab_ids:
            continue

        rows = db.query(LabCompletion).filter(
            LabCompletion.user_id == user_id,
            LabCompletion.lab_id.in_(event_lab_ids),
            LabCompletion.flag_submitted.isnot(None),
            LabCompletion.flag_submitted != "",
            LabCompletion.completed_at >= competition.start_at,
            LabCompletion.completed_at <= competition.end_at,
        ).all()
        completed_ids = {row.lab_id for row in rows}
        if lab.id not in completed_ids:
            continue

        _award(
            db, user_id, None, None,
            competition_achievement_type(competition.id, "c"),
        )

        if event_lab_ids.issubset(completed_ids):
            _award(
                db, user_id, None, None,
                competition_achievement_type(competition.id, "cs"),
            )
            per_lab = {
                row.lab_id: row for row in rows if row.lab_id in event_lab_ids
            }
            if all(
                per_lab.get(lab_id)
                and per_lab[lab_id].hints_used == 0
                and per_lab[lab_id].attempts == 1
                for lab_id in event_lab_ids
            ):
                _award(
                    db, user_id, None, None,
                    competition_achievement_type(competition.id, "pr"),
                )

        participant_ids = [
            row[0] for row in db.query(CompetitionParticipant.user_id).filter(
                CompetitionParticipant.competition_id == competition.id
            ).all()
        ]
        first = db.query(LabCompletion).filter(
            LabCompletion.user_id.in_(participant_ids),
            LabCompletion.lab_id.in_(event_lab_ids),
            LabCompletion.flag_submitted.isnot(None),
            LabCompletion.flag_submitted != "",
            LabCompletion.completed_at >= competition.start_at,
            LabCompletion.completed_at <= competition.end_at,
        ).order_by(
            LabCompletion.completed_at.asc(), LabCompletion.id.asc()
        ).first()
        if first and first.user_id == user_id:
            _award(
                db, user_id, None, None,
                competition_achievement_type(competition.id, "fb"),
            )


def award_competition_placements(
    db: Session,
    competition: Competition,
    entries: list,
):
    """Award Champion / Runner-up / Third Place after an event has ended.

    ``entries`` is the ordered leaderboard produced by the competitions router.
    Awarding is idempotent, so calling this on each event view is safe.
    """
    for entry in entries[:3]:
        if (entry.get("solved_count") or 0) < 1:
            continue
        code = COMPETITION_PLACEMENT_CODES.get(entry.get("rank"))
        if not code:
            continue
        user_id = entry.get("_user_id") or entry.get("user_id")
        if user_id is None:
            continue
        _award(
            db, user_id, None, None,
            competition_achievement_type(competition.id, code),
        )


@retry_on_deadlock
def check_achievements(db: Session, user_id: int, lab_id: int):
    """Award course-scoped and global achievements for a completed lab.

    Course-scoped badges keep their per-course semantics. A lab that is not
    part of any course the student is enrolled in still awards the global
    badges (hidden lab badges and admin-defined achievements); otherwise a
    student playing standalone labs or a DevFest competition would earn
    nothing, making the hidden set unreachable.

    Called after a successful flag submission and db.commit().
    """
    completion = db.query(LabCompletion).filter(
        LabCompletion.user_id == user_id,
        LabCompletion.lab_id == lab_id,
        LabCompletion.flag_submitted.isnot(None),
        LabCompletion.flag_submitted != "",
    ).first()

    if not completion:
        return

    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        return

    # Event badges are independent of course enrolment: a competition can use
    # the same labs as a course, but only solves inside the event window count.
    _check_competition_achievements(db, user_id, lab, completion)

    # Courses where the user is enrolled
    course_ids = {
        r[0] for r in db.query(CourseEnrollment.course_id).filter(
            CourseEnrollment.user_id == user_id
        ).all()
    }

    assignments = []
    if course_ids:
        assignments = db.query(CourseLabAssignment).filter(
            CourseLabAssignment.course_id.in_(course_ids),
            CourseLabAssignment.lab_id == lab_id,
        ).all()

    if not assignments:
        _check_global_achievements(db, user_id, lab, completion)
        _award_learning_achievements(db, user_id)
        db.commit()
        return

    for assignment in assignments:
        course_id = assignment.course_id

        # Get enrollment date and resets for course-aware filtering
        enrollment = db.query(CourseEnrollment).filter(
            CourseEnrollment.course_id == course_id,
            CourseEnrollment.user_id == user_id,
        ).first()
        if not enrollment:
            continue
        enrolled_at = enrollment.enrolled_at

        # Build reset map for this user+course
        resets = db.query(CourseCompletionReset).filter(
            CourseCompletionReset.course_id == course_id,
            CourseCompletionReset.user_id == user_id,
        ).all()
        reset_map = {}
        for r in resets:
            if r.lab_id not in reset_map or r.reset_at > reset_map[r.lab_id]:
                reset_map[r.lab_id] = r.reset_at

        def _valid_in_course(c, enrolled_at=enrolled_at, reset_map=reset_map):
            """Check if a completion counts in this course context."""
            if not c or not c.completed_at or not c.flag_submitted:
                return False
            if c.completed_at < enrolled_at:
                return False
            lr = reset_map.get(c.lab_id)
            if lr and c.completed_at <= lr:
                return False
            return True

        # Verify current completion is valid in this course
        if not _valid_in_course(completion):
            continue

        # --- first_blood: first in course to complete this lab (course-aware) ---
        all_enrolled_ids = [
            r[0] for r in db.query(CourseEnrollment.user_id).filter(
                CourseEnrollment.course_id == course_id
            ).all()
        ]
        all_completions = db.query(LabCompletion).filter(
            LabCompletion.user_id.in_(all_enrolled_ids),
            LabCompletion.lab_id == lab_id,
            LabCompletion.flag_submitted.isnot(None),
            LabCompletion.flag_submitted != "",
        ).all()

        # Build per-user enrollment dates and resets for first_blood
        enrollment_dates = {
            r.user_id: r.enrolled_at
            for r in db.query(CourseEnrollment).filter(
                CourseEnrollment.course_id == course_id
            ).all()
        }
        all_resets = db.query(CourseCompletionReset).filter(
            CourseCompletionReset.course_id == course_id,
            CourseCompletionReset.lab_id == lab_id,
        ).all()
        all_reset_map = {}
        for r in all_resets:
            key = r.user_id
            if key not in all_reset_map or r.reset_at > all_reset_map[key]:
                all_reset_map[key] = r.reset_at

        first_completer_id = None
        earliest_time = None
        for c in all_completions:
            uid = c.user_id
            ea = enrollment_dates.get(uid)
            if not ea or not c.completed_at or c.completed_at < ea:
                continue
            lr = all_reset_map.get(uid)
            if lr and c.completed_at <= lr:
                continue
            if earliest_time is None or c.completed_at < earliest_time:
                earliest_time = c.completed_at
                first_completer_id = uid

        if first_completer_id == user_id:
            _award(db, user_id, course_id, lab_id, FIRST_BLOOD)

        # --- no_hints: completed with 0 hints ---
        if completion.hints_used == 0:
            _award(db, user_id, course_id, lab_id, NO_HINTS)

        # --- perfectionist: completed on first attempt ---
        if completion.attempts == 1:
            _award(db, user_id, course_id, lab_id, PERFECTIONIST)

        # --- speed_demon: under half the estimated time ---
        if (completion.time_spent_minutes
                and lab.duration_minutes
                and completion.time_spent_minutes < lab.duration_minutes * 0.5):
            _award(db, user_id, course_id, lab_id, SPEED_DEMON)

        # --- hidden per-lab badges (RangeBox, Forensics, Software Security) ---
        _check_lab_badges(db, user_id, course_id, lab, completion)

        # --- clean_sweep: all visible assigned labs in course completed ---
        assigned_lab_ids = {
            a.lab_id for a in db.query(CourseLabAssignment).filter(
                CourseLabAssignment.course_id == course_id
            ).all()
        }
        course_lab_ids = visible_course_lab_ids(
            db, user_id, course_id, assigned_lab_ids
        )
        from app.routers.courses import get_course_completed_lab_ids
        user_completed = get_course_completed_lab_ids(db, user_id, course_id, course_lab_ids)
        if course_lab_ids and course_lab_ids.issubset(user_completed):
            _award(db, user_id, course_id, None, CLEAN_SWEEP)

        # --- streak: 3+ completions in a row, all no hints + first attempt (course-aware) ---
        recent_all = db.query(LabCompletion).filter(
            LabCompletion.user_id == user_id,
            LabCompletion.lab_id.in_(course_lab_ids),
            LabCompletion.flag_submitted.isnot(None),
            LabCompletion.flag_submitted != "",
        ).order_by(LabCompletion.completed_at.desc(), LabCompletion.id.desc()).all()

        recent_valid = [c for c in recent_all if _valid_in_course(c)][:3]

        if (len(recent_valid) >= 3
                and all(c.hints_used == 0 and c.attempts == 1 for c in recent_valid)):
            _award(db, user_id, course_id, None, STREAK)

        # --- admin-defined achievements ---
        valid_completions = [c for c in recent_all if _valid_in_course(c)]
        _check_custom_achievements(
            db, user_id, course_id, course_lab_ids, valid_completions,
        )

    _check_collection_achievements(db, user_id)
    _award_learning_achievements(db, user_id)

    db.commit()


def _check_global_achievements(
    db: Session, user_id: int, lab: Lab, completion: LabCompletion
):
    """Awards that are not tied to a course enrolment.

    Runs when the completed lab is not assigned to any course the student is
    enrolled in: standalone public labs and competition challenges. The same
    admin-defined definitions are evaluated with a global scope (NULL
    ``course_id``) so DevFest Ghost, Range Cartographer, and the hidden lab
    badges are reachable without a course.
    """
    completions = db.query(LabCompletion).filter(
        LabCompletion.user_id == user_id,
        LabCompletion.flag_submitted.isnot(None),
        LabCompletion.flag_submitted != "",
    ).all()

    # Hidden lab badges are per-lab, not per-course.
    _check_lab_badges(db, user_id, None, lab, completion)

    active_lab_ids = {
        row[0] for row in db.query(Lab.id).filter(Lab.is_active == True).all()
    }
    _check_collection_achievements(db, user_id)
    _check_custom_achievements(db, user_id, None, active_lab_ids, completions)


def _track_lab_ids(db: Session, track_slug: str) -> set:
    """All lab IDs in one track, used by hidden track-specific badges."""
    return {
        row[0] for row in db.query(Lab.id).join(
            Level, Lab.level_id == Level.id
        ).join(
            Track, Level.track_id == Track.id
        ).filter(Track.slug == track_slug).all()
    }


def _all_tracks_completed(db: Session, user_id: int) -> bool:
    """True when the user has completed at least one lab in every active track.

    Only tracks that currently contain active labs count, so an empty future
    track cannot make the badge impossible to earn.
    """
    active_track_ids = {
        row[0] for row in db.query(Track.id).join(
            Level, Level.track_id == Track.id
        ).join(
            Lab, Lab.level_id == Level.id
        ).filter(
            Track.is_active == True,
            Lab.is_active == True,
        ).distinct().all()
    }
    if not active_track_ids:
        return False

    completed_track_ids = {
        row[0] for row in db.query(Track.id).join(
            Level, Level.track_id == Track.id
        ).join(
            Lab, Lab.level_id == Level.id
        ).join(
            LabCompletion, LabCompletion.lab_id == Lab.id
        ).filter(
            LabCompletion.user_id == user_id,
            LabCompletion.flag_submitted.isnot(None),
            LabCompletion.flag_submitted != "",
        ).distinct().all()
    }
    return active_track_ids.issubset(completed_track_ids)


def _check_custom_achievements(
    db: Session,
    user_id: int,
    course_id: int | None,
    course_lab_ids: set,
    valid_completions: list,
):
    """Evaluate the admin-defined achievements for one user and course.

    Definitions are global (they apply to every course); an award is still
    scoped to the course, so the same definition can be earned once per course.
    """
    definitions = db.query(CustomAchievement).filter(
        CustomAchievement.is_active == True
    ).all()
    if not definitions:
        return

    labs_completed = len(valid_completions)
    no_hint_labs = sum(1 for c in valid_completions if c.hints_used == 0)
    perfect_labs = sum(1 for c in valid_completions if c.attempts == 1)
    completed_lab_ids = {c.lab_id for c in valid_completions}
    course_completed = bool(course_lab_ids) and course_lab_ids.issubset(completed_lab_ids)

    # OSINT-specific progress. The trigger uses the track slug rather than a
    # hard-coded lab list so future OSINT exercises count automatically.
    osint_lab_ids = _track_lab_ids(db, "osint")
    osint_completions = [c for c in valid_completions if c.lab_id in osint_lab_ids]
    osint_labs_completed = len(osint_completions)
    osint_no_hint_labs = sum(1 for c in osint_completions if c.hints_used == 0)
    osint_perfect_labs = sum(1 for c in osint_completions if c.attempts == 1)
    osint_assigned_lab_ids = course_lab_ids & osint_lab_ids
    osint_track_completed = (
        bool(osint_assigned_lab_ids)
        and osint_assigned_lab_ids.issubset(completed_lab_ids)
    )

    software_security_lab_ids = _track_lab_ids(db, "software-security")
    software_security_completions = [
        c for c in valid_completions if c.lab_id in software_security_lab_ids
    ]
    software_security_labs = len(software_security_completions)
    software_security_no_hints = sum(
        1 for c in software_security_completions if c.hints_used == 0
    )

    devfest_lab_ids = {
        row[0] for row in db.query(Lab.id).filter(
            Lab.slug.in_(DEVFEST_LAB_SLUGS)
        ).all()
    }
    devfest_completions = [
        c for c in valid_completions if c.lab_id in devfest_lab_ids
    ]
    devfest_labs = len(devfest_completions)
    devfest_no_hints = sum(1 for c in devfest_completions if c.hints_used == 0)

    comeback_labs = sum(1 for c in valid_completions if (c.attempts or 0) >= 5)
    night_labs = sum(
        1 for c in valid_completions
        if c.completed_at and 0 <= c.completed_at.hour < 5
    )
    all_tracks_completed = _all_tracks_completed(db, user_id)

    for definition in definitions:
        if definition.trigger == "no_hint_labs":
            reached = no_hint_labs >= (definition.threshold or 1)
        elif definition.trigger == "perfect_labs":
            reached = perfect_labs >= (definition.threshold or 1)
        elif definition.trigger == "course_completed":
            reached = course_completed
        elif definition.trigger == "osint_labs_completed":
            reached = osint_labs_completed >= (definition.threshold or 1)
        elif definition.trigger == "osint_no_hint_labs":
            reached = osint_no_hint_labs >= (definition.threshold or 1)
        elif definition.trigger == "osint_perfect_labs":
            reached = osint_perfect_labs >= (definition.threshold or 1)
        elif definition.trigger == "osint_track_completed":
            reached = osint_track_completed
        elif definition.trigger == "software_security_labs":
            reached = software_security_labs >= (definition.threshold or 1)
        elif definition.trigger == "software_security_no_hint_labs":
            reached = software_security_no_hints >= (definition.threshold or 1)
        elif definition.trigger == "devfest_labs":
            reached = devfest_labs >= (definition.threshold or 1)
        elif definition.trigger == "devfest_no_hint_labs":
            reached = devfest_no_hints >= (definition.threshold or 1)
        elif definition.trigger == "comeback_labs":
            reached = comeback_labs >= (definition.threshold or 1)
        elif definition.trigger == "night_labs":
            reached = night_labs >= (definition.threshold or 1)
        elif definition.trigger == "all_tracks_completed":
            reached = all_tracks_completed
        else:  # labs_completed (default)
            reached = labs_completed >= (definition.threshold or 1)

        if reached:
            _award(
                db, user_id, course_id, None,
                custom_achievement_type(definition.id),
            )

