# Session 01 — Reading the brief & repo setup

- **Date:** 2026-12-01
- **Tool:** Claude Code (CLI)
- **Led to commit:** "Add CLAUDE.md guidelines, ignore brief PDF and .idea" (this log file is referenced in the commit message)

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

**Outcome:** This log file was created and everything was committed.
