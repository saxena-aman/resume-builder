# LaTeX Formatting Rules

Critical reference for writing ATS-compatible LaTeX resume files. Violations cause literal characters to appear in the PDF or break ATS text extraction.

---

## The Golden Rule

**Never use Markdown syntax in `.tex` files.** Markdown renders as literal characters (`**`, `*`, `#`, `[`, `]`) in the compiled PDF. LaTeX has its own equivalents for everything Markdown can do.

---

## Markdown → LaTeX Equivalents

| Intent | Wrong (Markdown) | Correct (LaTeX) |
|--------|-----------------|----------------|
| Bold text | `**bold text**` | `\textbf{bold text}` |
| Italic text | `*italic*` or `_italic_` | `\textit{italic}` |
| Emphasis | `*emphasis*` | `\emph{emphasis}` |
| Section header | `# Section` | `\section{Section}` |
| Subsection | `## Subsection` | `\subsection{Subsection}` |
| Hyperlink | `[text](url)` | `\href{url}{text}` |
| Bullet list | `* item` or `- item` | `\begin{itemize} \item text \end{itemize}` |
| Numbered list | `1. item` | `\begin{enumerate} \item text \end{enumerate}` |

---

## Custom Resume Commands

These commands are defined in `resume-openfont.cls`:

```latex
% Job experience heading
\resumeHeading{Job Title}{Company Name}{Location}{Date Range}
% Example:
\resumeHeading{Software Engineer}{\href{https://company.com}{Company}}{City, Country}{Jan 2023 – Dec 2024}

% Education heading
\educationHeading{Degree}{Institution}{Location}{Date Range}
% Example:
\educationHeading{Bachelor of Computer Science}{University of Melbourne}{Melbourne, AU}{2019 – 2022}

% Project heading (3 args: name, URL or context, technologies)
\projectHeading{Project Name}{https://github.com/...}{Python, Docker, PostgreSQL}{}
% (4th arg is usually empty)

% Custom bullet environment (tighter spacing than standard itemize)
\begin{bullets}
    \item First bullet point
    \item Second bullet point
\end{bullets}

% Section spacing — use after every major section
\sectionsep

% Skills table item
\singleItem{\textbf{Category Label:}}{Skill 1, Skill 2, Skill 3}
```

---

## Prohibited Elements (ATS-Incompatible)

Remove or replace all of these before generating the final PDF:

| Element | Why prohibited | Replacement |
|---------|---------------|------------|
| `\hl{text}` | Soul package highlighting — ATS strips highlighted text | `\textbf{text}` or plain text |
| `\begin{tabular}` with merged cells | ATS cannot parse complex table structures | Simple bullet lists |
| Multi-column layouts | ATS reads left-to-right, merges columns incorrectly | Single-column only |
| Text boxes / `minipage` for content | Text inside boxes is often not extracted | Inline text |
| Images (`\includegraphics`) | ATS cannot read image content | Remove or use text |
| Content in `\fancyhead` or `\fancyfoot` | ATS often ignores headers/footers | Move to main body |
| `\color{...}` on important text | Coloured text may not be extracted | `\textbf{}` or plain |

**Scan the entire document for `\hl{` before finalising.** Replace every instance.

---

## Required ATS Elements

These must be present for strong ATS compatibility:

```latex
% Name and contact at the very top
\Huge \scshape \latoRegular{Full Name} \\
\small \textbf{Role Title} \\
\href{mailto:email@example.com}{email@example.com} ...

% Standard section headers (ATS recognises these exact strings)
\section{Professional Summary}
\section{Work Experience}
\section{Skills}
\section{Education}
\section{Certifications}
\section{Projects}   % optional

% Date format: MMM YYYY – MMM YYYY (en-dash, not hyphen)
% Correct:
Mar 2023 – Nov 2025
% Wrong:
03/2023 - 11/2025
March 2023 to November 2025
```

---

## Special Character Escaping

LaTeX has reserved characters that must be escaped when used as text:

| Character | Escaped | Notes |
|-----------|---------|-------|
| `&` | `\&` | Very common — escape in company names, tech stacks |
| `%` | `\%` | Common in quantified bullets ("reduced by 40\%") |
| `$` | `\$` | Cost metrics |
| `#` | `\#` | Rarely needed |
| `_` | `\_` | Used in technical terms: `my\_variable` |
| `{` | `\{` | Rare |
| `}` | `\}` | Rare |
| `~` | `\textasciitilde` | Rare |
| `^` | `\textasciicircum` | Rare |
| `\` | `\textbackslash` | Rare |

**Most common mistakes:**
```latex
% Wrong:
Reduced costs by 40% and improved throughput by 2x
Worked with C&C Systems and REST APIs

% Correct:
Reduced costs by 40\% and improved throughput by 2$\times$
Worked with C\&C Systems and REST APIs
```

---

## Document Structure Template

Every company-specific resume must follow this structure:

```latex
\documentclass[]{resume-openfont}
\usepackage{hyperref}
\pagestyle{fancy}
\resetHeaderAndFooter

%---------- Profile header commands ----------
\newcommand{\yourName}{Full Name}
\newcommand{\yourEmail}{email@example.com}
\newcommand{\yourPhone}{+XX XXXXXXXXXX}
\newcommand{\githubUserName}{github-handle}
\newcommand{\linkedInUserName}{linkedin-handle}
% Add website if available:
% \newcommand{\yourWebsite}{Portfolio}
% \newcommand{\yourWebsiteLink}{https://...}

\begin{document}

%---------- Header ----------
\begin{center}
    \Huge \scshape \latoRegular{\yourName} \\ \vspace{1pt}
    \small \textbf{Role Title | Key Technology 1, Key Technology 2} \\ \vspace{2pt}
    \small \href{mailto:\yourEmail}{\underline{\yourEmail}} $|$
    \href{https://linkedin.com/in/\linkedInUserName}{\underline{LinkedIn}} $|$
    \href{https://github.com/\githubUserName}{\underline{GitHub}}
\end{center}

%---------- Professional Summary ----------
\section{Professional Summary}
[3–4 sentence summary tailored to the JD role]
\sectionsep

%---------- Skills ----------
\section{Skills}
\begin{skillList}
    \singleItem{\textbf{Most Relevant Category:}}{Skill 1, Skill 2, Skill 3}
    \\
    \singleItem{\textbf{Second Category:}}{Skill 4, Skill 5}
\end{skillList}
\sectionsep

%---------- Certifications ----------
\section{Certifications}
\begin{itemize}
    \item \textbf{Certification Name}, Year
\end{itemize}
\sectionsep

%---------- Work Experience ----------
\section{Work Experience}

\resumeHeading{Job Title}{\href{https://company.com}{Company Name}}{Location}{MMM YYYY – MMM YYYY}{}
\begin{bullets}
    \item [Bullet 1 — STAR-K format with quantified result]
    \item [Bullet 2]
\end{bullets}
\sectionsep

%---------- Projects (optional) ----------
\section{Projects}
\projectHeading{Project Name}{https://github.com/...}{Technologies}{}
\begin{bullets}
    \item [Project bullet]
\end{bullets}
\sectionsep

%---------- Education ----------
\section{Education}
\educationHeading{Degree}{Institution}{Location}{MMM YYYY – MMM YYYY}
\sectionsep

\end{document}
```

---

## Name Extraction Patterns (for `.tex` files)

When extracting the candidate's name from a `.tex` master resume, look for these patterns:

```latex
% Pattern 1: Named command definition (most common)
\newcommand{\yourName}{Aman Saxena}
% → Extract: "Aman Saxena"

% Pattern 2: Direct use in header
\Huge \scshape \latoRegular{Jane Smith} \\
% → Extract: "Jane Smith"

% Pattern 3: Variable reference in header
\Huge \scshape \latoRegular{\yourName} \\
% → Backtrack to \newcommand{\yourName}{...} definition

% Pattern 4: tabularx-based header
\begin{tabularx}{\textwidth}{lXr}
    \Huge{John Doe} & ...
% → Extract first argument after \Huge{
```

---

## LaTeX Integrity Checks

Before calling `make build`, verify:

1. **Balanced braces** — every `{` has a matching `}`
2. **Closed environments** — every `\begin{X}` has a matching `\end{X}`
3. **No orphaned commands** — no `\resumeHeading` without all 4 arguments
4. **No `\hl{` remaining** in the document
5. **No Markdown syntax** (`**`, `*item`, `# header`, `[text](url)`)
6. **Dates use en-dash** (`–` not `-` between date ranges): `Mar 2023 – Nov 2025`

**Quick scan command:**
```bash
grep -n '\\hl{' resume.tex            # should return nothing
grep -n '\*\*' resume.tex             # should return nothing
grep -n '^\* ' resume.tex             # should return nothing
grep -n '\[.*\](http' resume.tex      # should return nothing
```

---

## Compiling

The project uses **xelatex** (not pdflatex) because of custom Lato and Raleway TrueType font families. Running `pdflatex` will fail with font errors.

```bash
# Correct (via Makefile — recommended):
cd CompanyName_Role && make build

# Direct docker command (alternative):
docker run --rm -v $(pwd):/data texlive/texlive:latest xelatex -interaction=nonstopmode <Name>_Resume.tex

# Never use pdflatex:
# pdflatex resume.tex  ← WRONG, will fail on fonts
```
