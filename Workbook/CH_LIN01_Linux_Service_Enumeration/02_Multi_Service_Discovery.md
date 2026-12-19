# Exercise L1.2: Multi-Service Discovery

## Before You Begin

- Use the RangeBox Kali desktop and terminal (or the instructor-approved
  environment; use VPN only if your instructor directs it), then confirm you can
  reach the assigned target.
- Scan only the target IP shown in the exercise panel, and only within the
  authorized scan scope for this lab: the default top-1000 TCP ports on that one
  host, followed by direct interaction with the discovered services. Stop and ask
  if the target or scope is unclear.
- You should have completed Exercise L1.1 and be comfortable reading Nmap output.
- You will need a terminal, an FTP client, and a web browser (or curl).
- Commands below use `<target_ip>` as a placeholder. Replace it with the IP
  address from the exercise panel before running a command; a placeholder is a
  template, not a ready-to-run command.

## Scenario

Dana Reeves at TechStart Inc is satisfied that SSH was found on the first server. Now she wants a broader picture. A second development server is suspected to run multiple services; not just SSH. Your job is to scan the host, discover the services exposed within the default top-1000 TCP port set, and interact with each one to gather information. The flag for this exercise is split across two services, so scanning alone will not be enough.

## Your Objectives

- Scan the target to discover services exposed in the default top-1000 TCP port set
- Identify FTP, SSH, and HTTP services and their versions
- Connect to the FTP service using anonymous login
- Inspect the HTTP service to find hidden information in the page source
- Combine the flag halves from FTP and HTTP

---

## Background: Multiple Services on One Host

Production servers often run several services simultaneously. A single Linux host might serve web pages on port 80, accept file uploads on port 21, and allow remote administration on port 22. Each service binds to its own port and operates independently.

```mermaid
graph TD
    A[Linux Host]
    A --> B[Port 21 - FTP]
    A --> C[Port 22 - SSH]
    A --> D[Port 80 - HTTP]
    B --> E[File transfers]
    C --> F[Remote shell access]
    D --> G[Web pages]
```

Discovering all active services is essential. A forgotten FTP server or a test web application can become the weakest link in an otherwise secure system.

## Tool Primer: Nmap Default Scan and FTP Client

**Nmap default service scan:** When you run `nmap -sV` without specifying ports,
Nmap scans the top 1,000 most common TCP ports. This is a sampling of common
ports, not every possible port; it does not prove that no other service exists.
For most initial assessments, the default range catches standard services.

```bash
nmap -sV <target_ip>
```

The output lists each open port with its detected service and version string.

**FTP anonymous login:** Some FTP servers allow anonymous access as a guest
account that requires no real credentials; server policies vary. In this lab,
the controlled vsftpd service accepts the username `anonymous` with an empty
password (press Enter) or an email-style password if your client requires one.
Anonymous access does not imply authorization to modify or upload files, and
this lab's server disables write access.

```bash
ftp <target_ip>
```

A successful connection drops you at an `ftp>` prompt after the login exchange.

**Curl for HTTP inspection:** Use curl to retrieve the raw HTML served on port
80 without a browser.

```bash
curl http://<target_ip>
```

The raw HTML, including any HTML comments, prints to your terminal.

| Tool   | Command              | Purpose                          |
|--------|----------------------|----------------------------------|
| nmap   | `nmap -sV`           | Scan top 1000 ports with version |
| ftp    | `ftp <target_ip>`    | Connect to FTP service           |
| curl   | `curl <url>`         | Fetch web page content           |

---

## Walkthrough

### Step 1: Launch the Exercise

Navigate to **Exercises** then **Linux** then **Level 1**, click **Launch**, wait for **Running**, note **target IP**.

### Step 2: Run a Broad Service Scan

Scan the target without specifying ports to let Nmap check its default top-1000
TCP port list. Replace `<target_ip>` with the address from the exercise panel.

```bash
nmap -sV <target_ip>
```

Nmap reports open ports it finds within the top-1000 TCP range along with the
detected service and version. It does not scan all 65,535 ports.

### Step 3: Review the Results

You should see three services:

```
PORT   STATE SERVICE VERSION
21/tcp open  ftp     vsftpd 3.0.5
22/tcp open  ssh     OpenSSH 8.9p1
80/tcp open  http    Apache httpd 2.4.54
```

Three open ports are three exposed services (attack surface) to investigate; an
open port and service label do not prove that any service is vulnerable. Note
each service and version.

### Step 4: Connect to FTP with Anonymous Login

Connect to the FTP service. Replace `<target_ip>` with the target address.

```bash
ftp <target_ip>
```

When prompted, enter `anonymous` as the username and press Enter for the password
(this lab's server accepts an empty password or an email-style password). Once
logged in, list the files and enter the public directory:

```text
ls
cd pub
ls
```

Download the text file, close the session, and read the downloaded file on your
local machine:

```text
get readme.txt
bye
```

```bash
cat readme.txt
```

The `get` command saves the file to your current local directory, and `bye`
closes the FTP session. The file contains the first half of the flag, including
the opening `OCR{` and underscore.

### Step 5: Inspect the HTTP Service

Open a web browser and navigate to `http://<target_ip>`, or use curl from the
terminal (replace `<target_ip>` with the target address):

```bash
curl http://<target_ip>
```

The page may look ordinary at first glance. View the page source (right-click,
"View Page Source" in a browser, or read the raw curl output). Look for an HTML
comment containing the second half of the flag, including the closing `}`. HTML
comments follow the format `<!-- comment -->`.

### Step 6: Combine the Flag

The two halves you found — one from the FTP `readme.txt`, one from the HTTP page
source — form the complete flag when joined directly in order with no extra
spaces or punctuation. The FTP half starts with `OCR{` and the HTTP half ends
with `}`, so the result is one continuous `OCR{...}` value.

For example, if the FTP half ends with `first_` (after the opening `OCR{`) and
the HTTP half begins with `second` and ends with `}`, join the two pieces
directly in order: do not add spaces, extra braces, or punctuation.

### Record Your Findings

> **Target IP:** _______________
>
> | Port | Service | Version              |
> |------|---------|----------------------|
> | 21   |         |                      |
> | 22   |         |                      |
> | 80   |         |                      |
>
> **FTP flag half:** _______________
>
> **HTTP flag half:** _______________
>
> **Combined Flag:** `OCR{_______________}`

### Step 7: Record the Flag

The complete flag for this exercise is:

```
OCR{________}
```

Submit the flag on the OCR platform to mark the lab complete.

---

## Analysis Questions

**1. Why does Nmap scan only the top 1,000 ports by default instead of all 65,535?**

??? note "Reveal Answer"

    Scanning all 65,535 ports takes significantly longer. The top 1,000 ports cover the vast majority of common services. Default scans balance speed with coverage; when you need completeness, you use the `-p-` flag (covered in Exercise L1.4).

**2. What is the security risk of allowing anonymous FTP access?**

??? note "Reveal Answer"

    Anonymous FTP lets anyone connect without credentials. If sensitive files are stored on the server, any unauthenticated user can download them. Attackers routinely check for anonymous FTP access during enumeration.

**3. Why might a developer leave information in HTML comments?**

??? note "Reveal Answer"

    Developers use HTML comments for notes, debugging, and documentation during development. When code moves to production without a review process, those comments remain visible to anyone who views the page source. Sensitive data in comments is a common finding in web assessments.

---

## Key Takeaways

- **Default Nmap scans** check the top 1,000 ports, which catches most standard services
- **Multiple services on one host** multiply the attack surface; each one needs investigation
- **Anonymous FTP** is a common misconfiguration that exposes files without authentication
- **HTML source code** often contains comments with sensitive information invisible on the rendered page
- **Scanning finds services; interaction reveals content**: both steps are necessary
- **Flag data can be distributed** across services, reinforcing why complete enumeration matters
