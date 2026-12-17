<div align="center">

<img src="assets/banner.svg" alt="A trail of boot prints across snow that ends at a cabin with a lit window, the last print in red" width="100%"/>

# TryHackMe: Footprints in the Snow (Advent of Cyber 2026, Day 16): Write-up

**Tracing an SSH brute-force attack through Linux authentication logs, from 1200 failed logins to the first password that worked**

![room](https://img.shields.io/badge/room-Footprints%20in%20the%20Snow-3b8fd9?style=for-the-badge&labelColor=10263a)
![event](https://img.shields.io/badge/Advent%20of%20Cyber%202026-Day%2016-d6453d?style=for-the-badge&labelColor=10263a)
![category](https://img.shields.io/badge/category-Blue%20Team%20%7C%20Log%20Analysis-1e7a5a?style=flat-square&labelColor=10263a)
![tools](https://img.shields.io/badge/tools-ssh%20%7C%20grep%20%7C%20sort%20%7C%20uniq%20%7C%20PCRE-e8962a?style=flat-square&labelColor=10263a)

</div>

**Category:** Advent of Cyber 2026, Day 16
**Duration:** 60 min
**Objective:** Trace an SSH brute-force attack through Linux authentication logs.

> [!IMPORTANT]
> **The whole case in one line:** `/var/log/auth.log.1` holds 1200 `Failed password` lines, all from `192.168.130.54`, aimed at three usernames of which only `it-support` exists on the server, and the first `Accepted password` for it arrives at `2026-07-28 10:27:29`, about 2 minutes 53 seconds after the first failure in the file.

> [!NOTE]
> **About the images.** The 7 screenshots in `images/` are included as provided, in the order of the write-up, and each has a short "Figure N" note below it. The banner and Figures 3, 5, 9, 11 and 12 are drawings made by `assets/make_assets.py`. The log lines in them are copied from the screenshots, and the field numbers, regex results, time differences and the converted timestamp are computed by the script and checked against the text and the screenshots.

## Scenario

A forgotten server connected to the town's network was targeted by the GET Bandits. The SOC team (McSkidy) detected hundreds of failed SSH login attempts before the system was compromised. The task is to investigate the authentication logs, confirm the brute-force attack, identify the attacker's IP, the targeted usernames, which account actually existed on the system, and when the attacker's password guess was finally accepted.

## Credentials Provided

These are the login details the room gives for its own lab machine.

```
Username: analyst
Password: Analyst123!
Connection: SSH
```

---

## Task 2: Starting From the Basics

### Connecting to the Compromised Host

```bash
ssh analyst@TARGET_IP
```

Password: `Analyst123!`

Once connected, the `id` command was run to confirm the account's privileges:

```bash
id
```

![id command output showing UID 1002](images/01_id_uid_analyst.png)

> **Figure 1.** The terminal title and the prompt both read `analyst@cort-srv`, so the machine is called `cort-srv`. The `id` line ends with the groups `1002(analyst)`, `4(adm)` and `27(sudo)`.

```
uid=1002(analyst) gid=1002(analyst) groups=1002(analyst),4(adm),27(sudo)
```

The `analyst` account belongs to both the `adm` group (read access to system logs) and `sudo` (administrative privileges), which is exactly what is needed to review `/var/log/auth.log.1`.

**Question: What UID number do you see after running the `id` command on the compromised host?**
**Answer: `1002`**

---

## Task 3: Threat Actor's Side

This task covers SSH brute-force theory: attackers automate password guessing against an exposed SSH service using tools such as **Hydra** (`hydra -l username -P passwords.txt ssh://server_ip`), since manually testing passwords one at a time is impractical at scale.

**Question: Which tool do attackers regularly use for brute-force attacks?**
**Answer: `hydra`**

---

## Task 4: Ready to Detect

This is the core investigation task: analyzing `/var/log/auth.log.1` on the compromised host to reconstruct the attack.

### Step 1: Confirm the volume of failed login attempts

```bash
grep "Failed password" /var/log/auth.log.1 | wc -l
```

![Counting failed password attempts — 1200 total](images/02_wc_failed_count_1200.png)

> **Figure 2.** The command prints `1200`. Below it the same screenshot shows a second try, which is not in the steps of this write-up: `awk '{print $NF, $(NF-2)}'` piped to `sort | uniq -c | sort -rn | head`, and its output is `1200 ssh2 port`. That output says that all 1200 lines have the same shape, but it is not the address: awk counted from the wrong end of the line. Figure 5 shows which fields it picked.

```
1200
```

1200 failed SSH logins in a single log file is a clear indicator of automated brute-forcing rather than ordinary user mistakes.

<div align="center">
<img src="assets/prints-1200.svg" alt="A grid of 1200 boot prints, one for every failed password line, with the counts of IP addresses, usernames and real accounts" width="100%"/>
</div>

> **Figure 3.** One boot print for each of the 1200 lines (40 × 30), and on the right the four numbers the next steps will produce: 1200 lines, 1 source address, 3 usernames and 1 account that exists. The red card is the one line of a different kind, the accepted password of Step 6.

**Question: Was the server actually under a brute-force attack? (Yea/Nay)**
**Answer: `Yea`**

### Step 2: Inspect the raw log format

Before extracting fields, the raw log lines were reviewed to understand their structure:

```bash
grep "Failed password" /var/log/auth.log.1 | head -n 3
```

![Sample raw auth.log.1 lines](images/03_raw_log_lines_sample.png)

> **Figure 4.** The first three failure lines of the file. All three are for `invalid user it-admin`, from `192.168.130.54`. The timestamps differ only in the milliseconds (`…36.798886`, `…36.837897`, `…36.841178`), the process ids are `1059`, `1062` and `1061`, and the source ports are `49902`, `49910` and `49903`. The name ends in `.1` because that is the usual name of the most recently rotated copy of a log; the lines wrap in the terminal window but are single lines in the file.

```
2026-07-28T10:24:36.798886+00:00 cort-srv sshd[1059]: Failed password for invalid user it-admin from 192.168.130.54 port 49902 ssh2
2026-07-28T10:24:36.837897+00:00 cort-srv sshd[1062]: Failed password for invalid user it-admin from 192.168.130.54 port 49910 ssh2
2026-07-28T10:24:36.841178+00:00 cort-srv sshd[1061]: Failed password for invalid user it-admin from 192.168.130.54 port 49903 ssh2
```

Each line follows the format:

```
<timestamp> <hostname> sshd[<pid>]: Failed password for [invalid user] <username> from <ip> port <port> ssh2
```

<div align="center">
<img src="assets/log-anatomy.svg" alt="One failed password log line split into its fields with three ways of cutting it: the address, the username and a wrong awk attempt" width="100%"/>
</div>

> **Figure 5.** The first line of Figure 4 split into its 14 whitespace-separated fields, the way awk numbers them. The address is field 11 (`$(NF-3)`) and the username is field 9. The two `grep -oP` commands of Steps 3 and 4 pick them out by their surroundings, and the awk try of Figure 2 printed fields 14 and 12 instead (`ssh2 port`). The script cuts the line with the same expressions and checks the results.

### Step 3: Identify the attacker's IP address

```bash
grep "Failed password" /var/log/auth.log.1 | grep -oP '(?<=from )[0-9.]+' | sort | uniq -c | sort -rn
```

![All 1200 failed attempts traced to a single IP](images/04_attacker_ip_count.png)

> **Figure 6.** `uniq -c` puts the count before each distinct value, and there is only one value: `1200 192.168.130.54`. Every failure line has the same source address.

```
   1200 192.168.130.54
```

All 1200 failed attempts originated from a single source IP, confirming a focused, automated attack rather than scattered noise.

**Question: Which IP address was used for the brute-force attack?**
**Answer: `192.168.130.54`**

### Step 4: Identify the targeted usernames

```bash
grep "Failed password" /var/log/auth.log.1 | grep -oP '(?<=for )(invalid user )?\K[a-zA-Z0-9_-]+(?= from)' | sort -u
```

![Three distinct usernames targeted by the attack](images/05_targeted_usernames.png)

> **Figure 7.** `sort -u` prints each distinct name once, in alphabetical order: `it-admin`, `it-backup`, `it-support`. The `\K` in the pattern throws away the optional words `invalid user ` from the output, so a name comes out the same whether or not sshd marked it as invalid.

```
it-admin
it-backup
it-support
```

**Question: Which users were targeted by the brute-force attack? List them in alphabetical order.**
**Answer: `it-admin, it-backup, it-support`**

### Step 5: Determine which account actually exists on the system

The log marks non-existent accounts with `invalid user`. Filtering those out isolates the one real account:

```bash
grep "Failed password for " /var/log/auth.log.1 | grep -v "invalid user" | grep -oP '(?<=for )[a-zA-Z0-9_-]+(?= from)' | sort -u
```

![Only it-support appears without the invalid user marker](images/06_valid_user_it_support.png)

> **Figure 8.** The screenshot repeats the command of Step 4 at the top (the same three names) and then the command of this step, which prints only `it-support`. The new command drops every line that contains `invalid user` before extracting the name.

```
it-support
```

Unlike `it-admin` and `it-backup`, which were always logged as `invalid user`, `it-support` is a real local account, making it the only viable target for a successful compromise.

<div align="center">
<img src="assets/three-doors.svg" alt="Three doors labelled with the targeted usernames, two stamped invalid user and one with a lit window, and the two grep passes that narrow the list" width="100%"/>
</div>

> **Figure 9.** The three names as three doors: two are stamped `invalid user` and one has a lit window. Below, the two passes: the first turns 1200 lines into 3 distinct names, the second removes the `invalid user` lines and leaves one. The screenshots do not show the raw line for `it-support`; the form in the drawing is the one the second pass implies.

**Question: Which of the user accounts actually exists on the system?**
**Answer: `it-support`**

### Step 6: Find the moment the attack succeeded

```bash
grep "Accepted password for it-support" /var/log/auth.log.1 | head -n 1
```

![First accepted login for it-support](images/07_first_accepted_login_timestamp.png)

> **Figure 10.** `head -n 1` keeps only the first accepted line: `2026-07-28T10:27:29.630578+00:00 cort-srv sshd[2036]: Accepted password for it-support from 192.168.130.54 port 50260 ssh2`. It is the same address as every failure, a new source port (`50260`), and a process id (`2036`) well above the `1059` to `1062` of the first failures.

```
2026-07-28T10:27:29.630578+00:00 cort-srv sshd[2036]: Accepted password for it-support from 192.168.130.54 port 50260 ssh2
```

<div align="center">
<img src="assets/clock.svg" alt="A time axis from the first failed login to the first accepted password, the burst of the first three lines and the conversion of the timestamp" width="100%"/>
</div>

> **Figure 11.** The first failure of Figure 4 (`10:24:36.798886`) and the accepted line of Figure 10 (`10:27:29.630578`) on one axis: 172.831692 seconds apart, so 2 minutes 52.83 seconds. The left box shows the first three lines: they fall within 42.292 ms and their process ids come out of order (1059, 1062, 1061), which suggests several connections open at the same time, as a threaded tool does (this is an inference, not something the log states). The right box shows how the raw timestamp becomes the answer: the date and time stay, the microseconds and the `+00:00` offset are dropped. The screenshots do not show whether any of the 1200 failures come after the accepted line, so the wording "after 1200 failed attempts" in the summary is kept as written.

**Question: When was the active user's password first cracked during the brute-force attack? (YYYY-MM-DD HH:MM:SS)**
**Answer: `2026-07-28 10:27:29`**

---

## Summary of the Attack

1. The GET Bandits launched an automated SSH brute-force attack (consistent with a tool like Hydra) from a single source IP, `192.168.130.54`.
2. They targeted three usernames, `it-admin`, `it-backup`, and `it-support`, but only `it-support` was a real account on the server; the other two were rejected as `invalid user` and never at risk.
3. After 1200 failed password attempts, the attacker guessed the correct password for `it-support` and successfully authenticated at `2026-07-28 10:27:29`.
4. This demonstrates why weak, guessable passwords on real accounts are dangerous even when SSH itself is configured correctly: the service was never exploited, only the password protecting a real account.

## Final Answers

| Task | Question | Answer |
|---|---|---|
| 2 | UID of the `analyst` account | `1002` |
| 3 | Brute-force tool commonly used | `hydra` |
| 4 | Was the server under a brute-force attack? | `Yea` |
| 4 | Attacker's IP address | `192.168.130.54` |
| 4 | Targeted usernames (alphabetical) | `it-admin, it-backup, it-support` |
| 4 | Account that actually exists | `it-support` |
| 4 | Timestamp of first accepted login | `2026-07-28 10:27:29` |

<div align="center">
<img src="assets/trail.svg" alt="A zigzag trail of boot prints linking seven answer cards, from the UID of the analyst account to the first accepted login" width="100%"/>
</div>

> **Figure 12.** The seven answers of the table as a trail, in the order they were found: blue for the basics, amber for the attacker's address and targets, green for the real account and red for the moment the password was accepted.

## Tools Used

`ssh`, `grep`, `wc`, `sort`, `uniq`, PCRE regex extraction (`grep -oP`) against `/var/log/auth.log.1`.

> [!WARNING]
> Footprints in the Snow is a TryHackMe training room. Use these techniques only on systems you are authorised to test.

---

<div align="center">

**exploitcartel ⚡ every guess leaves a footprint**

</div>
