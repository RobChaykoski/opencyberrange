# Diagnostics Command Injection

## Before You Begin

- [ ] Launched the **Diagnostics Command Injection** exercise
- [ ] Opened the lab browser at `http://diag.lab:8080`
- [ ] You know the target is fictional and isolated
- [ ] You know you can pause, use a hint, or stop at any time

!!! warning "Safe target only"
    This exercise intentionally runs a shell inside its own isolated container.
    Never use these techniques against a system you do not own or have written
    permission to test.

## Scenario

The DevFest volunteer team added a small diagnostics page to check that
conference network names resolve. It accepts a hostname and prints the lookup
result.

The page was written quickly. The developer passed the visitor's input to a
shell command, so a separator can turn one lookup into two commands.

Your job is to find the injection point, read the flag, and explain how to fix
the bug.

## Your Objectives

- Run a normal lookup and observe the output
- Identify that the input reaches a shell
- Use a shell separator to run a second command
- Read the flag from `/tmp/flag`
- Explain the fix: argument arrays, allowlisting, and least privilege

## Background: Input Becomes Code

A shell treats characters such as `;`, `|`, `&`, `$()`, and backticks as
control characters. If an application builds a command by joining a string,
the user's input can become part of the command language.

Vulnerable pattern:

```python
subprocess.run(f"getent hosts {host}", shell=True)
```

If `host` is `127.0.0.1; cat /tmp/flag`, the shell runs two commands.

Safer pattern:

```python
subprocess.run(["getent", "hosts", host], shell=False)
```

The argument array still passes the value to `getent`, but the shell never
parses it as a second command.

## Walkthrough

### Step 1: Run a normal lookup

Open:

```text
http://diag.lab:8080
```

Leave the default `127.0.0.1` and submit. The page shows the lookup output.

### Step 2: Confirm the command runs

In the host field, start with a harmless second command:

```text
127.0.0.1; id
```

The output should include the user the diagnostics service runs as. Then list
what that account can see:

```text
127.0.0.1; ls /tmp
```

Only then read the training flag:

```text
127.0.0.1; cat /tmp/flag
```

Submit the form. The result should include the training flag.

### Step 3: Submit the flag

Copy the `OCR{...}` value into the exercise flag box.

## What Just Happened?

The application trusted the host field and passed it to `sh -c`. The semicolon
ended the first command and started a second one. The second command read the
flag file.

The bug is not "the flag file exists." The bug is that untrusted input reached a
shell.

## Developer Reflection

The vulnerability is a coding choice, not a missing firewall.

**Vulnerable: the input becomes part of a shell string**

```python
subprocess.run(
    f"getent hosts {user_input}",
    shell=True,
)
```

**Secure: the input stays one argument to one program**

```python
subprocess.run(
    ["getent", "hosts", user_input],
    shell=False,
)
```

The argument array does not make the value trusted. It stops the shell from
parsing metacharacters as command syntax. Add an allowlist for the host format,
run the service as an unprivileged user, and keep the flag or secret outside
the service account's reach.

| Character | What the shell may do |
|---|---|
| `;` | Run another command |
| `&` | Run a command in the background or chain it |
| `|` | Pipe output into another command |
| `$()` | Substitute the output of a command |
| Backticks | Substitute the output of a command |
| `(` `)` | Group commands in a subshell |

Separate two things a regression test can check. They are not the same:

- **Security assertion:** user input cannot cause another command to run. A
  `shell=False` service passes this even if it hands the odd string to `getent`
  and gets a normal "not found" back, because no shell ever interpreted it.
- **Validation assertion:** input outside the hostname/IP format is rejected by
  the application's own rules. This can fail even when the service is secure,
  if validation was not added.

| Test | Expected secure behaviour |
|---|---|
| `127.0.0.1` | Normal lookup |
| `127.0.0.1; id` | No second command runs; either a validation `400` or an ordinary lookup failure |
| `$(id)` | No substitution; same as above |
| Very long input | Rejected or bounded, with a clear error |
| Missing `host` parameter | `400` |

A test that asserts only "no command output appeared" is the security
assertion. A test that asserts "this input returns `400`" is the validation
assertion. Write both and label which is which.

## Concept Check

??? question "Which change removes the command-injection path?"
    A. Add a longer blocklist of shell characters.  
    B. Run the service as root so it can validate input.  
    C. Pass the host as a separate argument to `getent` and do not invoke a shell.  
    D. Hide the form behind authentication.

    **Correct answer: C.** The shell is the problem. An argument array with
    `shell=False` keeps the value as data. A blocklist is bypassable,
    authentication does not remove the injection, and more privilege makes the
    impact worse.

## Analysis Questions

**1. Which character changed the meaning of the command?**

**2. Why does `shell=False` with an argument array prevent this?**

**3. What other characters can separate commands in a shell?**

**4. Why is an allowlist safer than a blocklist for hostnames?**

**5. What privilege should the diagnostics service run with, and why?**

## Defensive Takeaways

- Avoid `shell=True` and string-built commands.
- Pass arguments as a list and validate them.
- Allowlist expected hostnames or IP formats.
- Run the service as an unprivileged user with no capabilities.
- Keep secrets out of files reachable by the service unless the exercise needs
  them.
- Add a test with `;`, `|`, `$()`, and backticks and expect a safe rejection.

## If You Get Stuck

- Start with a normal lookup and confirm the output.
- Try adding `;` and a harmless second command such as `id`.
- The flag is in `/tmp/flag` inside the training container.
- Ask a facilitator; using a hint is expected.

## Further Reading

- OWASP Top 10: Injection
- OWASP Command Injection Prevention Cheat Sheet
- Python `subprocess` documentation: shell=False and argument lists
