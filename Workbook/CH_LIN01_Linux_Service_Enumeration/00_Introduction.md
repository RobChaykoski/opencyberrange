# LIN01: Linux Service Enumeration

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `LIN01` — Linux Service Enumeration
    **Prerequisites:** `WIN01` — Enumeration
    **Recommended next:** `LIN01B` — Network Discovery
<!-- END GENERATED CHAPTER POSITION -->

## Why Linux Enumeration Comes First

Every penetration test begins with a question: what is running on the target? Before you can exploit a vulnerability, bypass authentication, or escalate privileges, you need to know which services are listening and what software is behind them. Linux servers power the majority of internet-facing infrastructure; web servers, file transfer services, remote administration tools, and databases all run on Linux. Learning to enumerate these services is the foundation of every assessment that follows.

Service enumeration is not a single step. A basic port scan tells you a door exists. Version detection tells you what is behind the door. Script-based enumeration and direct interaction reveal details that surface-level scans miss entirely. Across six labs, you will build from a single-port scan to full service analysis, learning why each layer of depth matters.

In a real engagement, incomplete enumeration leads to missed vulnerabilities. A server running an outdated FTP daemon on a non-standard port will not appear in a default scan. A custom banner containing credentials will not show up in version detection output. The progression in this chapter ensures you never stop at the surface.

> **Prerequisite note:** The curriculum map lists `WIN01` — Enumeration as the
> prerequisite. Learners who completed `BEG02` and demonstrated bounded Nmap
> service observation have an equivalent foundation for this chapter; an
> instructor may accept that demonstrated competency in place of `WIN01`.

## What You Will Learn

The six labs in this chapter progress from simple to thorough:

- **Detect** a single SSH service using targeted port scanning
- **Discover** multiple services running on the same host
- **Interact** directly with services to extract information that scanners miss
- **Scan** the full port range to find services hidden on non-standard ports
- **Enumerate** service details using Nmap Scripting Engine (NSE) scripts
- **Identify** vulnerable software versions and research known exploits

By the end of this chapter, you will have a repeatable methodology for enumerating any Linux host; from the first SYN packet to a vulnerability report.

## What Are Linux Services?

A service is a program that listens on a network port, waiting for connections. Each service speaks a specific protocol and serves a specific purpose. When a client connects to the correct port, the service responds according to its protocol; an HTTP server returns web pages, an SSH server initiates an encrypted session, and an FTP server begins a file transfer negotiation.

The table below lists the services you will encounter most often during Linux assessments.

| Port | Protocol | Service   | Purpose                          |
|------|----------|-----------|----------------------------------|
| 21   | TCP      | FTP       | File Transfer Protocol           |
| 22   | TCP      | SSH       | Secure Shell remote access       |
| 80   | TCP      | HTTP      | Web server (unencrypted)         |
| 443  | TCP      | HTTPS     | Web server (encrypted)           |
| 3306 | TCP      | MySQL     | Database server                  |
| 139  | TCP      | NetBIOS   | Legacy file/printer sharing      |
| 445  | TCP      | SMB       | Server Message Block file shares |
| 8080 | TCP      | HTTP-Alt  | Alternate web server / proxy     |

These port assignments are defaults defined by the Internet Assigned Numbers Authority (IANA). Administrators can; and often do; move services to non-standard ports. Your enumeration must account for that possibility, which is why Exercise L1.4 teaches full-range scanning.

## What Is Nmap?

Nmap (Network Mapper) is an open-source tool for network discovery and security auditing. If you completed the Windows track, you already used Nmap to scan Windows services. The same tool works against Linux targets; the commands are identical, but the services you discover will differ. Linux hosts typically expose SSH instead of Remote Desktop Protocol (RDP), Apache or Nginx instead of Internet Information Services (IIS), and vsftpd instead of Windows FTP.

Nmap runs on Linux, Windows, and macOS. Throughout this chapter, run Nmap from
the terminal in the RangeBox Kali desktop (or the instructor-approved Linux
environment for your lab); the syntax is the same on any platform. Beyond port
scanning, Nmap includes the Nmap Scripting Engine (NSE); a library of scripts
that perform targeted enumeration tasks like retrieving SSH host keys or listing
supported authentication methods. You will use NSE in Exercise L1.5.

Nmap is pre-installed on Kali Linux. You can verify your installation at any time:

```bash
nmap --version
```

## The Nmap Commands You Will Use

Each lab builds on the previous one, adding a new Nmap capability:

```mermaid
graph LR
    A[L1.1 Targeted Scan]
    B[L1.2 Multi-Port]
    C[L1.3 Direct Connect]
    D[L1.4 Full Range]
    E[L1.5 NSE Scripts]
    F[L1.6 Vuln Research]
    A --> B --> C --> D --> E --> F
```

| Lab  | Core Command               | What It Adds                     |
|------|----------------------------|----------------------------------|
| L1.1 | `nmap -p 22 -sV`          | Single-port version detection    |
| L1.2 | `nmap -sV`                | Default top-port scanning        |
| L1.3 | `ftp <target>`            | Direct service interaction       |
| L1.4 | `nmap -p-`               | Full 65535-port range scan       |
| L1.5 | `nmap --script`           | NSE script enumeration           |
| L1.6 | `nmap -sV` + searchsploit | Version-to-vulnerability lookup  |

Notice the progression: each exercise asks a deeper question about the same types of services. By the final lab, you will chain version detection with vulnerability research to produce actionable findings.

## Access Model: RangeBox First

Use the browser-delivered **RangeBox** desktop for every exercise in this
chapter. RangeBox is already connected to the exercise network and runs the
Kali tooling; learners do not need to understand Docker networking, VPN routing,
or container orchestration to complete these activities.

Direct VPN access to isolated lab networks is an **optional advanced method** for
experienced, explicitly authorized learners. Use it only when your instructor
approves it. Choosing RangeBox does not reduce what you can learn: you still run
Nmap, inspect SSH banners, interact with FTP and HTTP services, and perform the
authorized full-port enumeration in L1.4.

VPN-free access does not mean unrestricted access. Only the assigned exercise
target and authorized ports are in scope; target isolation, outbound
connectivity, session expiration, cleanup, and learner separation are enforced
by the platform.

## Authorization and Scanning Boundaries

These exercises use more active enumeration than the beginner chapter. Before
each scan, establish and record:

- the **assigned target** from the exercise panel and your Target Card — never
  scan a subnet, another learner's target, or a public address;
- the **permitted destination ports**: port 22 in L1.1, the default top-1000 TCP
  set in L1.2, and the full port range only where L1.4 explicitly authorizes it;
- the **permitted technique**: version detection (`-sV`) as specified, with NSE
  scripts (`--script`) only where L1.5 authorizes them; do not add `-A`, OS
  detection, or extra options on your own;
- any **timing or rate restrictions** stated in the exercise panel or by your
  instructor;
- the **stop conditions**: target mismatch, unexpected scope, a request to reach
  another host, or uncertainty about whether an action is authorized.

If the exercise panel and workbook disagree unexpectedly, stop and ask before
scanning. Only the target and scope assigned to the current exercise are
authorized.

## Before You Start

Confirm the following before launching your first exercise:

- [ ] You can reach the assigned lab target from the RangeBox Kali desktop (or
      the instructor-approved environment; use VPN only if your instructor
      directs it)
- [ ] Terminal open and ready for commands
- [ ] Nmap installed and accessible (type `nmap --version` to confirm)
- [ ] FTP client available (type `ftp --help` to confirm)
- [ ] Netcat installed (type `nc -h` to confirm)
- [ ] Web browser available for HTTP interaction
- [ ] Notebook or text editor ready for recording findings
- [ ] Access to the OCR platform at the provided URL

Each lab takes approximately 15 to 30 minutes. Work through them in order; later exercises assume familiarity with the tools and techniques from earlier ones.
