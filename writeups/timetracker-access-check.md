# TimeTracker: one missing check on update opened other projects

**Advisory:** [GHSA-9h49-q9gg-6vmm](https://github.com/DRYTRIX/TimeTracker/security/advisories/GHSA-9h49-q9gg-6vmm) · Moderate, CVSS 5.4 · CWE-639, CWE-863
**Affected:** 5.25.0 and earlier. **Fixed in** 5.25.1; the advisory recommends 5.25.2 or later.
**Credit:** lupazazaza (reporter)

## The bug

TimeTracker is a self-hosted time tracking app. Users should only reach the projects they have access to.

Creating a time entry on someone else's project was refused with a 403. Updating your own existing entry so that it pointed to that project was not. The update code checked that the entry was yours and that the project existed, but not that you could access the project.

| Action | Access check on the project |
|---|---|
| Create a time entry | yes |
| Update a time entry | **no** |
| Bulk action `set_project` | **no** |

## Why it mattered

On its own, this would only put hours in the wrong place. But other parts of the app treated "has a time entry on this project" as proof of access. According to the published advisory, after moving one entry a normal user could:

- read and change the project's issues;
- see its hourly rate, burn rate and cost per person.

The attacker needed only an ordinary account.

## How it was found

By comparing pairs of code paths that should enforce the same rule: create and update, single and bulk, read and write. The create path called `user_can_access_project()`; the update paths did not. I used AI-assisted code review (Claude) and confirmed the behaviour on a local instance with test accounts.

## The lesson

- Check access to the **target** of a change, not only to the object being changed.
- Put the check in the shared service layer, so a new route cannot skip it.
- Be careful when access is derived from data that users can edit themselves.

## Timeline

- 2026-12-20: reported privately through GitHub
- 2026-12-28: advisory published, with the fix available in 5.25.1
