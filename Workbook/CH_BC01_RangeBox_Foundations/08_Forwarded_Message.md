# Exercise 1.8: Capstone: The Forwarded Message

## Before You Begin

- [ ] You have completed **Read the Link Before You Click**
- [ ] You have completed **Know the File Before You Open It**
- [ ] You have the exercise panel open
- [ ] You can open CyberChef and a terminal
- [ ] You will not click the link or open the attachment directly

!!! note "This is a capstone"
    You are not learning a new tool. You are combining two habits: read the
    link, then check the file. The goal is a decision you can explain, not just
    a flag.

## Scenario

You are helping at a community centre. A volunteer forwards a grant review
notice and asks whether it is safe to open the attachment. The message is
polite, the link looks official, and the file name sounds ordinary.

The notice contains two separate clues:

- the link uses a lookalike host and hides a path in an encoded redirect;
- the file at the end of that path is not the type its name claims.

Either clue alone could be a mistake. Together they are enough to stop and
verify.

## Walkthrough

### Step 1: Read the notice without clicking

In the exercise panel, open:

```text
http://capstone.lab:8080/notice.txt
```

Copy the notice. Do not click the link. The notice also gives you the practice
mirror address:

```text
http://capstone.lab:8080
```

### Step 2: Read the URL before you decode it

Parse the link as it is written. Decoding the whole URL first is not a reliable
analysis step: percent-encoding can carry structural meaning, so decoding before
parsing can change what the parts appear to be.

```text
https://communitycentre.example@grant-portal-secure.example/review?next=%2Ffiles%2Fgrant-pack.png
```

| Part | Value |
|---|---|
| Scheme | `https` |
| Userinfo (before `@`) | `communitycentre.example` |
| Host | `grant-portal-secure.example` |
| Path | `/review` |
| Query parameter | `next=%2Ffiles%2Fgrant-pack.png` |

Now decode **only the query value**, not the URL as a whole. In CyberChef, paste
the value of `next` and apply **URL Decode**:

```text
/files/grant-pack.png
```

That decoded value is the attachment path. The host you just identified does not
change because you decoded a parameter.

The real host is a lookalike. The practice mirror is not that host; it is the
local address your instructor provided. Use only the decoded path on the
mirror.

### Step 3: Request the decoded path

Put the mirror address and the decoded path together:

```bash
curl -O http://capstone.lab:8080/files/grant-pack.png
```

If you are using the lab browser, open:

```text
http://capstone.lab:8080/files/grant-pack.png
```

### Step 4: Check the file before opening it

Run `file` on the download:

```bash
file grant-pack.png
```

It should report a **Zip archive**, even though the name ends in `.png`.

Extract it the same way you did in the previous exercise: list the contents
first, then extract into a directory you created.

```bash
unzip -l grant-pack.png
mkdir -p extracted
unzip grant-pack.png -d extracted
cat extracted/token.txt
```

If `unzip` is unavailable:

```bash
python3 -m zipfile -e grant-pack.png extracted/
cat extracted/token.txt
```

Read `token.txt` and submit the token inside `OCR{...}`.

### Step 5: Write the decision

Write a short note for the volunteer. Use three lines:

```text
What I saw:
What I checked:
What I recommend:
```

A complete answer records **two independent pieces of evidence**:

| # | Evidence | Why it matters |
|---|---|---|
| 1 | The real host came after `@`, not before it: `communitycentre.example@grant-portal-secure.example`. | The familiar text was userinfo. The browser goes to the lookalike host after the `@`. |
| 2 | The file named `grant-pack.png` reported as a ZIP archive. | The extension is a label. The first bytes said `PK`, so the content was different from the name. |

The recommendation should be to verify the grant through a trusted contact and
not open the attachment. One clue alone might be a mistake; two independent
clues justify stopping.

## If You Do Not Have a Terminal

1. Read the URL as written and identify the host: the text before `@` is
   userinfo, and the host is the part after it. Parsing is more reliable than
   looking for the `@` alone, because real URLs can also carry a port or an IPv6
   address in brackets.
2. Decode only the `next` query value with CyberChef **URL Decode**.
3. Open the decoded path on the practice mirror in the lab browser.
3. Save the file.
4. Drag it into CyberChef and add **Detect File Type**, then **Unzip**.
5. Read `token.txt` in the output.

If the browser path is not available, ask your instructor for an assisted
walkthrough. Do not open the file directly.

## What Just Happened?

- The link used the same `@` trick as the first exercise. The text before `@`
  is a username, not the host.
- The redirect parameter hid the attachment path with percent-encoding.
- The attachment used a familiar extension to look like an image. `file` showed
  the real type.
- Two independent clues made the message suspicious. One clue alone might be a
  mistake; together they justified stopping.
- A polished message is not evidence of trust. Verify through a channel you
  already know.

## Decision Checklist

Before you act on an unexpected message:

1. Read the real host, not the display text.
2. Decode hidden paths and redirects.
3. Check the file type before opening an attachment.
4. Verify the request through a second channel.
5. Report the message without forwarding the live link or file.
6. If you are unsure, ask. Stopping is a valid outcome.

## Analysis Questions

**1. Which part of the URL decides where the browser goes?**

**2. What did URL Decode reveal that was hidden before?**

**3. Why is a `.png` file that reports as a ZIP archive suspicious?**

**4. Why are two clues stronger than one?**

**5. What would you say to the volunteer in one sentence?**

**6. Why is "the message looked professional" not evidence that it is real?**

**7. What is one thing you would not do with the attachment?**

## Accessibility

- The exercise is text and commands. You can complete it with a keyboard.
- CyberChef and the lab browser are alternatives to the terminal commands.
- Read the URL one part at a time if it is long. The host is always after the
  `@` and before the first `/`.
- If you use a screen reader, ask for the notice as plain text and read it in
  sections.

## Defensive Takeaway

Verify a message through a second channel before acting on it. Decode and read the real host, not the display text. Check the actual file type before opening an attachment, and report the message without forwarding the link or the file.
