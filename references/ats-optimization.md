# ATS Optimization Reference

Comprehensive strategy guide for tailoring a resume to maximize ATS (Applicant Tracking System) pass-through rate.

---

## ATS Scoring Model

Use this 4-component model to calculate a baseline score before tailoring and a target score after:

### Component 1: Keyword Match Score (40 points)

Extract 20–30 critical keywords from the JD (skills, tools, technologies, responsibilities, action verbs).

Count how many appear in the resume (exact match, case-insensitive).

```
Score = (Matched keywords / Total JD keywords) × 40
Target: 28+ / 40  (70% match rate)
```

**Keyword tiers:**
| Tier | JD frequency | Resume target | Notes |
|------|-------------|---------------|-------|
| Critical | 3+ mentions | 2–3 appearances | First 1/3 of resume preferred |
| Important | 2 mentions | 1–2 appearances | Spread across sections |
| Supporting | 1 mention | 1 appearance | Where natural |

### Component 2: Experience Relevance Score (30 points)

Rate each work experience bullet 0–10 for alignment with the JD.

Weight most recent role 2× compared to older roles.

```
Score = Weighted average of bullet scores × 3
Target: 21+ / 30  (7.0 average bullet rating)
```

**Rating guide:**
- 9–10: Directly mirrors a JD responsibility, uses JD keywords, has quantified result
- 7–8: Related to JD requirements, can be enhanced with JD vocabulary
- 5–6: Tangentially relevant, needs significant rewrite to connect
- 3–4: Weak connection, consider removing or deprioritising
- 1–2: Not relevant — remove if space is needed

### Component 3: Skills Coverage Score (20 points)

Count required skills present vs total required in JD. Count preferred skills similarly.

```
Score = (Required skills present × 2 + Preferred skills present) 
        ÷ (Total required × 2 + Total preferred) × 20
Target: 18+ / 20  (90% required, 60% preferred)
```

### Component 4: Format Compliance Score (10 points)

| Check | Points |
|-------|--------|
| Standard section headers present | 2.5 |
| No tables, columns, or graphics | 2.5 |
| Consistent, clean bullet points | 2.5 |
| No text boxes, no content in headers/footers | 2.5 |

**Total target: 75+ / 100** (Good — likely to pass)
- 90–100: Excellent
- 75–89: Good  
- 60–74: Fair — needs improvement
- <60: Poor — major revision needed

**Target after tailoring:** Baseline + 15–25 points

---

## Keyword Strategy

### Extraction Methodology

From the JD, build three lists:

1. **Technical keywords** — languages, frameworks, tools, platforms, databases
2. **Responsibility keywords** — action verbs, domain terms (`incident response`, `root cause analysis`, `data ingestion`)
3. **Soft/cultural keywords** — `cross-functional`, `collaborative`, `customer-facing`

Also extract:
- Acronyms and their full forms (`CI/CD`, `REST`, `SLA`, `MTTR`)
- Exact product/service names (`AWS Lambda`, `Google Cloud Run`, `GitHub Actions`)
- Certifications mentioned (`AWS Solutions Architect`, `GCP ACE`)

### Integration Rules

1. **Exact match over synonyms** — ATS matches literal strings. JD says "Kubernetes", use "Kubernetes" not "K8s". JD says "PostgreSQL", use "PostgreSQL" not "Postgres".

2. **Acronym + full form on first use** — `CI/CD (Continuous Integration/Continuous Deployment)`. After that, use whichever the JD uses most.

3. **Density without stuffing** — top 5 keywords should appear 2–3 times naturally. Do not repeat in a list format; weave into sentences.

4. **Placement priority:**
   - Professional Summary (first 1/3 of resume, highest ATS weight)
   - Skills section (direct keyword bank)
   - Most recent job bullets (higher weight than older roles)
   - Project bullets (supporting evidence)

5. **Do not use highlighting** — `\hl{}` is ATS-incompatible. Replace with `\textbf{}` or plain text.

---

## Experience Prioritization Matrix

For each bullet across all jobs, assign:
- **Relevance score** (1–10, using the rating guide above)
- **Action** — Keep / Enhance / Modify / Remove

**Scoring by action:**

| Score | Action | What to do |
|-------|--------|------------|
| 9–10 | Keep + Feature | Keep at top of bullet list, add JD keywords if missing |
| 7–8 | Enhance | Add JD action verb, add/improve quantification, insert 1–2 JD keywords |
| 5–6 | Modify | Rewrite to reframe the work in JD language, quantify if not already |
| 3–4 | Deprioritise | Move to bottom of list or condense; remove if space needed |
| 1–2 | Remove | Delete; replace with a stronger, JD-relevant bullet if possible |

**Prioritization example:**

For a DevOps Engineer JD:
- "Built CI/CD pipelines reducing deployment time by 60%" → 10/10 Keep + Feature
- "Managed Docker containers for microservices" → 8/10 Enhance (add Kubernetes, IaC terms)
- "Wrote SQL queries for reporting" → 4/10 Deprioritise (keep only if space allows)
- "Organised team social events" → 1/10 Remove

---

## Bullet Writing Formula (STAR-K)

Every bullet should follow this structure:

**S**ituation (optional, 1–3 words) → **T**ask → **A**ction (JD verb) → **R**esult (number) → **K**eyword

```
[Action verb matching JD] + [what you built/did] + [using JD technology/keyword]
+ [quantified result: %, time, scale, cost]
```

**Examples:**

Good:
```
Engineered automated CI/CD pipelines using GitHub Actions and Terraform, 
reducing deployment frequency from weekly to daily and cutting release 
lead time by 60% across 12 microservices.
```

Good:
```
Designed Python-based ETL pipelines ingesting 2M+ daily records into 
PostgreSQL, improving data freshness from 24h to 15min and reducing 
query latency by 40% through query optimisation and indexing.
```

Bad (no quantification, no JD keywords):
```
Helped with deployment automation and worked on database improvements.
```

**Action verb bank by role type:**

- Backend/SWE: Designed, Architected, Engineered, Implemented, Developed, Built, Refactored, Optimised
- DevOps/SRE: Automated, Deployed, Provisioned, Containerised, Orchestrated, Monitored, Reduced (MTTR/incidents)
- Support/Solutions: Triaged, Diagnosed, Resolved, Escalated, Documented, Trained, Bridged
- Data: Ingested, Transformed, Aggregated, Modelled, Piplined, Analysed, Visualised
- AI/ML: Trained, Deployed, Fine-tuned, Integrated, Evaluated, Benchmarked

---

## Skills Section Strategy

### Reordering

Always put the most JD-relevant skill category **first** — ATS scans top-to-bottom and weights earlier content higher.

**Decision matrix:**
| JD emphasis | Lead category |
|-------------|--------------|
| Cloud/infrastructure | Cloud & DevOps |
| Backend/APIs | Backend & Systems Engineering |
| AI/ML | AI & Automation |
| Data/analytics | Databases & Data |
| Support/reliability | Support & Observability |

### Within-Category Ordering

Within each category, list skills in this order:
1. Skills explicitly required by JD (exact JD terms)
2. Skills preferred by JD
3. Related skills not in JD (supporting context)

### Adding vs Removing

**Add** skills if: the JD requires them AND the candidate genuinely has them (honesty first).

**Remove / de-emphasise** skills if: they're not in the JD AND space is constrained AND they don't serve as supporting context.

**Never invent skills** the candidate doesn't have.

---

## Professional Summary Rewrite Template

**Before (generic):**
```
Software Engineer with 3 years of experience in backend systems and cloud platforms.
```

**After (tailored to a specific JD):**
```
[JD Role Title] with [X] years of experience [top JD responsibility 1] and 
[top JD responsibility 2] using [JD keyword 1], [JD keyword 2], and [JD keyword 3]. 
[Strongest quantified achievement from work experience]. Proven [JD cultural value] 
in [industry/domain context].
```

**Rules:**
- Sentence 1: Role title match + years of experience + top 2 JD themes
- Sentence 2: Most impressive quantified result (or strongest differentiator)
- Sentence 3: Technical depth — 3–4 JD keywords in a natural phrase
- Sentence 4 (optional): Cultural/soft skills alignment
- Maximum 4 sentences, 60–80 words total
- Remove all `\hl{}` — replace with plain text or `\textbf{}`

---

## Cover Letter Strategy

### Opening Paragraph
- Name the exact role title and company
- Lead with the strongest credential match (1 sentence)
- Show company knowledge: reference the company's mission, product, or a specific JD detail
- Do not start with "I am writing to apply for..."

### Body Paragraph 1
- Match top 2–3 JD requirements to specific, quantified achievements
- Use `\textbf{}` for key results if needed
- Avoid repeating resume bullets verbatim — paraphrase or add context

### Body Paragraph 2
- Culture fit or unique differentiator
- Address any gap in qualifications constructively (frame as transferable skill)
- One additional relevant experience not covered in paragraph 1

### Closing
- Clear call to action ("I would welcome the opportunity to discuss...")
- Professional sign-off (Sincerely / Best regards)
- Do not include salary expectations unless asked

### Format Notes
- One page maximum
- Same font/style as resume for a professional application package feel
- Date in format: `Month DD, YYYY` or `\today`
- Recipient: `Dear [Name],` if known; `Dear Hiring Manager,` if not

---

## Quality Assurance Checklist

Before finalising the tailored resume:

**Keyword coverage:**
- [ ] Top 5 JD keywords appear 2–3 times each
- [ ] All must-have technical skills listed in Skills section
- [ ] Acronyms expanded on first use

**Quantification:**
- [ ] Every bullet has at least one number (%, time, scale, cost)
- [ ] No bullets start with "Responsible for" or "Worked on"
- [ ] Action verbs match JD vocabulary

**ATS formatting:**
- [ ] No `\hl{}` highlighting anywhere
- [ ] No Markdown syntax (`**`, `*`, `#`, `[text](url)`)
- [ ] All dates in `MMM YYYY – MMM YYYY` format
- [ ] Standard section headers: Professional Summary, Work Experience, Skills, Education, Certifications
- [ ] No images, tables, or multi-column layout

**LaTeX integrity:**
- [ ] Document compiles without errors
- [ ] All `\begin{}` have matching `\end{}`
- [ ] All `{` have matching `}`
- [ ] Custom commands intact: `\resumeHeading`, `\educationHeading`, `\projectHeading`
- [ ] `\sectionsep` used between sections

**ATS score:**
- [ ] Final score ≥ 75/100
- [ ] Top missing keywords addressed or acknowledged
