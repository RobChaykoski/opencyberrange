#!/usr/bin/env python3
"""
Seed script to populate tracks and levels for the curriculum
Run inside the backend container or with proper database connection
"""

import os
import sys

# Add the app directory to path if running standalone
sys.path.insert(0, '/app')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Database connection
DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql://labuser:labpass@db:5432/labdb')
engine = create_engine(DATABASE_URL, connect_args={"application_name": "ocr-app-cli"})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Track definitions
TRACKS = [   {   'name': 'Windows Penetration Testing',
        'slug': 'windows',
        'description': 'Master Windows enumeration, authentication attacks, and service '
                       'exploitation.',
        'icon': 'windows',
        'color': '#0078D4',
        'sort_order': 1,
        'levels': [   {   'level_number': 1,
                          'name': 'Reconnaissance Fundamentals',
                          'description': 'Building enumeration skills through repetition'},
                      {   'level_number': 2,
                          'name': 'SMB Enumeration Part 1',
                          'description': 'Mastering SMB enumeration techniques'},
                      {   'level_number': 3,
                          'name': 'SMB Credential Attacks',
                          'description': 'Building credential attack skills'},
                      {   'level_number': 4,
                          'name': 'RDP Enumeration and Exploitation',
                          'description': 'Applying enumeration pattern to RDP'},
                      {   'level_number': 5,
                          'name': 'WinRM Enumeration and Exploitation',
                          'description': 'Applying pattern to WinRM service'},
                      {   'level_number': 6,
                          'name': 'MS-SQL Enumeration and Exploitation',
                          'description': 'Applying pattern to database services'},
                      {   'level_number': 7,
                          'name': 'LDAP Enumeration and Exploitation',
                          'description': 'Applying pattern to directory services'},
                      {   'level_number': 8,
                          'name': 'Credential Reuse and Lateral Movement',
                          'description': 'Combining previously learned skills, introducing '
                                         'automation with CrackMapExec'},
                      {   'level_number': 9,
                          'name': 'Comprehensive Windows Penetration Test',
                          'description': 'Final comprehensive testing using all skills, with '
                                         'CrackMapExec as primary automation tool'},
                      {   'level_number': 11,
                          'name': 'Active Directory Attack and Remediation',
                          'description': 'Kerberos roasting, ACL and delegation abuse, AD CS, '
                                         'DCSync, GPO/LAPS defence, and a capstone.'}]},
    {   'name': 'Linux Fundamentals',
        'slug': 'linux',
        'description': 'Learn Linux enumeration, privilege escalation, and system exploitation '
                       'techniques.',
        'icon': 'linux',
        'color': '#E95420',
        'sort_order': 2,
        'levels': [   {   'level_number': 1,
                          'name': 'Linux Reconnaissance',
                          'description': 'Basic Linux service enumeration'},
                      {   'level_number': 2,
                          'name': 'SSH Enumeration and Exploitation',
                          'description': 'SSH service attacks'},
                      {   'level_number': 3,
                          'name': 'Web Services on Linux',
                          'description': 'Apache, Nginx enumeration'},
                      {   'level_number': 4,
                          'name': 'Linux Privilege Escalation',
                          'description': 'SUID, sudo, cron exploitation'},
                      {   'level_number': 5,
                          'name': 'Comprehensive Linux Penetration Test',
                          'description': 'Full Linux attack chain'},
                      {   'level_number': 9,
                          'name': 'Capstone Assessments',
                          'description': 'End-to-end incident and recovery scenarios'}]},
    {   'name': 'Web Application Security',
        'slug': 'web',
        'description': 'Discover and exploit common web vulnerabilities including injection, XSS, '
                       'and authentication flaws.',
        'icon': 'web',
        'color': '#22C55E',
        'sort_order': 3,
        'levels': [   {   'level_number': 1,
                          'name': 'Web Reconnaissance',
                          'description': 'Directory enumeration, technology identification'},
                      {   'level_number': 2,
                          'name': 'Injection Vulnerabilities',
                          'description': 'SQL injection, command injection'},
                      {   'level_number': 3,
                          'name': 'Authentication Attacks',
                          'description': 'Brute force, session hijacking'},
                      {   'level_number': 4,
                          'name': 'Cross-Site Scripting (XSS)',
                          'description': 'Reflected, stored, DOM-based XSS'},
                      {   'level_number': 5,
                          'name': 'File Vulnerabilities',
                          'description': 'File upload, LFI, RFI'},
                      {   'level_number': 6,
                          'name': 'Advanced Web Exploitation',
                          'description': 'SSRF, XXE, deserialization'},
                      {   'level_number': 11,
                          'name': 'Modern Application Security',
                          'description': 'API, GraphQL, JWT, OAuth, DevSecOps, containers, '
                                         'Kubernetes, and supply-chain security.'},
                      {   'level_number': 12,
                          'name': 'API Security Top 10',
                          'description': 'OWASP API Security Top 10 object, token, schema, '
                                         'resource, flow, upstream, and inventory risks.'},
                      {   'level_number': 13,
                          'name': 'WAF and Edge Defense',
                          'description': 'BunkerWeb edge baseline, ModSecurity CRS tuning, '
                                         'and WAF incident triage.'}]},
    {   'name': 'Network Security',
        'slug': 'network',
        'description': 'Learn network analysis, traffic capture, man-in-the-middle attacks, and '
                       'network protocol exploitation.',
        'icon': 'network',
        'color': '#8B5CF6',
        'sort_order': 4,
        'levels': [   {   'level_number': 0,
                          'name': 'Network Foundations',
                          'description': 'Ping, DNS, and name-resolution basics before the '
                                         'graded levels'},
                      {   'level_number': 1,
                          'name': 'Network Reconnaissance',
                          'description': 'Network scanning and mapping'},
                      {   'level_number': 2,
                          'name': 'Traffic Analysis',
                          'description': 'Wireshark, packet capture'},
                      {   'level_number': 3,
                          'name': 'Network Protocol Attacks',
                          'description': 'ARP, DNS, DHCP attacks'},
                      {   'level_number': 4,
                          'name': 'Man-in-the-Middle',
                          'description': 'MITM techniques and tools'},
                      {   'level_number': 5,
                          'name': 'Network Services Exploitation',
                          'description': 'FTP, Telnet, SNMP attacks'},
                      {   'level_number': 12,
                          'name': 'Firewalls and Filtering',
                          'description': 'Controlling inbound traffic and hardening firewall '
                                         'policy'}]},
    {   'name': 'Malware Analysis',
        'slug': 'malware',
        'description': 'Triage malicious samples safely: identify, hash, and reason about '
                       'what a file does before anything runs.',
        'icon': 'forensics',
        'color': '#F59E0B',
        'sort_order': 5,
        'levels': [   {   'level_number': 1,
                          'name': 'Malware Fundamentals',
                          'description': 'Safe handling, triage, and sample identification'},
                      {   'level_number': 2,
                          'name': 'Executable Analysis',
                          'description': 'PE headers, sections, imports, and static triage of '
                                         'Windows binaries'}]},
    {   'name': 'OT/ICS Security',
        'slug': 'ot',
        'description': 'Industrial control systems and operational technology: Modbus, '
                       'register maps, and protocol-aware triage.',
        'icon': 'network',
        'color': '#10B981',
        'sort_order': 6,
        'levels': [   {   'level_number': 1,
                          'name': 'Modbus Fundamentals',
                          'description': 'Modbus TCP enumeration and register decoding'},
                      {   'level_number': 2,
                          'name': 'S7comm and PLC Data Blocks',
                          'description': 'S7comm enumeration and data-block reads'},
                      {   'level_number': 3,
                          'name': 'ICS Protocol Forensics',
                          'description': 'TRITON, Industroyer2, and GOOSE traffic '
                                         'analysis from packet captures'}]},
    {   'name': 'AI Hacking',
        'slug': 'ai',
        'description': 'Attack and defend large language model applications: prompt '
                       'injection, jailbreaks, data exposure, and agent abuse.',
        'icon': 'aisec',
        'color': '#EC4899',
        'sort_order': 7,
        'levels': [   {   'level_number': 1,
                          'name': 'AI Security Foundations',
                          'description': 'Prompt injection, policy bypass, and indirect '
                                         'prompt injection against safe mock assistants'},
                      {   'level_number': 2,
                          'name': 'Instruction Hierarchy and Evasion',
                          'description': 'Encoded payloads, multi-turn attacks, and '
                                         'defences that separate data from instructions'},
                      {   'level_number': 3,
                          'name': 'LLM Data Exposure and RAG',
                          'description': 'System-prompt leakage, retrieval poisoning, and '
                                         'secret handling in AI applications'},
                      {   'level_number': 4,
                          'name': 'AI Agents and Tool Abuse',
                          'description': 'Function calling, excessive agency, and indirect '
                                         'injection that reaches an action'},
                      {   'level_number': 5,
                          'name': 'Model Supply Chain and Adversarial ML',
                          'description': 'Model provenance, malicious artifacts, and input '
                                         'manipulation risks'},
                      {   'level_number': 6,
                          'name': 'AI-Assisted Security and Capstone',
                          'description': 'Using AI responsibly in security operations and a '
                                         'full AI application assessment'}]},
    {   'name': 'OSINT',
        'slug': 'osint',
        'description': 'Collect and correlate public information from web pages, '
                       'images, metadata, and code. Follow a fictional organisation\'s '
                       'public footprint without touching a real target.',
        'icon': 'osint',
        'color': '#0EA5E9',
        'sort_order': 8,
        'levels': [   {   'level_number': 1,
                          'name': 'Digital Footprint Foundations',
                          'description': 'Public profiles, robots.txt, source comments, '
                                         'and image metadata'},
                      {   'level_number': 2,
                          'name': 'Code and Sources',
                          'description': 'Static assets, JavaScript comments, and leaked '
                                         'public repository material'},
                      {   'level_number': 3,
                          'name': 'Canary Tokens and Deception',
                          'description': 'Canary tokens, alert triage, and defensive '
                                         'deception against public-source collection'}]},
    {   'name': 'Beginning Cybersecurity',
        'slug': 'beginning-cybersecurity',
        'description': 'A beginner-only pathway for new learners. Start with RangeBox '
                       'basics, build command-line and networking confidence, practise '
                       'defensive evidence, then apply those skills in bounded challenges.',
        'icon': 'brain',
        'color': '#8B5CF6',
        'sort_order': 9,
        'levels': [   {   'level_number': 1,
                          'name': 'RangeBox Foundations',
                          'description': 'Launching the practice desktop, terminal basics, and file discovery'},
                      {   'level_number': 2,
                          'name': 'Command Line, Files, and Networks',
                          'description': 'Terminal fluency, permissions, processes, HTTP, service observation, logs, and evidence'},
                      {   'level_number': 3,
                          'name': 'Defensive Evidence',
                          'description': 'Reading logs, spotting suspicious requests, and explaining evidence'},
                      {   'level_number': 4,
                          'name': 'Applied Challenges',
                          'description': 'Community event challenges, metadata, and '
                                         'browser-only investigations'}]},
    {   'name': 'Software Security',
        'slug': 'software-security',
        'description': 'Read code, find missing checks, and build safe exploits '
                       'against isolated training targets.',
        'icon': 'web',
        'color': '#0EA5E9',
        'sort_order': 10,
        'levels': [   {   'level_number': 1,
                          'name': 'Reading Code for Bugs',
                          'description': 'Source review, hidden routes, and '
                                         'client-side secrets'},
                      {   'level_number': 2,
                          'name': 'Injection and Exploitation',
                          'description': 'Command injection and the first exploit '
                                         'payload'},
                      {   'level_number': 3,
                          'name': 'Authentication and Authorization',
                          'description': 'IDOR, broken access control, and session '
                                         'checks'},
                      {   'level_number': 4,
                          'name': 'Memory Safety and Exploit Development',
                          'description': 'Crash triage, offsets, and a first exploit '
                                         'script'},
                      {   'level_number': 5,
                          'name': 'Capstone Exploit Development',
                          'description': 'End-to-end exploitation, mitigation, and '
                                         'disclosure'}]},
    {   'name': 'Digital Forensics',
        'slug': 'forensics',
        'description': 'Investigate memory and network evidence: reconstruct '
                       'activity from volatile data and captured traffic.',
        'icon': 'forensics',
        'color': '#14B8A6',
        'sort_order': 11,
        'levels': [   {   'level_number': 1,
                          'name': 'Memory Forensics',
                          'description': 'Memory images, processes, and volatile evidence'},
                      {   'level_number': 2,
                          'name': 'Network Forensics',
                          'description': 'Packet captures, voice traffic, and protocol reconstruction'},
                      {   'level_number': 3,
                          'name': 'Live Memory Forensics',
                          'description': 'Live acquisition, evidence handling, and volatile-memory analysis'}]},
    {   'name': 'Identity & Access',
        'slug': 'identity',
        'description': 'Authentication, federation, and the lifecycle of '
                       'accounts, sessions, and tokens.',
        'icon': 'web',
        'color': '#8B5CF6',
        'sort_order': 12,
        'levels': [   {   'level_number': 1,
                          'name': 'Authentication and Federation',
                          'description': 'Sessions, MFA, OAuth/OIDC, and token '
                                         'trust'},
                      {   'level_number': 2,
                          'name': 'Identity Lifecycle',
                          'description': 'Joiners, movers, leavers, access '
                                         'reviews, and service accounts'},
                      {   'level_number': 3,
                          'name': 'Directory and Hybrid Identity',
                          'description': 'Kerberos, service accounts, and hybrid sync trust'},
                      {   'level_number': 4,
                          'name': 'Identity Providers and MFA',
                          'description': 'Keycloak OIDC mappers and Authentik policy bindings'},
                      {   'level_number': 5,
                          'name': 'Federation and Access Review',
                          'description': 'SAML/OIDC trust boundaries and joiner/mover/leaver review'},
                      {   'level_number': 6,
                          'name': 'Identity Governance',
                          'description': 'Roles, separation of duties, and certification campaigns'},
                      {   'level_number': 7,
                          'name': 'IAM Capstone',
                          'description': 'Federated access incident investigation and containment'}]},
    {   'name': 'Metasploit Operations',
        'slug': 'metasploit',
        'description': 'Use the Metasploit Framework for authorised service '
                       'validation, exploitation, and post-exploitation in an '
                       'isolated lab.',
        'icon': 'pentest',
        'color': '#DC2626',
        'sort_order': 13,
        'levels': [   {   'level_number': 1,
                          'name': 'Framework Fundamentals',
                          'description': 'Workspaces, modules, scanning, '
                                         'validation, and first sessions'},
                      {   'level_number': 2,
                          'name': 'Exploitation and Post-Exploitation',
                          'description': 'Meterpreter, database access, '
                                         'pivoting, persistence, and reporting'}]},
    {   'name': 'Non-Terrestrial Systems Security',
        'slug': 'ntn',
        'description': 'Space, air, and non-terrestrial network attack '
                       'surface: bus telemetry, ground segment, TT&C, and '
                       'satellite access, using simulated systems only.',
        'icon': 'network',
        'color': '#0EA5E9',
        'sort_order': 14,
        'levels': [   {   'level_number': 1,
                          'name': 'Bus Telemetry and Command Trust',
                          'description': 'Read housekeeping telemetry, '
                                         'separate fault from control failure, '
                                         'and test command authentication'},
                      {   'level_number': 2,
                          'name': 'TT&C and Ground Segment',
                          'description': 'Command replay, nonce windows, and '
                                         'ground-segment authorisation'},
                      {   'level_number': 3,
                          'name': 'NTN Access and Data Boundaries',
                          'description': 'Satellite-5G handover trust and '
                                         'payload/housekeeping data boundaries'},
                      {   'level_number': 4,
                          'name': 'Mission Resilience and Supply Chain',
                          'description': 'Incident response, FDIR '
                                         'expectations, and constellation '
                                         'update/key custody'}]},
    {   'name': 'Defensive Detection Engineering',
        'slug': 'detection',
        'description': 'Detection engineering with synthetic Windows, Sysmon, Zeek, Suricata, '
                       'and OpenSearch telemetry: triage, rule authoring, hunting, and case notes.',
        'icon': 'forensics',
        'color': '#0D9488',
        'sort_order': 15,
        'levels': [   {   'level_number': 1,
                          'name': 'Event and Endpoint Telemetry',
                          'description': 'Windows Security event triage and Sysmon process trees'},
                      {   'level_number': 2,
                          'name': 'Detection Content and Network Evidence',
                          'description': 'Sigma rules, Zeek DNS evidence, and Suricata alert triage'},
                      {   'level_number': 3,
                          'name': 'Hunting and Capstone',
                          'description': 'KQL-style hunting and a multi-stage intrusion hunt'}]},
    {   'name': 'Vulnerability Management',
        'slug': 'vm',
        'description': 'Defensive exposure management: asset inventory, authenticated scanning, '
                       'risk prioritisation, patch validation, exceptions, and host hardening.',
        'icon': 'forensics',
        'color': '#CA8A04',
        'sort_order': 16,
        'levels': [   {   'level_number': 1,
                          'name': 'Asset Inventory and Exposure',
                          'description': 'Find shadow assets and exposed management interfaces'},
                      {   'level_number': 2,
                          'name': 'Authenticated Scanning',
                          'description': 'Compare authenticated and unauthenticated findings'},
                      {   'level_number': 3,
                          'name': 'Web and Host Scanning',
                          'description': 'Confirm findings across Nikto, ZAP, and manual requests'},
                      {   'level_number': 4,
                          'name': 'Risk Scoring and Prioritisation',
                          'description': 'Combine CVSS, KEV, exposure, and business context'},
                      {   'level_number': 5,
                          'name': 'Patch Validation',
                          'description': 'Apply a synthetic patch and verify service and regression state'},
                      {   'level_number': 6,
                          'name': 'Exceptions and Remediation',
                          'description': 'Time-boxed exceptions with owners and compensating controls'},
                      {   'level_number': 7,
                          'name': 'Host Hardening',
                          'description': 'Lynis-style audit evidence and SSH hardening'},
                      {   'level_number': 8,
                          'name': 'Vulnerability Management Capstone',
                          'description': 'Run an end-to-end exposure management cycle'}]},
    {   'name': 'Security Operations',
        'slug': 'soc',
        'description': 'SOC operations: telemetry inventory, network and endpoint detection, '
                       'alert triage, detection as code, host defence, and investigation capstone.',
        'icon': 'forensics',
        'color': '#2563EB',
        'sort_order': 17,
        'levels': [   {   'level_number': 1,
                          'name': 'Telemetry Foundations',
                          'description': 'Inventory sources, coverage gaps, and clock skew'},
                      {   'level_number': 2,
                          'name': 'Network Detection with Suricata',
                          'description': 'Write and tune a rule against a beacon and benign noise'},
                      {   'level_number': 3,
                          'name': 'Zeek Network Hunting',
                          'description': 'Join Zeek metadata to trace a DNS tunnel to exfiltration'},
                      {   'level_number': 4,
                          'name': 'Endpoint Detection with Wazuh',
                          'description': 'FIM, vulnerability matching, and rule tuning'},
                      {   'level_number': 5,
                          'name': 'Alert Triage and Case Management',
                          'description': 'Escalate correlated alerts with evidence and ownership'},
                      {   'level_number': 6,
                          'name': 'Detection as Code',
                          'description': 'Review gates, tests, and deployment of detection rules'},
                      {   'level_number': 7,
                          'name': 'Host Defense with Fail2Ban',
                          'description': 'Block brute force without locking out administrators'},
                      {   'level_number': 8,
                          'name': 'SOC Investigation Capstone',
                          'description': 'Run alert to case to detection update across sources'}]},
    {   'name': 'Platform Engineering',
        'slug': 'platform',
        'description': 'Build and operate secure delivery platforms: containers, Kubernetes, '
                       'CI/CD, infrastructure as code, configuration management, and service networking.',
        'icon': 'web',
        'color': '#7C3AED',
        'sort_order': 18,
        'levels': [   {   'level_number': 1,
                          'name': 'Docker and Container Security',
                          'description': 'Privileged containers, host mounts, and secrets'},
                      {   'level_number': 2,
                          'name': 'Kubernetes Hardening',
                          'description': 'Pod security, service accounts, and network policy'},
                      {   'level_number': 3,
                          'name': 'CI/CD Pipeline Security',
                          'description': 'Workflow permissions, pinned actions, and token exposure'},
                      {   'level_number': 4,
                          'name': 'Terraform and Infrastructure as Code',
                          'description': 'Public buckets and plaintext state secrets'},
                      {   'level_number': 5,
                          'name': 'Ansible Configuration Management',
                          'description': 'Secret logging, untrusted input, and SSH hardening'},
                      {   'level_number': 6,
                          'name': 'Cilium eBPF and Hubble',
                          'description': 'Network policy, identity, and flow observability'},
                      {   'level_number': 7,
                          'name': 'Calico Network Policy',
                          'description': 'Policy enforcement and eBPF dataplane comparison'},
                      {   'level_number': 8,
                          'name': 'Istio Service Mesh',
                          'description': 'mTLS, authorization policy, and traffic shifting'},
                      {   'level_number': 9,
                          'name': 'Platform Engineering Capstone',
                          'description': 'Secure delivery pipeline and platform review'}]},
    {   'name': 'Network Engineering and Infrastructure',
        'slug': 'neteng',
        'description': 'Network engineering operations: source of truth, monitoring, configuration '
                       'backup, segmentation, NAC, automation, virtual switching, and capstone.',
        'icon': 'network',
        'color': '#0891B2',
        'sort_order': 19,
        'levels': [   {   'level_number': 1,
                          'name': 'Network Source of Truth with NetBox',
                          'description': 'Model sites, devices, prefixes, and API automation'},
                      {   'level_number': 2,
                          'name': 'Monitoring with LibreNMS',
                          'description': 'SNMP polling, alerting, and device health'},
                      {   'level_number': 3,
                          'name': 'Configuration Backup with Oxidized',
                          'description': 'Backup diffs and configuration drift evidence'},
                      {   'level_number': 4,
                          'name': 'Firewall and Segmentation',
                          'description': 'OPNsense policy, NAT, VPN, and segmentation'},
                      {   'level_number': 5,
                          'name': 'NAC and Zero Trust with PacketFence',
                          'description': 'Device registration, onboarding, and access decisions'},
                      {   'level_number': 6,
                          'name': 'Identity Integration with OpenIAM',
                          'description': 'Connect identity lifecycle to network access review'},
                      {   'level_number': 7,
                          'name': 'Network Automation with NAPALM',
                          'description': 'Multi-vendor retrieval, validation, and change'},
                      {   'level_number': 8,
                          'name': 'Open vSwitch and Mininet',
                          'description': 'Virtual switching, VLANs, tunnels, and SDN labs'},
                      {   'level_number': 9,
                          'name': 'Network Engineering Capstone',
                          'description': 'Secure campus segmentation end-to-end'}]},
    {   'name': 'Cyber-Physical Security',
        'slug': 'cyber-physical',
        'description': 'Cyber-physical and embedded-system trust: GNSS/navigation inputs, ICS '
                       'safety interlocks, and space-link command replay, all with virtual targets.',
        'icon': 'network',
        'color': '#16A34A',
        'sort_order': 20,
        'levels': [   {   'level_number': 1,
                          'name': 'Navigation and GNSS Trust',
                          'description': 'GNSS input spoofing, geofence triggers, and sensor plausibility'},
                      {   'level_number': 2,
                          'name': 'ICS Safety and Interlocks',
                          'description': 'Modbus register maps, rogue writes, and safe trip sequences'},
                      {   'level_number': 3,
                          'name': 'Space-Link Command Integrity',
                          'description': 'CCSDS telemetry, replay, signing, and opcode allowlists'}]}]

# Additional levels not part of the main track definitions
# (e.g., midterm/assessment levels inserted at non-sequential positions)
EXTRA_LEVELS = [
    {
        "track_slug": "windows",
        "level_number": 10,
        "name": "Midterm Assessment",
        "description": "Midterm assessment labs covering network enumeration and penetration testing techniques from previous levels.",
    },
]


def seed_curriculum():
    """Seed tracks and levels into database (supports incremental updates)"""
    db = SessionLocal()
    
    try:
        from sqlalchemy import text
        
        tracks_created = 0
        tracks_updated = 0
        levels_created = 0
        levels_updated = 0
        
        for track_data in TRACKS:
            levels = track_data.get('levels', [])
            track_slug = track_data['slug']
            track_payload = {k: v for k, v in track_data.items() if k != 'levels'}
            
            # Check if track exists
            existing_track = db.execute(
                text("SELECT id FROM tracks WHERE slug = :slug"),
                {"slug": track_slug}
            ).fetchone()
            
            if existing_track:
                # Update existing track
                track_id = existing_track[0]
                db.execute(
                    text("""
                        UPDATE tracks SET
                            name = :name,
                            description = :description,
                            icon = :icon,
                            color = :color,
                            sort_order = :sort_order,
                            is_active = TRUE
                        WHERE slug = :slug
                    """),
                    {**track_payload, "slug": track_slug}
                )
                print(f"[ok] Updated track: {track_data['name']} (id={track_id})")
                tracks_updated += 1
            else:
                # Insert new track
                result = db.execute(
                    text("""
                        INSERT INTO tracks (name, slug, description, icon, color, sort_order, is_active)
                        VALUES (:name, :slug, :description, :icon, :color, :sort_order, TRUE)
                        RETURNING id
                    """),
                    {**track_payload, "slug": track_slug}
                )
                track_id = result.fetchone()[0]
                print(f"[ok] Created track: {track_data['name']} (id={track_id})")
                tracks_created += 1
            
            # Process levels for this track
            for level_data in levels:
                # Check if level exists
                existing_level = db.execute(
                    text("""
                        SELECT id FROM levels 
                        WHERE track_id = :track_id AND level_number = :level_number
                    """),
                    {
                        "track_id": track_id,
                        "level_number": level_data["level_number"]
                    }
                ).fetchone()
                
                if existing_level:
                    # Update existing level
                    db.execute(
                        text("""
                            UPDATE levels SET
                                name = :name,
                                description = :description,
                                sort_order = :sort_order
                            WHERE track_id = :track_id AND level_number = :level_number
                        """),
                        {
                            "track_id": track_id,
                            "level_number": level_data["level_number"],
                            "name": level_data["name"],
                            "description": level_data["description"],
                            "sort_order": level_data["level_number"]
                        }
                    )
                    print(f"  [ok] Updated level {level_data['level_number']}: {level_data['name']}")
                    levels_updated += 1
                else:
                    # Insert new level
                    db.execute(
                        text("""
                            INSERT INTO levels (track_id, level_number, name, description, sort_order)
                            VALUES (:track_id, :level_number, :name, :description, :sort_order)
                        """),
                        {
                            "track_id": track_id,
                            "level_number": level_data["level_number"],
                            "name": level_data["name"],
                            "description": level_data["description"],
                            "sort_order": level_data["level_number"]
                        }
                    )
                    print(f"  [ok] Created level {level_data['level_number']}: {level_data['name']}")
                    levels_created += 1
        
        # Process extra levels (e.g., midterm assessments at non-sequential positions)
        for extra in EXTRA_LEVELS:
            track_id = db.execute(
                text("SELECT id FROM tracks WHERE slug = :slug"),
                {"slug": extra["track_slug"]}
            ).fetchone()
            if not track_id:
                print(f"  [warn] Skipping extra level: track '{extra['track_slug']}' not found")
                continue
            track_id = track_id[0]

            existing = db.execute(
                text("SELECT id FROM levels WHERE track_id = :tid AND level_number = :ln"),
                {"tid": track_id, "ln": extra["level_number"]}
            ).fetchone()

            if existing:
                db.execute(
                    text("UPDATE levels SET name = :name, description = :desc, sort_order = :so WHERE id = :id"),
                    {"name": extra["name"], "desc": extra["description"], "so": 0, "id": existing[0]}
                )
                print(f"  [ok] Updated extra level {extra['track_slug']}/{extra['level_number']}: {extra['name']}")
                levels_updated += 1
            else:
                db.execute(
                    text("INSERT INTO levels (track_id, level_number, name, description, sort_order) VALUES (:tid, :ln, :name, :desc, :so)"),
                    {"tid": track_id, "ln": extra["level_number"], "name": extra["name"], "desc": extra["description"], "so": 0}
                )
                print(f"  [ok] Created extra level {extra['track_slug']}/{extra['level_number']}: {extra['name']}")
                levels_created += 1

        db.commit()
        print("\n[ok] Curriculum seeding complete!")
        print(f"  Tracks: {tracks_created} created, {tracks_updated} updated")
        print(f"  Levels: {levels_created} created, {levels_updated} updated")
        
    except Exception as e:
        db.rollback()
        print(f"[fail] Error seeding curriculum: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_curriculum()
