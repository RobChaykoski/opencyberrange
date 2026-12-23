#!/usr/bin/env python3
"""Trailline - Host Evasion and Credential Theft Telemetry Triage.

A deliberately static, dependency-free practice target that serves a bundle of
synthetic host telemetry inspired by a real intrusion: renamed tools, Defender
exclusions, PowerShell run-command wrappers, LSASS and registry hives dumps,
NTDS IFM copies, admin-share mounts, WinRM, SYSVOL cpassword searches, and a
staged loot manifest.

Every line is fictional training data. No real endpoint, tool, or credential is
present, and nothing is executed in this container.
"""

from __future__ import annotations

import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
FLAG = os.environ.get("FLAG", "OCR{host_evasion_flag_not_set}")

SYSMON = [
    {"EventID": 1, "UtcTime": "2026-12-06 19:39:29", "Computer": "web01", "Image": "C:\\Windows\\System32\\cmd.exe", "ParentImage": "C:\\Windows\\System32\\inetsrv\\w3wp.exe", "CommandLine": "\"cmd.exe\" /c whoami && hostname && systeminfo | findstr /B /C:\"Domain\""},
    {"EventID": 11, "UtcTime": "2026-12-06 19:41:02", "Computer": "web01", "Image": "C:\\Windows\\System32\\certutil.exe", "TargetFilename": "C:\\Windows\\Temp\\pp.jpg"},
    {"EventID": 1, "UtcTime": "2026-12-06 19:41:42", "Computer": "web01", "Image": "C:\\Windows\\Temp\\mk2.exe", "ParentImage": "C:\\Windows\\System32\\cmd.exe", "CommandLine": "\"C:\\Windows\\Temp\\mk2.exe\" -c \"cmd /c whoami > out.txt\""},
    {"EventID": 1, "UtcTime": "2026-12-06 19:46:21", "Computer": "web01", "Image": "C:\\Windows\\System32\\rundll32.exe", "ParentImage": "C:\\Windows\\System32\\cmd.exe", "CommandLine": "rundll32.exe C:\\Windows\\System32\\comsvcs.dll MiniDump 636 C:\\Temp\\l.dmp full"},
    {"EventID": 1, "UtcTime": "2026-12-06 20:25:01", "Computer": "dc01", "Image": "C:\\Windows\\System32\\reg.exe", "ParentImage": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe", "CommandLine": "reg.exe save hklm\\sam C:\\Temp\\artx\\SAM /y"},
    {"EventID": 1, "UtcTime": "2026-12-06 20:25:07", "Computer": "dc01", "Image": "C:\\Windows\\System32\\ntdsutil.exe", "ParentImage": "powershell.exe", "CommandLine": "ntdsutil.exe \"ac i ntds\" ifm \"create full C:\\Temp\\artx\\ifm\" q q"},
    {"EventID": 1, "UtcTime": "2026-12-06 20:25:09", "Computer": "dc01", "Image": "C:\\Windows\\System32\\comsvcs.dll", "ParentImage": "rundll32.exe", "CommandLine": "rundll32.exe C:\\Windows\\System32\\comsvcs.dll MiniDump 812 C:\\Temp\\artx\\lsass.dmp full"},
    {"EventID": 1, "UtcTime": "2026-12-06 21:09:08", "Computer": "ca01", "Image": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe", "ParentImage": "C:\\Windows\\System32\\cmd.exe", "CommandLine": "\"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe\" -NoProfile -ExecutionPolicy Bypass -File C:\\Temp\\job.ps1"},
    {"EventID": 1, "UtcTime": "2026-12-06 21:10:12", "Computer": "ws02", "Image": "C:\\Windows\\System32\\cmd.exe", "CommandLine": "cmd /c Add-MpPreference -ExclusionPath 'C:\\Temp'"},
    {"EventID": 1, "UtcTime": "2026-12-06 21:54:01", "Computer": "web01", "Image": "C:\\Windows\\System32\\net.exe", "CommandLine": "net use \\\\dc01\\C$ /user:MIZAN\\svc_settle SyntheticPass123!"},
    {"EventID": 1, "UtcTime": "2026-12-06 23:25:10", "Computer": "ws04", "Image": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe", "CommandLine": "powershell.exe -NoProfile -Command \"Select-String -Path C:\\SYSVOL\\*.xml -Pattern 'cpassword' -SimpleMatch\""},
    {"EventID": 1, "UtcTime": "2026-12-06 23:26:42", "Computer": "web01", "Image": "C:\\Windows\\System32\\winrs.exe", "CommandLine": "winrs -r:dc01 -u:corp\\svc_settle -p:SyntheticPass123! whoami"},
    {"EventID": 1, "UtcTime": "2026-12-06 23:55:41", "Computer": "fs01", "Image": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe", "CommandLine": "powershell.exe -NoProfile -Command \"Compress-Archive -Path C:\\Temp\\i267\\loot\\* -DestinationPath C:\\Temp\\i267\\loot.zip\""},
    {"EventID": 11, "UtcTime": "2026-12-06 22:07:30", "Computer": "ws02", "Image": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe", "TargetFilename": "C:\\Temp\\loot\\ws02\\mimi\\lsass.dmp"},
]

DEFENDER = [
    {"EventID": 5007, "UtcTime": "2026-12-06 22:05:43", "Computer": "ws02", "Operation": "Add-MpPreference -ExclusionPath 'C:\\Temp'", "Process": "powershell.exe"},
    {"EventID": 5007, "UtcTime": "2026-12-06 22:09:18", "Computer": "ws02", "Operation": "Add-MpPreference -ExclusionProcess 'C:\\Temp\\mk2.exe'", "Process": "powershell.exe"},
    {"EventID": 1116, "UtcTime": "2026-12-06 22:14:03", "Computer": "ws03", "Threat": "HackTool:Win32/Mimikatz", "Action": "Detected but allowed by exclusion", "Process": "C:\\Temp\\mk2.exe"},
    {"EventID": 1117, "UtcTime": "2026-12-06 22:14:04", "Computer": "ws03", "Threat": "HackTool:Win32/Mimikatz", "Action": "Allowed", "Process": "C:\\Temp\\mk2.exe"},
]

POWERSHELL = [
    {"EventID": 4104, "UtcTime": "2026-12-06 20:53:54", "Computer": "dc01", "ScriptBlockText": "C:\\Temp\\job.ps1 - downloads Certify.exe, Rubeus.exe, mk.exe from web01 and requests a certificate for adm.r.cruz"},
    {"EventID": 4104, "UtcTime": "2026-12-06 21:09:08", "Computer": "ca01", "ScriptBlockText": "[IO.File]::WriteAllBytes('C:\\Temp\\job.ps1',$b); powershell -NoProfile -ExecutionPolicy Bypass -File C:\\Temp\\job.ps1"},
    {"EventID": 4104, "UtcTime": "2026-12-06 23:08:46", "Computer": "ca01", "ScriptBlockText": "Select-String -Pattern 'cpassword' -SimpleMatch; Get-ADObject -Filter {Name -like '*AZUREAD*'} -Properties *"},
    {"EventID": 4104, "UtcTime": "2026-12-06 23:22:40", "Computer": "web01", "ScriptBlockText": "Get-Content C:\\CorpData\\IT\\Runbooks\\k8s\\admin.kubeconfig -Raw; Copy-Item 'C:\\CorpData\\Backups\\k8s\\mizan-core-etcd-2026-12-04.db' \"$L\\etcd.db\" -Force"},
    {"EventID": 4104, "UtcTime": "2026-12-06 23:24:02", "Computer": "fs01", "ScriptBlockText": "Add-MpPreference -ExclusionPath 'C:\\Temp'; Add-MpPreference -ExclusionProcess 'C:\\Temp\\mk2.exe'"},
]

SECURITY = [
    {"EventID": 4688, "UtcTime": "2026-12-06 20:25:01", "Computer": "dc01", "NewProcessName": "C:\\Windows\\System32\\ntdsutil.exe", "CreatorProcessName": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe", "User": "SYSTEM"},
    {"EventID": 4769, "UtcTime": "2026-12-06 20:32:10", "Computer": "dc01", "ServiceName": "svc_backup", "AccountName": "svc_settle", "TicketOptions": "0x40810000"},
    {"EventID": 4769, "UtcTime": "2026-12-06 20:32:11", "Computer": "dc01", "ServiceName": "svc_sql", "AccountName": "svc_settle", "TicketOptions": "0x40810000"},
    {"EventID": 4662, "UtcTime": "2026-12-06 21:04:03", "Computer": "dc01", "ObjectType": "domainDNS", "Properties": "DS-Replication-Get-Changes-All", "AccountName": "ca01$"},
    {"EventID": 4624, "UtcTime": "2026-12-06 23:26:43", "Computer": "dc01", "LogonType": 3, "AccountName": "svc_settle", "WorkstationName": "web01"},
    {"EventID": 4624, "UtcTime": "2026-12-07 00:00:17", "Computer": "dc01", "LogonType": 3, "AccountName": "adm.r.cruz", "WorkstationName": "web01", "AuthenticationPackage": "Kerberos"},
    {"EventID": 4662, "UtcTime": "2026-12-07 00:00:31", "Computer": "dc01", "ObjectType": "domainDNS", "Properties": "DS-Replication-Get-Changes", "AccountName": "ca01$"},
]

LOOT_MANIFEST = f"""\
# ARTEX exfil manifest - training simulation
host=web01 collected=2026-12-06T20:16:24Z
staging=C:\\Temp\\artex_stage
files=kyc.zip,exports.zip,portal_site.zip,probe.txt,manifest.sha256
loot_dir=C:\\Temp\\loot\\ws02
hive=NTUSER.DAT
note=assessment token recovered from the staged manifest
assessment_token={FLAG}
""".splitlines()

HOME = """<!doctype html><html lang='en'><head><meta charset='utf-8'><title>SOC telemetry</title></head><body>
<h1>Trailline SOC - host telemetry bundle (training)</h1>
<p>Review the synthetic evidence collected from web01, dc01, ca01, fs01, and the workstations.</p>
<ul>
<li><a href='/events/sysmon'>Sysmon events</a></li>
<li><a href='/events/defender'>Defender operational events</a></li>
<li><a href='/events/powershell'>PowerShell 4104 script blocks</a></li>
<li><a href='/events/security'>Windows Security events</a></li>
<li><a href='/evidence/loot-manifest'>Recovered loot manifest</a></li>
</ul></body></html>"""

ENDPOINTS = {
    "/events/sysmon": SYSMON,
    "/events/defender": DEFENDER,
    "/events/powershell": POWERSHELL,
    "/events/security": SECURITY,
}


class Handler(BaseHTTPRequestHandler):
    server_version = "SocTelemetry/1.0"

    def log_message(self, format, *args):  # noqa: A002
        return

    def _send(self, status: int, body: str, content_type: str = "text/plain; charset=utf-8") -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path == "/health":
            self._send(200, "ok")
            return
        if path in ("/", "/index.html"):
            self._send(200, HOME, "text/html; charset=utf-8")
            return
        if path in ENDPOINTS:
            import json

            lines = [json.dumps(event, sort_keys=True) for event in ENDPOINTS[path]]
            self._send(200, "\n".join(lines) + "\n")
            return
        if path == "/evidence/loot-manifest":
            self._send(200, "\n".join(LOOT_MANIFEST) + "\n")
            return
        self._send(404, "not found\n")


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
