---
name: resume-builder
description: Build a tailored resume and cover letter for a job application, then
  score ATS compatibility. This skill should be used whenever the user provides a
  job description (JD), job posting, or JD URL, or says anything like "apply for",
  "prepare my resume for", "tailor my resume", "make a resume for [company]", "ATS
  score my resume", or "build a cover letter". Accepts resume input as .tex, .pdf,
  or .docx. Works for any user — the candidate's name is extracted from their resume
  and used for all output filenames (e.g. Aman_Resume.pdf, Jane_Resume.pdf). Also
  triggers when the user asks to check ATS compatibility of an existing tailored resume.
---

# Resume Builder

End-to-end skill for tailoring a resume and cover letter to a specific job description, compiling PDFs via Docker/xelatex, and scoring ATS compatibility.

## Quick Reference

- Master resume: any `.tex`, `.pdf`, or `.docx` the user points you to
- Output naming: `<FirstName>_Resume.tex / .pdf` and `Cover_Letter.tex / .pdf`
- Company directory naming: `CompanyName_Role` (e.g. `Stripe_BackendEngineer`)
- Build pipeline: Docker + xelatex (see `assets/` for all required files)
- ATS scoring: `scripts/ats_score.py --resume <path> --jd <path>`
- Full tailoring strategy: `references/ats-optimization.md`
- LaTeX syntax rules: `references/latex-rules.md`

---

## Step 0: Environment Check

Before doing any work, verify:

1. Docker is running — `docker info` should succeed
2. The user's Master Resume file exists and is readable
3. Ask for the JD if not already provided

If Docker is not available, warn the user and offer to tailor the `.tex` file only (skip PDF compilation).

---

## Step 1: Accept Inputs

Collect two things:

**Master Resume** — the user's base resume file. Accepted formats:
- `.tex` — read directly with the Read tool
- `.pdf` — extract text with `pdftotext` (requires `poppler`: `brew install poppler` on macOS) or `pandoc`
- `.docx` — extract text with `pandoc` or `python-docx`

If the user has not provided a resume path, ask: "What is the path to your master resume file?"

**Job Description** — accepted as:
- Pasted text (in the conversation)
- A file path (`.txt`, `.pdf`)
- A URL — use WebFetch to retrieve the page body

---

## Step 2: Extract Candidate Name

Parse the Master Resume to find the candidate's full name. Use this to derive the output filename prefix (`<FirstName>`).

**For `.tex` files**, look for these patterns in order:
1. `\newcommand{\yourName}{Full Name}` — extract the value
2. `\yourName` used inside `\Huge \scshape` or `\begin{center}` block — backtrack to its definition
3. First `\Huge` or `\scshape` text block at the top of the document
4. Any `\textbf{Full Name}` appearing as the very first content line

**For `.pdf` / `.docx` files**, the candidate name is almost always the largest/first prominent text element at the top of the document. Extract the first non-blank line from the extracted text.

**Derive output prefix:**
- Take the first word of the full name
- Replace spaces/special chars with underscores
- Example: `Aman Saxena` → `Aman`, output files: `Aman_Resume.tex`, `Aman_Resume.pdf`
- Example: `Jane Smith` → `Jane`, output files: `Jane_Resume.tex`, `Jane_Resume.pdf`

Confirm with the user: "I'll name your output files `<FirstName>_Resume.pdf` — does that look right?"

---

## Step 3: Analyse the JD

Extract and document the following from the JD:

**Identity:**
- Company name (exact spelling — used for folder creation)
- Role title (exact — used in resume summary and cover letter)
- Location / remote status

**ATS Keywords (most important):**
- Critical keywords (mentioned 3+ times): target 2-3 appearances in resume
- Important keywords (mentioned 2 times): target 1-2 appearances
- Supporting keywords (mentioned once): integrate where natural
- Map acronyms to full forms: e.g. `CI/CD` → `Continuous Integration/Continuous Deployment`

**Technical requirements:**
- Required skills (must-have) vs preferred skills (nice-to-have)
- Technologies, frameworks, platforms, tools

**Responsibilities and focus areas** — used to rewrite bullets and summary

**Cultural signals** — used in cover letter personalisation

---

## Step 4: Scaffold the Company Directory

Derive the directory name from the JD analysis:
- Format: `CompanyName_RoleTitle` using PascalCase or underscores, no spaces
- Examples: `Stripe_BackendEngineer`, `Canva_SeniorSoftwareEngineer`

Create the directory and copy all required build files into it.

**If working inside an existing project that already has the build files** (Makefile, Dockerfile, docker-compose.yml, .cls, .sty, fonts/), run from the project root:
```bash
make new COMPANY=CompanyName_Role
```
This copies everything automatically.

**If setting up from scratch** (no existing project), copy from the skill's `assets/` directory:
```bash
mkdir -p CompanyName_Role/fonts
cp <skill-assets>/Makefile <skill-assets>/Dockerfile <skill-assets>/docker-compose.yml CompanyName_Role/
cp <skill-assets>/resume-openfont.cls <skill-assets>/lato-font.sty <skill-assets>/raleway-font.sty <skill-assets>/font-color.sty CompanyName_Role/
cp -r <skill-assets>/fonts/. CompanyName_Role/fonts/
```

Then copy the Master Resume and Cover Letter into the new directory:
```bash
cp <master-resume-path> CompanyName_Role/<FirstName>_Resume.tex
cp <cover-letter-path> CompanyName_Role/Cover_Letter.tex   # if available
```

If no cover letter template exists, create one from scratch in Step 6.

---

## Step 5: Tailor the Resume

Read `references/ats-optimization.md` for the full strategy. Key rules summarised here:

**Always start from the Master Resume** — never copy from a previous company folder.

**Professional Summary:**
- Lead with the exact JD role title (not a generic one)
- Pack the top 3 JD keywords into the first two sentences
- Include at least one quantified achievement
- 3–4 sentences maximum
- Remove all `\hl{}` highlighting — replace with `\textbf{}` or plain text

**Work Experience Bullets:**
- Use the STAR-K formula: Situation (brief) → Task → Action (JD verbs) → Result (number) → Keyword
- Lead every bullet with an action verb that matches JD vocabulary exactly
- Quantify every bullet: %, time saved, scale (requests/day), cost impact
- Rate each existing bullet 1–10 for JD relevance; drop bullets scoring 1–4 if space is tight
- Integrate top 5 JD keywords 2–3 times each across the resume naturally

**Skills Section:**
- Reorder categories so the most JD-relevant category appears first
- Within each category, list JD-required skills before nice-to-have
- Use JD's exact terminology (`PostgreSQL` not `Postgres`, `Kubernetes` not `K8s`)
- Add any JD skills the candidate genuinely has but hasn't listed yet

**Sections to check:**
- Remove or replace all `\hl{}` highlighting (ATS-incompatible)
- Keep `\textbf{}`, `\textit{}`, `\href{}{}` — these are LaTeX-safe
- Dates format: `MMM YYYY – MMM YYYY`

**CRITICAL: LaTeX syntax only** — see `references/latex-rules.md`. Never write `**bold**`, `*italic*`, or `# Header` — these render as literal characters in the PDF.

Write the tailored resume to `CompanyName_Role/<FirstName>_Resume.tex`.

---

## Step 6: Tailor the Cover Letter

Write the tailored cover letter to `CompanyName_Role/Cover_Letter.tex`.

**Structure:**
1. Opening paragraph — name the role + company, lead with strongest matching credential, show company knowledge (use a detail from the JD / company mission)
2. Body paragraph 1 — match top 2-3 JD requirements to specific achievements (with numbers)
3. Body paragraph 2 — address culture fit, one additional relevant experience, or a gap mitigation
4. Closing — clear call to action, professional sign-off

**Cover letter LaTeX rules:**
- Same LaTeX formatting rules apply as the resume
- Use `\today` for the date or hardcode `Month DD, YYYY`
- Address to the hiring manager by name if available in the JD; otherwise use "Hiring Manager"
- Keep to one page

---

## Step 7: Compile PDFs

Run from **inside** the company directory (critical — docker-compose mounts the current directory):

```bash
cd CompanyName_Role
make build
```

The `make build` target in the assets Makefile:
1. Auto-detects `*_Resume.tex` in the current directory
2. Builds the Docker image (xelatex + TeX Live)
3. Compiles `<FirstName>_Resume.tex` → `<FirstName>_Resume.pdf`
4. Compiles `Cover_Letter.tex` → `Cover_Letter.pdf`

**If compilation fails:**
- Read the `.log` file for the first `! ` error line
- Common fixes: escaped special characters (`&` → `\&`, `%` → `\%`, `_` → `\_`), unclosed braces, missing `\end{bullets}`
- Fix the `.tex` file and re-run `make build`

After successful compilation, confirm both PDFs exist:
```bash
ls -lh CompanyName_Role/*.pdf
```

---

## Step 8: ATS Score

Run the ATS scoring script against the tailored resume and the JD text.

**Save the JD to a temp file first:**
```bash
cat > /tmp/jd.txt << 'EOF'
<paste JD text here>
EOF
```

**Run the scorer:**
```bash
python3 <skill-path>/scripts/ats_score.py \
  --resume CompanyName_Role/<FirstName>_Resume.tex \
  --jd /tmp/jd.txt
```

The script outputs a report covering:
- Overall ATS score (0–100)
- Keyword coverage (matched / total JD keywords)
- Quantified bullet count
- Section completeness check
- Format compliance check
- Top 10 matched keywords
- Top 10 missing keywords
- 3–5 actionable improvement suggestions

**Target score:** 75+ for a strong application. If below 75, address the top missing keywords and re-score.

---

## Step 9: Final Delivery

Present a summary to the user:

```
✅ Resume Builder Complete
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Company:     <Company>
Role:        <Role Title>
Directory:   <CompanyName_Role>/
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Files:
  <FirstName>_Resume.pdf    ✅
  Cover_Letter.pdf          ✅
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ATS Score:   82/100  (Strong)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Top Keywords Matched:
  Python, Golang, AWS, Docker, CI/CD ...
Missing Keywords to Consider:
  Terraform, gRPC ...
```

Then show the full ATS report output.

---

## Input Format Handling Reference

| Format | How to read |
|--------|-------------|
| `.tex` | Read tool directly |
| `.pdf` (resume) | `pdftotext resume.pdf -` or `pandoc resume.pdf -t plain` |
| `.docx` | `pandoc resume.docx -t plain` or `python3 -c "import docx; ..."` |
| JD as pasted text | Use directly |
| JD as `.txt` | Read tool directly |
| JD as `.pdf` | `pdftotext jd.pdf -` |
| JD as URL | WebFetch tool |

For `.pdf` and `.docx` resume inputs: extract content as **context** to inform tailoring decisions, but always write the output in LaTeX using the `.tex` master as the structural template. Never skip starting from the master — the LaTeX structure (commands, environments, fonts) must be preserved.
