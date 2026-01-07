---
description: Update PROGRESS.md and commit/push to GitHub
---

Update the PROGRESS.md file with a new session entry and commit/push to GitHub.

Steps to follow:
1. Read @PROGRESS.md to understand the current structure
2. Create a new session entry with the following details:
   - Session number (increment from last session)
   - Date: Today's date
   - Summary of what was done: $ARGUMENTS
   - Status: ✅ COMPLETE if the session goals were met, otherwise 🔄 IN PROGRESS
   - Any important notes about changes made
3. Update the "Last Updated" field at the top
4. Update the "Current Branch" field (use !`git branch --show-current` to get current branch)
5. Update the "Overall Progress" field if appropriate
6. After updating PROGRESS.md, run the following commands:
   - !`git add PROGRESS.md`
   - !`git commit -m "Update progress: <session summary>"`
   - !`git push`

Make sure to preserve the existing structure and formatting of PROGRESS.md. Add the new session entry under the "## ✨ What We Just Did (This Session)" section.

If no arguments were provided, ask the user to provide a brief summary of what they did in this session.
