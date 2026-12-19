# Exercise 1.5: Comprehensive Enumeration

## Before You Begin

Over the past four labs, you built up individual scanning capabilities one at a time: basic port scanning, full-range discovery, version detection, and OS fingerprinting. Each lab added one layer. Exercise 1.5 combines everything into a single aggressive scan; the way experienced penetration testers actually work. Your RangeBox desktop must be running and your terminal open (direct VPN access is optional for advanced, explicitly authorized learners). You need root privileges (`sudo`) because the scan includes OS fingerprinting.

## Scenario

You are wrapping up the reconnaissance phase of the FinanceCorp engagement. James Mitchell has reviewed the individual scan results from your earlier work and now needs a single report that combines port scanning, version detection, OS fingerprinting, and script-based enumeration into one deliverable. Rather than running four separate scans and stitching the results together, you will run one aggressive scan that does all four, then extend its port coverage. Your task is to identify every service, confirm its version, fingerprint the operating system, and document the complete picture.

## Your Objectives

- Perform a full enumeration scan that combines multiple techniques in a single pass
- Identify all Windows services running on the target (SMB, RDP, LDAP, NetBIOS)
- Interpret NSE script results alongside version and OS data
- Apply a complete enumeration workflow from start to finish
- Retrieve and submit the flag

---

## Background: Combining Everything Into One Pass

In the previous labs, you ran separate commands for each enumeration task: `nmap` for port discovery, `-sV` for version detection, and `-O` for OS fingerprinting. That approach works, but it is inefficient. Each scan opens its own connections, sends its own probes, and processes the target independently. Running three or four scans against the same target means three or four rounds of packet exchange, three or four waits for results, and three or four chances for network conditions to change between scans.

In practice, penetration testers combine these techniques into a single pass using the `-A` flag. The `-A` flag tells Nmap to enable **aggressive scanning**, which aggregates four capabilities into one command:

- **`-sV`**: version detection (probe each port for software and version strings)
- **`-O`**: OS fingerprinting (analyze TCP/IP stack behavior to identify the operating system)
- **`-sC`**: default NSE scripts (run a curated set of Nmap Scripting Engine scripts against detected services)
- **`--traceroute`**: trace the network path to the target

The **Nmap Scripting Engine (NSE)** deserves special attention. NSE is a framework built into Nmap that runs Lua scripts against discovered services. The "default" script category includes dozens of scripts that automate common enumeration tasks; for example, `smb-os-discovery` queries an SMB service for its claimed operating system and domain membership, and `smb-security-mode` checks whether SMB signing is enabled. These scripts extract information that basic scanning and version detection cannot reach.

The trade-off is straightforward: combining the techniques is more thorough, but it is also **slower and noisier**. It sends more packets, triggers more log entries on the target, and takes longer to complete. In a real engagement, you weigh thoroughness against stealth. For this exercise, thoroughness is the priority.

```mermaid
graph TD
    A["nmap -A"] --> B["-sV<br/>Version Detection"]
    A --> C["-O<br/>OS Fingerprinting"]
    A --> D["-sC<br/>Default NSE Scripts"]
    A --> E["--traceroute<br/>Network Path"]
    B --> F["Combined<br/>Results"]
    C --> F
    D --> F
    E --> F

    style A fill:#4a90d9,color:#fff
    style B fill:#6aaa64,color:#fff
    style C fill:#6aaa64,color:#fff
    style D fill:#6aaa64,color:#fff
    style E fill:#6aaa64,color:#fff
    style F fill:#d9a34a,color:#fff
```

## Tool Primer: `nmap -A`

!!! kali "Run the aggressive shorthand scan"
    `-A` is the shorthand. It enables four techniques in one command:

    ```bash
    sudo nmap -A <target_ip>
    ```

    Aggressive is not the same as exhaustive. `-A` scans Nmap's default **1,000
    TCP ports**, not all 65,535. Prefixing `-p-` is what makes a scan
    full-range — the distinction Exercise 1.2 was built around.

!!! kali "Run the explicit-flags equivalent"
    The same four techniques, written out, with an explicit port selection:

    ```bash
    sudo nmap -sV -O -sC --traceroute -p- <target_ip>
    ```

    `-A` is exactly `-sV -O -sC --traceroute`. The only difference here is the
    port selection. Writing the flags out is useful when you want to change one
    technique without losing the others, or when an assessment scope does not
    permit a full-range scan.

**Key flags:**

| Flag | Purpose |
|------|---------|
| `-A` | Aggressive scan; enables `-sV`, `-O`, `-sC`, and `--traceroute` together |
| `-sC` | Runs the default category of NSE scripts against each detected service |
| `--traceroute` | Maps the network path (hops) between your machine and the target |
| `-T4` | Timing template; faster than default (`-T3`) but still reliable on most networks |
| `-p-` | Scan all 65,535 TCP ports; **not** part of `-A` |

**Reading the output:**

A combined scan produces significantly more output than any individual scan. The results contain four distinct categories:

```
Starting Nmap 7.94 ( https://nmap.org )
Nmap scan report for 10.100.13.10
Host is up (0.0031s latency).
Not shown: 996 closed tcp ports (reset)

PORT     STATE SERVICE       VERSION
139/tcp  open  netbios-ssn   Samba smbd 4.6.2
389/tcp  open  ldap          OpenLDAP 2.4.X
445/tcp  open  netbios-ssn   Samba smbd 4.6.2
3389/tcp open  ms-wbt-server xrdp

Host script results:
| smb-os-discovery:
|   OS: Windows Server 2019 DC - Comprehensive Enum Complete: OCR{...}
|   Computer name: WIN-DC01
|   NetBIOS computer name: WIN-DC01
|   Workgroup: FINANCECORP
|_  System time: 2026-12-13T14:22:07+00:00
| smb-security-mode:
|   account_used: guest
|   message_signing: disabled

OS details: Linux 5.4 - 5.15
```

Version strings and OS guesses vary between runs, so do not expect this text
verbatim. The structure is what matters: the port and version table, the script
results (prefixed with `|`), and the OS details block.

!!! warning "Read the disagreement, not just the labels"
    In this lab the target is Ubuntu running Samba, xrdp, and OpenLDAP to
    emulate a Windows domain controller. The SMB service **claims** to be
    "Windows Server 2019 DC" — that string is the server comment, and it is
    where the flag lives — while `-O` fingerprints the actual TCP/IP stack as
    Linux.

    That disagreement is the lesson from Exercise 1.4. `smb-os-discovery` reports
    what the application says about itself; `-O` reports what the packet
    behaviour implies. Neither one proves the underlying platform, and a banner
    is not a fingerprint.

Notice the four categories: the **port and version table** at the top, the **script results** section in the middle (prefixed with `|`), the **OS details** block, and the **traceroute** at the bottom. Each section corresponds to one of the four techniques that `-A` combines.

---

## Walkthrough

### Step 1: Launch the Exercise

Open the platform in your browser and start the exercise environment.

- Navigate to **Exercises** and locate the **Comprehensive Enumeration** lab
- Click **Launch** and wait for the status to change to **Running**
- Note the **target IP** displayed in the Active Lab View

### Step 2: Run the Aggressive Scan

!!! kali "Run the aggressive scan over the default port set"
    Run `-A` on its own first. It scans Nmap's default 1,000 TCP ports:

    ```bash
    sudo nmap -A <target_ip>
    ```

    Replace `<target_ip>` with the IP shown in the Active Lab View. The scan takes noticeably longer than anything you have run in previous labs; expect it to take 30 seconds to a minute or more. Nmap is performing port discovery, version probing, OS fingerprinting, script execution, and traceroute in sequence.

!!! kali "Run the same techniques over the full TCP range"
    Now add an explicit port selection. This is the same four techniques, applied
    to every TCP port — and it is the only version of this command that justifies
    the word *full*:

    ```bash
    sudo nmap -A -p- <target_ip>
    ```

    Compare the port count with the first run. If the second scan reports the
    same four services and nothing else, say so in your notes: in this lab, the
    default set already covered everything. Do not assume that will hold on
    another target.

Both approaches produce the same categories of results. Only the port selection
differs, and a `-p-` scan is much slower and noisier.

### Step 3: Interpret the Port Table

Examine the port table in your output. You should see four services:

- **Port 139 (netbios-ssn)**: NetBIOS Session Service, the older Windows networking protocol used for name resolution and session management. It usually runs alongside SMB. Its presence is consistent with a Windows-style host, but Samba serves it too.

- **Port 389 (ldap)**: Lightweight Directory Access Protocol, the protocol a directory service uses to store and retrieve users, groups, computers, and organizational structure. Open LDAP is consistent with a **domain controller** role, though the role has to be confirmed rather than assumed.

- **Port 445 (microsoft-ds)**: Server Message Block (SMB), the primary Windows file-sharing and inter-process communication protocol. On a domain controller, SMB handles SYSVOL replication, Group Policy distribution, and file shares. You have seen this port in every previous exercise; now you are seeing it in context alongside the other services.

- **Port 3389 (ms-wbt-server)**: Remote Desktop Protocol (RDP), which allows graphical remote access to the machine. Administrators use RDP to manage servers remotely. An open RDP port means someone can attempt to log in with a graphical desktop session if they have valid credentials.

Together, these four ports describe a host **behaving like a Windows domain controller** with remote administration enabled. Notice what that sentence does and does not claim. The services are consistent with the role; the port table alone does not establish the operating system, and this lab's target is deliberately not what its banner says.

### Step 4: Review the Script Results

Below the port table, look for the **Host script results** section. The NSE default scripts have queried the target's services and extracted additional information that port scanning and version detection alone could not provide.

- **smb-os-discovery**: The script queried the SMB service directly and retrieved the server's claimed operating system, computer name, domain name, and fully qualified domain name (FQDN). Those details come from the SMB protocol itself, not from TCP/IP fingerprinting. It may report details that `-O` does not, such as the Active Directory domain name.

- **smb-security-mode**: This script checked whether SMB message signing is enabled or required. Message signing prevents man-in-the-middle attacks on SMB traffic. If signing is not required, that is a finding worth noting in a penetration test report.

- **LDAP scripts**: Depending on the target configuration, LDAP scripts may reveal directory entries, naming contexts, or domain information. Any data returned here adds to your understanding of the Active Directory environment.

Review each script result and note what it tells you that the port table and version strings did not.

### Step 5: Find the Flag

!!! kali "List SMB shares and read the server comment"
    The flag is embedded in the SMB server string. Use `smbclient` to list shares and read the server comment:

    ```bash
    smbclient -L //<target_ip> -N
    ```

    The `-L` flag lists available shares and `-N` connects without a password (null session). Look at the server comment line in the output; the server string contains the flag in `OCR{<flag_here>}` format.

Copy the flag and paste it into the **Submit Flag** form on the platform and click **Submit**.

---

### Record Your Findings

> Paste the full output of your scan below.
>
> **My scan output:**
>
> ```
> (paste your output here)
> ```

---

> Record the services you discovered in the table below.
>
> **Services discovered:**
>
> | Port | Service | Version | Notes |
> |------|---------|---------|-------|
> | 139  |         |         |       |
> | 389  |         |         |       |
> | 445  |         |         |       |
> | 3389 |         |         |       |

---

> Record the OS detection results.
>
> **OS detection:**
>
> | Field | Your Finding |
> |-------|-------------|
> | OS detected | |
> | Confidence % | |
> | CPE string | |
> | Network distance | |

---

> Summarize the most important findings from the NSE script results.
>
> **Script results summary:**
>
> | Script Name | Key Finding |
> |-------------|-------------|
> | smb-os-discovery | |
> | smb-security-mode | |
> | Other scripts | |

---

> **Flag found:**
>
> ```
> (paste your flag here)
> ```

---

## Analysis Questions

Take a moment to think through these questions. Write your answers in the spaces provided.

**1. What is the advantage of `-A` over running `-sV`, `-O`, and `-sC` as separate commands?**

??? note "Reveal Answer"

    Running `-A` performs all four techniques in a single pass. It saves time because Nmap establishes connections and exchanges packets once instead of repeating the process for each technique, and the results are consistent because every observation comes from the same scan at the same moment. It is a common starting point on an authorized engagement, but it is not universal: `-A` runs NSE scripts and OS probes that can be intrusive, it stays on the default port set unless you add `-p-`, and a scoped assessment may forbid both.

**2. The script results show smb-os-discovery output. How does script-based detection compare to `-O` fingerprinting?**

??? note "Reveal Answer"

    They work in fundamentally different ways. The `-O` flag fingerprints the OS by analyzing low-level TCP/IP stack behavior; packet TTL values, window sizes, and options ordering. It infers the OS from how the network stack behaves. The smb-os-discovery script takes a direct approach: it queries the SMB service and asks what OS the server claims to be running. Scripts get their answer from the application layer (what the service reports about itself), while `-O` gets its answer from the transport layer (how the TCP/IP stack behaves). The two methods may return different results; for example, a Linux host running Samba may report "Windows" via SMB while `-O` fingerprints it as Linux.

**3. You see LDAP (port 389) open. What does this suggest about the server's role in the network?**

??? note "Reveal Answer"

    LDAP means a directory service is exposed. In this lab it is OpenLDAP, and in a Windows network the same port would usually mean Active Directory. Either way, a directory that stores accounts, groups, and policy is one of the highest-value targets on the network; compromising it typically means compromising the whole domain. Record it as a finding and state how you confirmed the role. "LDAP is open" supports "directory service present"; it does not by itself prove "Active Directory domain controller", and it certainly does not prove the host is Windows.

**4. As a defender, what single change would most reduce the information an attacker gathers from this scan?**

??? note "Reveal Answer"

    Implementing a host-based firewall that restricts which ports are accessible from untrusted networks. If ports 139, 389, 445, and 3389 are only reachable from authorized management subnets, an attacker scanning from an untrusted network segment sees nothing; all ports appear filtered, and no version strings, OS fingerprints, or script results are returned. Network segmentation and firewall rules are the most effective way to reduce your attack surface, because they eliminate the exposure that every other enumeration technique depends on.

---

## Key Takeaways

- `nmap -A` combines version detection, OS fingerprinting, script scanning, and traceroute into one command; it scans the default 1,000 TCP ports unless you add `-p-`
- NSE scripts like smb-os-discovery extract information that basic scanning and version detection cannot reach, including domain names, computer names, and security configurations
- A service's self-reported banner and an `-O` fingerprint are different kinds of evidence; when they disagree, neither one is proof
- LDAP means a directory service is exposed; the role has to be confirmed, and it does not tell you the underlying operating system
- Aggressive scans are louder and slower than individual techniques, but they provide the most complete picture in the fewest steps
- The complete output from a single `-A` scan provides everything needed to plan the next phase of a penetration test: what ports are open, what software is running, what OS is underneath, and what the scripts could extract
- You now know what services are running, what versions they are, and what operating system is underneath. Chapter 2 takes the next step: connecting to one of those services; SMB; and extracting real data from it.
