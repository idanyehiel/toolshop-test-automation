# Session 01 — Reading the brief & repo setup

- **Tool:** Claude Code (CLI)
- **Led to commits:**
  - `defb631` — Add CLAUDE.md guidelines, ignore brief PDF and .idea (prompts 1–3)
  - Follow-up commit "Update session-01 prompt log with commit hash" (prompt 4; referenced in that commit's message)

## Prompts (unedited)

### Prompt 1
```
hi
this repo is for automation role assinment
i added to root the pdf with all the instructions for this task
before any test plan or code i want you to go over the pdf
save all the guidelines into claude.md file - we will work with it during the implementation
after you finish move the pdf file to git ignore - i dont want this file to upload to git 
Note - i created the llm-log file, we will split the work into a few sessions and put prompt log in the folder
start going over the brief
```

**Outcome:** Claude read the PDF, wrote `CLAUDE.md` with all guidelines and constraints from the brief,
added the PDF to `.gitignore` and unstaged it (`git rm --cached`). Suggested also ignoring `.idea/`.

### Prompt 2
```
yes add .idea to gitignore
```

**Outcome:** `.idea/` added to `.gitignore`.

### Prompt 3
```
yes commit and store the log in the folder
```

**Outcome:** This log file was created and everything was committed in `defb631`.

### Prompt 4
```
remove the date from it and do not forget to add the commit hash to the log
```

**Outcome:** Removed the date from this log and added the commit hash `defb631`. Committed as a new
commit (no amend, to keep history unrewritten).
