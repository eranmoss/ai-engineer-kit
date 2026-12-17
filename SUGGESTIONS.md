# Suggestions

Ideas to try, so a good one is not lost and a bad one is not tried twice.

**To add one,** say "add a suggestion: …" in a session in this repo. Claude gives it the next number and fills in
the fields.

**Status:** `new` → `trying` → `adopted` or `dropped`.

- **Trying** needs a place, a start date and what would count as working, written before it starts.
- **Adopted** moves into the cookbook or [HOW-I-WORK.md](HOW-I-WORK.md), and the entry links to it.
- **Dropped** stays here with the reason.
- An idea still `new` after two months gets a decision: try it or drop it.

| # | Idea | For | Status |
|---|---|---|---|
| [1](#1-business-rules-checked-by-machine) | Business rules checked by machine | Evaluation | new |
| [2](#2-a-second-agent-attacks-the-requirements) | A second agent attacks the requirements | Requirements | new |
| [3](#3-one-template-for-requirements) | One template for requirements | Requirements | new |
| [4](#4-bring-requirements-first-into-the-cookbook) | Bring "requirements first" into the cookbook | Requirements | new |
| [5](#5-connect-the-guards-that-are-off) | Connect the guards that are off | Safety | new |
| [6](#6-the-enforced-table-is-generated-not-typed) | The "enforced" table is generated, not typed | Safety | new |
| [7](#7-checks-that-run-without-being-asked) | Checks that run without being asked | Evaluation | new |
| [8](#8-test-one-stage-at-a-time-with-error-ranges) | Test one stage at a time, with error ranges | Evaluation | new |
| [9](#9-keep-every-model-answer) | Keep every model answer | Evaluation | new |
| [10](#10-a-version-on-every-decision) | A version on every decision | Evaluation | new |
| [11](#11-port-by-proof) | Port by proof | Building | new |
| [12](#12-design-rules-in-the-owners-words) | Design rules in the owner's words | Building | new |
| [13](#13-traps-already-paid-for) | "Traps already paid for" | Building | new |
| [14](#14-shorter-instruction-files) | Shorter instruction files | Building | new |
| [15](#15-security-scans-that-can-fail) | Security scans that can fail | Safety | new |

**Start with 1, 2 and 5.** Number 5 is the quickest and closes a real gap.

Entries 1 and 8 to 15 come from a review of two of my own projects on 17 December 2026. Entries 2 to 7 came up
while writing HOW-I-WORK.md the same day, with 7 supported by both.

---

## 1. Business rules checked by machine

- **Idea:** Write the rules that must always hold as plain sentences with a number each, such as "a place is never
  sold twice". The owner approves each rule. `fast-check` tests it with generated inputs, and `Stryker` plants bugs
  to see whether the tests catch them, with 80% as the bar. A reviewer agent flags any change that weakens a rule.
- **Why:** Example tests only cover the cases someone thought of.
- **Smallest try:** Three rules in co-room: a guest can never authorize a build; spend never passes the limit;
  nothing is built without an authorization.
- **Worked if:** It finds a real bug, or shows a test that could not fail.

## 2. A second agent attacks the requirements

- **Idea:** Before the ready-to-build gate, an agent that did not write the requirements reads them and tries to
  break them. It looks for contradictions, rules with no test, hidden assumptions and missing failure cases. It
  reports and does not edit.
- **Why:** Code gets a second reader today, and requirements often do not.
- **Smallest try:** Run it on the next feature, and count how many findings change the requirement.
- **Worked if:** At least one finding would have caused rework.

## 3. One template for requirements

- **Idea:** A template in `scaffold/` with the use case, the assumption list, the open questions and the gate from
  HOW-I-WORK.md section 2.
- **Why:** A good habit is easier to keep when the empty file is already there.
- **Smallest try:** Copy it by hand into one new project.
- **Worked if:** It is filled in before the first code, without a reminder.

## 4. Bring "requirements first" into the cookbook

- **Idea:** Section 6 of the cookbook covers specs, and says they add 20 to 40 minutes. It says little about
  validating a requirement before building. Add the validation table and the gate there.
- **Why:** The two documents should not give different advice.
- **Smallest try:** One new heading in section 6, in both the Markdown and `page.html`.
- **Worked if:** `bin/cookbook check` passes and the two pages agree.

## 5. Connect the guards that are off

- **Idea:** Run `guard-secrets` on terminal commands as well as file writes. Run `guard-shared-staging` in the repos
  that several sessions share. Install `bubblewrap` and `socat` so the sandbox can work.
- **Why:** Today nothing stops a session from printing every secret in its environment. The guard can refuse it, and
  does when tested directly, but it is not connected.
- **Smallest try:** One line in the global settings for `guard-secrets`. The owner makes the change, because
  `guard-self` protects that file.
- **Worked if:** A session that tries `printenv` is refused.

## 6. The "enforced" table is generated, not typed

- **Idea:** A script reads the real settings and writes the table of what is enforced, with the date.
- **Why:** The cookbook's front page lists two rules as enforced that are not, on this machine: printing the
  environment, and bypassing permissions.
- **Smallest try:** Print the table next to the typed one and compare them.
- **Worked if:** The two can no longer disagree without a check failing.

## 7. Checks that run without being asked

- **Idea:** Every repo runs its tests on each push, and the business rules from number 1 run before a deploy.
- **Why:** Good checks exist that only run when someone remembers, so their reports go out of date.
- **Smallest try:** The same small GitHub workflow co-room already has, in one more repo.
- **Worked if:** A broken change is stopped with nobody looking.

## 8. Test one stage at a time, with error ranges

- **Idea:** Take the AI system as it is today, change one stage, and score it on stored answers. Show the range around
  each difference, and call it real only if the range does not include zero.
- **Why:** On a small test set, a few points can be luck.
- **Smallest try:** One script over answers already stored, at no cost.
- **Worked if:** It shows a stage that can be removed, or saves a change that would have been dropped.

## 9. Keep every model answer

- **Idea:** Store each model answer against its exact input.
- **Why:** Running the same thing again costs nothing, and a rerun that does cost money shows that something in the
  input changed.
- **Smallest try:** The reviewer step in co-room's test harness.
- **Worked if:** A second run costs $0.

## 10. A version on every decision

- **Idea:** Each stored decision carries the version of the rules that made it, and no count mixes versions.
- **Why:** Otherwise a trend may only show that the rules changed.
- **Smallest try:** One version constant, saved with each result.
- **Worked if:** An old result can be explained by the rules of its day.

## 11. Port by proof

- **Idea:** When moving code to another language, the old code writes the test cases and the new code must match them,
  one part at a time.
- **Why:** It replaces "it looks the same" with evidence.
- **Smallest try:** One function.
- **Worked if:** It catches a difference that reading did not.

## 12. Design rules in the owner's words

- **Idea:** Each decision about a screen is written down with the exact words and the date. The design reviewer checks
  those before its own taste.
- **Why:** The same comment should not have to be made twice.
- **Smallest try:** Ten rules for co-room, from comments already made.
- **Worked if:** A review catches one before the owner does.

## 13. "Traps already paid for"

- **Idea:** A short list in each repo of mistakes that cost real time, each with its evidence and how to spot it.
- **Why:** A new session starts with no memory of them.
- **Smallest try:** Three entries in co-room.
- **Worked if:** A session avoids one and says so.

## 14. Shorter instruction files

- **Idea:** Keep each `CLAUDE.md` to what changes behaviour, and move history and evidence to linked documents.
- **Why:** It is read on every turn. Two of my files are around 200 lines, and in one repo it disagrees with the deploy
  script about whether a deploy needs approval.
- **Smallest try:** Cut one file in half, and run the same three tasks before and after.
- **Worked if:** The results are the same or better.

## 15. Security scans that can fail

- **Idea:** Run `gitleaks`, `semgrep` and the dependency audit so that a broken or skipped scan counts as a failure.
- **Why:** A scan that hides its errors and always reports success looks the same as a clean one.
- **Smallest try:** Make one scan script stop when a tool is missing.
- **Worked if:** Removing the tool turns the check red.
