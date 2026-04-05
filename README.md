# resume-builder

A Claude Code skill that takes any resume and a job description, tailors the resume and cover letter, compiles PDFs via Docker/xelatex, and scores ATS compatibility — all in one command.

## What it does

1. Accepts your master resume in `.tex`, `.pdf`, or `.docx`
2. Extracts your name and uses it for all output files (`Aman_Resume.pdf`, `Jane_Resume.pdf`, etc.)
3. Accepts the job description as pasted text, a file, or a URL
4. Analyses the JD — extracts keywords, role title, company name, requirements
5. Creates a `CompanyName_Role/` directory with all build files
6. Tailors the resume with ATS keyword strategy, reordered skills, rewritten summary, quantified bullets
7. Writes a personalised cover letter
8. Compiles both PDFs via Docker + xelatex (no local LaTeX install needed)
9. Scores ATS compatibility (0–100) with matched/missing keywords and improvement suggestions

## Requirements

- [Claude Code](https://claude.ai/code) CLI
- [Docker](https://www.docker.com/) (for PDF compilation)
- Python 3 (for ATS scoring — stdlib only, no extra packages)

Optional for non-`.tex` resume inputs:
- `pdftotext` — `brew install poppler` (macOS) for `.pdf` resume input
- `pandoc` — `brew install pandoc` for `.docx` resume input

## Installation

```bash
# Clone into the Claude skills directory
git clone https://github.com/saxena-aman/resume-builder ~/.claude/skills/resume-builder
```

Or manually:

```bash
mkdir -p ~/.claude/skills
cp -r resume-builder ~/.claude/skills/resume-builder
```

Then reload skills in Claude Code:
```
/reload-plugins
```

## Usage

Trigger the skill by typing `/resume-builder` or naturally:

```
Tailor my resume for this job: [paste JD]
```

```
Apply for the Stripe Backend Engineer role — here's the JD: [paste or link]
```

```
ATS score my resume against this job description
```

Claude will walk through the full workflow and ask for any missing inputs (resume path, JD).

## Output structure

```
CompanyName_Role/
├── Aman_Resume.tex          ← tailored resume (LaTeX source)
├── Aman_Resume.pdf          ← compiled PDF
├── Cover_Letter.tex         ← tailored cover letter
├── Cover_Letter.pdf         ← compiled PDF
├── resume-openfont.cls      ← LaTeX class
├── lato-font.sty            ← font packages
├── raleway-font.sty
├── font-color.sty
├── Makefile
├── Dockerfile
├── docker-compose.yml
└── fonts/                   ← Lato + Raleway font files
```

## ATS Score Report

After tailoring, the skill runs `scripts/ats_score.py` and shows:

```
╔══════════════════════════════════════════════════╗
║             ATS COMPATIBILITY REPORT             ║
╠══════════════════════════════════════════════════╣
║  Overall Score: 82/100  ✅ Strong                ║
╠══════════════════════════════════════════════════╣
║  Component Scores                                ║
║  Keyword Match:               33.2 / 40         ║
║  Bullet Quality (exp. relevance): 24.0 / 30     ║
║  Skills Coverage:             16.8 / 20         ║
║  Format Compliance:           8.5 / 10          ║
╠══════════════════════════════════════════════════╣
║  TOP MATCHED KEYWORDS                            ║
║  Python, Golang, AWS, Docker, CI/CD, ...        ║
╠══════════════════════════════════════════════════╣
║  TOP MISSING KEYWORDS                            ║
║  Terraform, gRPC, ...                           ║
╠══════════════════════════════════════════════════╣
║  IMPROVEMENT SUGGESTIONS                         ║
║  1. Add "Terraform" to Skills section            ║
║  2. Mention "gRPC" in a work experience bullet   ║
╚══════════════════════════════════════════════════╝
```

**Score guide:**
- 90–100: Excellent
- 75–89: Strong — likely to pass ATS
- 60–74: Fair — needs improvement
- <60: Poor — significant revision needed

## Skill structure

```
resume-builder/
├── SKILL.md                     ← Claude skill definition + 9-step workflow
├── references/
│   ├── ats-optimization.md      ← keyword strategy, bullet formula, scoring model
│   └── latex-rules.md           ← LaTeX syntax rules (critical for ATS compliance)
├── scripts/
│   └── ats_score.py             ← ATS scorer (Python, stdlib only)
└── assets/
    ├── Makefile                 ← auto-detects *_Resume.tex, compiles both PDFs
    ├── Dockerfile               ← xelatex + TeX Live
    ├── docker-compose.yml
    ├── resume-openfont.cls      ← LaTeX document class
    ├── lato-font.sty
    ├── raleway-font.sty
    ├── font-color.sty
    └── fonts/                   ← Lato (.ttf) + Raleway (.otf) font families
```

## Running the ATS scorer standalone

```bash
# Score a tailored resume against a JD file
python3 scripts/ats_score.py --resume path/to/Name_Resume.tex --jd path/to/jd.txt

# Pass JD as inline text
python3 scripts/ats_score.py --resume path/to/Name_Resume.tex \
  --jd-text "We are looking for a Backend Engineer with Golang, AWS, Kubernetes..."
```

## LaTeX resume format

The skill uses a single-column LaTeX resume class (`resume-openfont.cls`) with Lato and Raleway fonts, compiled with `xelatex`. PDF compilation runs inside Docker — no local TeX Live installation required.

Key custom commands:

```latex
\resumeHeading{Job Title}{Company}{Location}{Date Range}
\educationHeading{Degree}{Institution}{Location}{Date Range}
\projectHeading{Name}{URL or context}{Technologies}{}
\begin{bullets} \item ... \end{bullets}
\sectionsep
```

## Notes

- The skill is generic — works for any candidate. It extracts your name from the resume and names all output files accordingly.
- Always tailors from your master resume, never from a previous company's folder.
- PDF compilation requires Docker. If Docker is unavailable, the skill will tailor the `.tex` files and skip compilation.
- The `\hl{}` highlight command is automatically flagged for removal before final PDF (it is ATS-incompatible).

## License

MIT
