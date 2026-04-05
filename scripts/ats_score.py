#!/usr/bin/env python3
"""
ATS Score Calculator for LaTeX resumes.

Usage:
    python3 ats_score.py --resume path/to/Resume.tex --jd path/to/jd.txt
    python3 ats_score.py --resume path/to/Resume.tex --jd-text "paste JD here"

Scores are based on the 4-component model from ats-optimization.md:
  - Keyword Match Score     (40 pts)
  - Experience Relevance    (30 pts) — approximated via bullet quality heuristics
  - Skills Coverage         (20 pts)
  - Format Compliance       (10 pts)
"""

import argparse
import re
import sys
from collections import Counter


# ---------------------------------------------------------------------------
# Common English stop words to ignore when extracting keywords
# ---------------------------------------------------------------------------
STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "as", "is", "was", "are", "were", "be",
    "been", "being", "have", "has", "had", "do", "does", "did", "will",
    "would", "could", "should", "may", "might", "shall", "can", "need",
    "must", "that", "this", "these", "those", "it", "its", "we", "our",
    "you", "your", "they", "their", "he", "she", "his", "her", "i", "my",
    "who", "which", "what", "when", "where", "how", "why", "not", "no",
    "so", "if", "then", "than", "into", "up", "out", "about", "over",
    "after", "before", "between", "through", "during", "including",
    "across", "within", "without", "use", "using", "used", "work",
    "working", "worked", "team", "teams", "role", "roles", "skills",
    "skill", "experience", "years", "year", "strong", "ability", "ability",
    "knowledge", "understanding", "familiarity", "proficiency", "excellent",
    "good", "great", "well", "also", "such", "new", "other", "more",
    "any", "all", "both", "each", "few", "more", "most", "other", "some",
    "such", "own", "same", "than", "too", "very", "just", "because",
    "while", "although", "however", "therefore", "thus", "hence",
}

# Strong action verbs — presence in bullet starts adds to bullet quality score
ACTION_VERBS = {
    "designed", "architected", "engineered", "implemented", "developed",
    "built", "created", "deployed", "automated", "optimised", "optimized",
    "improved", "reduced", "increased", "delivered", "led", "managed",
    "established", "integrated", "migrated", "refactored", "streamlined",
    "maintained", "monitored", "diagnosed", "resolved", "triaged",
    "analysed", "analyzed", "evaluated", "researched", "investigated",
    "configured", "provisioned", "orchestrated", "containerised",
    "containerized", "scaled", "launched", "shipped", "trained",
    "mentored", "collaborated", "coordinated", "documented", "authored",
    "presented", "drove", "spearheaded", "pioneered", "standardised",
    "standardized", "consolidated", "transformed", "accelerated",
}

# Required section headers for ATS compliance
REQUIRED_SECTIONS = [
    r"professional\s+summary|summary",
    r"work\s+experience|experience",
    r"skills|technical\s+skills",
    r"education",
    r"certifications?",
]


# ---------------------------------------------------------------------------
# LaTeX stripping
# ---------------------------------------------------------------------------

def strip_latex(text: str) -> str:
    """Remove LaTeX commands and return plain text."""
    # Remove comments
    text = re.sub(r'%.*$', '', text, flags=re.MULTILINE)
    # Remove \begin{...} and \end{...}
    text = re.sub(r'\\(begin|end)\{[^}]*\}', ' ', text)
    # Preserve content inside key commands
    text = re.sub(r'\\textbf\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\textit\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\emph\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\href\{[^}]*\}\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\underline\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\textbf\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\hl\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\uppercase\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\section\{([^}]*)\}', r'\1 ', text)
    text = re.sub(r'\\subsection\{([^}]*)\}', r'\1 ', text)
    # Remove remaining commands with arguments
    text = re.sub(r'\\[a-zA-Z]+(\{[^}]*\})+', ' ', text)
    # Remove remaining commands without arguments
    text = re.sub(r'\\[a-zA-Z]+\*?', ' ', text)
    # Remove remaining braces and special LaTeX chars
    text = re.sub(r'[{}\\]', ' ', text)
    # Collapse whitespace
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


# ---------------------------------------------------------------------------
# Keyword extraction
# ---------------------------------------------------------------------------

def extract_keywords(text: str, min_length: int = 3) -> list[str]:
    """
    Extract meaningful keywords from text.
    Returns lowercase tokens, filtered for stop words and min length.
    Also extracts common multi-word tech phrases.
    """
    text_lower = text.lower()

    # Multi-word tech phrases to treat as single keywords
    multi_word_patterns = [
        r'ci/cd', r'rest api', r'rest apis', r'machine learning', r'deep learning',
        r'natural language processing', r'nlp', r'cloud native', r'microservices',
        r'infrastructure as code', r'continuous integration', r'continuous deployment',
        r'continuous delivery', r'test driven', r'domain driven', r'event driven',
        r'root cause analysis', r'incident management', r'site reliability',
        r'data engineering', r'data pipeline', r'data ingestion', r'data warehouse',
        r'software development', r'software engineer', r'backend engineer',
        r'full stack', r'full-stack', r'front end', r'back end',
        r'devops engineer', r'platform engineer', r'cloud engineer',
        r'large language model', r'large language models', r'llm', r'llms',
        r'retrieval augmented generation', r'rag pipeline',
        r'openai api', r'langchain', r'vector database',
        r'aws lambda', r'google cloud', r'azure devops', r'github actions',
        r'kubernetes', r'docker compose', r'terraform', r'ansible',
        r'postgresql', r'sql server', r'mongodb', r'redis', r'elasticsearch',
        r'react\.?js', r'next\.?js', r'vue\.?js', r'node\.?js', r'typescript',
    ]

    found_phrases = set()
    for pattern in multi_word_patterns:
        matches = re.findall(pattern, text_lower)
        for m in matches:
            found_phrases.add(m.strip())

    # Single word tokens
    tokens = re.findall(r'[a-z][a-z0-9+#./\-]*[a-z0-9]|[a-z]{3,}', text_lower)
    single_words = [
        t for t in tokens
        if t not in STOP_WORDS
        and len(t) >= min_length
        and not t.isdigit()
    ]

    return list(found_phrases) + single_words


def keyword_frequency(text: str) -> Counter:
    """Return a Counter of keyword frequencies in text."""
    return Counter(extract_keywords(text))


# ---------------------------------------------------------------------------
# Resume-specific analysis
# ---------------------------------------------------------------------------

def count_quantified_bullets(tex_content: str) -> tuple[int, int]:
    """
    Count bullets with quantified results vs total bullets.
    Returns (quantified_count, total_count).
    """
    item_lines = re.findall(r'\\item\s+(.+?)(?=\\item|\\end\{|$)', tex_content, re.DOTALL)
    total = len(item_lines)
    quantified = 0
    # A bullet is "quantified" if it contains a number (with optional % or x)
    number_pattern = re.compile(r'\d+[\.,]?\d*\s*(%|x|\$|k\b|M\b|B\b|ms\b|s\b|min\b|hr\b|hours\b|days\b|users\b|req)', re.IGNORECASE)
    plain_number = re.compile(r'\b\d{2,}\b')  # 2+ digit numbers also count
    for line in item_lines:
        if number_pattern.search(line) or plain_number.search(line):
            quantified += 1
    return quantified, total


def check_action_verbs(tex_content: str) -> tuple[int, int]:
    """
    Check how many bullet points start with a strong action verb.
    Returns (action_verb_bullets, total_bullets).
    """
    item_lines = re.findall(r'\\item\s+([a-zA-Z]+)', tex_content)
    total = len(item_lines)
    with_verbs = sum(
        1 for line in item_lines
        if line.lower() in ACTION_VERBS
    )
    return with_verbs, total


def check_sections(tex_content: str) -> tuple[int, list[str]]:
    """
    Check for presence of required ATS sections.
    Returns (found_count, missing_list).
    """
    plain = strip_latex(tex_content).lower()
    missing = []
    found = 0
    for pattern in REQUIRED_SECTIONS:
        if re.search(pattern, plain):
            found += 1
        else:
            # Human-readable name for report
            missing.append(pattern.replace(r'\s+', ' ').replace('?', '').split('|')[0].strip())
    return found, missing


def check_hl_remaining(tex_content: str) -> int:
    """Return count of \\hl{ occurrences (should be 0)."""
    return len(re.findall(r'\\hl\{', tex_content))


def check_markdown_syntax(tex_content: str) -> list[str]:
    """Return list of Markdown violations found."""
    violations = []
    if re.search(r'\*\*[^*]+\*\*', tex_content):
        violations.append("Markdown bold (**text**) found — use \\textbf{}")
    if re.search(r'(?<!\*)\*[^*\n]+\*(?!\*)', tex_content):
        violations.append("Markdown italic (*text*) found — use \\textit{}")
    if re.search(r'^\s*#\s+\w', tex_content, re.MULTILINE):
        violations.append("Markdown header (# text) found — use \\section{}")
    if re.search(r'\[[^\]]+\]\(https?://', tex_content):
        violations.append("Markdown link ([text](url)) found — use \\href{url}{text}")
    if re.search(r'^\s*\*\s+\w', tex_content, re.MULTILINE):
        violations.append("Markdown bullet (* item) found — use \\item inside \\begin{bullets}")
    return violations


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def compute_keyword_score(resume_text: str, jd_text: str) -> tuple[float, list[str], list[str]]:
    """
    Compute keyword match score (max 40).
    Returns (score, matched_keywords, missing_keywords).
    """
    jd_freq = keyword_frequency(jd_text)
    # Focus on JD keywords that appear 2+ times (more significant)
    significant_jd_kws = {kw for kw, cnt in jd_freq.items() if cnt >= 2}
    # Also include single-occurrence keywords with length 4+
    all_jd_kws = {kw for kw in jd_freq if len(kw) >= 4}

    resume_text_lower = resume_text.lower()
    matched = [kw for kw in all_jd_kws if kw in resume_text_lower]
    missing = [kw for kw in all_jd_kws if kw not in resume_text_lower]

    # Weight: significant keywords count more
    sig_matched = [kw for kw in significant_jd_kws if kw in resume_text_lower]
    sig_missing = [kw for kw in significant_jd_kws if kw not in resume_text_lower]

    if not all_jd_kws:
        return 0.0, [], []

    raw_rate = len(matched) / len(all_jd_kws)
    # Boost slightly for matching significant keywords
    sig_rate = len(sig_matched) / max(len(significant_jd_kws), 1)
    blended_rate = raw_rate * 0.6 + sig_rate * 0.4
    score = min(40.0, blended_rate * 40)

    # Sort for report: significant missing first
    sig_miss_set = set(sig_missing)
    missing_sorted = sorted(missing, key=lambda k: (0 if k in sig_miss_set else 1, k))
    matched_sorted = sorted(matched, key=lambda k: (0 if k in set(sig_matched) else 1, k))

    return round(score, 1), matched_sorted[:20], missing_sorted[:20]


def compute_bullet_quality_score(tex_content: str) -> tuple[float, dict]:
    """
    Approximate experience relevance score (max 30) using bullet quality heuristics.
    """
    q_count, q_total = count_quantified_bullets(tex_content)
    v_count, v_total = check_action_verbs(tex_content)

    if q_total == 0:
        return 0.0, {"quantified": (0, 0), "action_verbs": (0, 0)}

    quantification_rate = q_count / q_total
    verb_rate = v_count / max(v_total, 1)

    # Weighted: quantification is more important for ATS
    quality_rate = quantification_rate * 0.7 + verb_rate * 0.3
    score = min(30.0, quality_rate * 30)

    return round(score, 1), {
        "quantified": (q_count, q_total),
        "action_verbs": (v_count, v_total),
    }


def compute_skills_score(resume_text: str, jd_text: str) -> tuple[float, dict]:
    """
    Approximate skills coverage score (max 20).
    """
    jd_freq = keyword_frequency(jd_text)
    # Proxy: keywords in JD with freq >= 2 treated as "required"
    required = {kw for kw, cnt in jd_freq.items() if cnt >= 2 and len(kw) >= 3}
    preferred = {kw for kw, cnt in jd_freq.items() if cnt == 1 and len(kw) >= 4}

    resume_lower = resume_text.lower()
    req_found = sum(1 for kw in required if kw in resume_lower)
    pref_found = sum(1 for kw in preferred if kw in resume_lower)

    if not required and not preferred:
        return 20.0, {}

    total_weight = len(required) * 2 + len(preferred)
    if total_weight == 0:
        return 20.0, {}

    achieved = req_found * 2 + pref_found
    score = min(20.0, (achieved / total_weight) * 20)

    return round(score, 1), {
        "required": (req_found, len(required)),
        "preferred": (pref_found, len(preferred)),
    }


def compute_format_score(tex_content: str) -> tuple[float, dict]:
    """
    Format compliance score (max 10).
    """
    sections_found, sections_missing = check_sections(tex_content)
    hl_count = check_hl_remaining(tex_content)
    md_violations = check_markdown_syntax(tex_content)

    score = 10.0
    penalties = {}

    # Sections check: 2.5 points
    section_score = (sections_found / len(REQUIRED_SECTIONS)) * 2.5
    if sections_missing:
        penalties["missing_sections"] = sections_missing
        score -= (2.5 - section_score)

    # No highlighting: 2.5 points
    if hl_count > 0:
        deduction = min(2.5, hl_count * 0.5)
        score -= deduction
        penalties["hl_remaining"] = hl_count

    # No markdown: 2.5 points
    if md_violations:
        deduction = min(2.5, len(md_violations) * 0.8)
        score -= deduction
        penalties["markdown_violations"] = md_violations

    # Structure check — look for \begin{document} and contact info heuristic: 2.5 points
    if r'\begin{document}' not in tex_content:
        score -= 2.5
        penalties["no_document_environment"] = True

    return max(0.0, round(score, 1)), penalties


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------

def rating_label(score: float) -> str:
    if score >= 90:
        return "Excellent"
    elif score >= 75:
        return "Strong"
    elif score >= 60:
        return "Fair"
    else:
        return "Needs Work"


def rating_emoji(score: float) -> str:
    if score >= 75:
        return "✅"
    elif score >= 60:
        return "⚠️ "
    else:
        return "❌"


def generate_suggestions(
    missing_keywords: list[str],
    bullet_stats: dict,
    format_penalties: dict,
    total_score: float,
) -> list[str]:
    suggestions = []

    # Missing keywords
    if missing_keywords:
        top_missing = missing_keywords[:3]
        suggestions.append(
            f"Add missing keywords to Skills or bullets: {', '.join(top_missing)}"
        )

    # Quantification
    q, total = bullet_stats.get("quantified", (0, 1))
    if total > 0 and q / total < 0.8:
        suggestions.append(
            f"Only {q}/{total} bullets are quantified — add numbers/percentages to remaining bullets"
        )

    # Action verbs
    v, vt = bullet_stats.get("action_verbs", (0, 1))
    if vt > 0 and v / vt < 0.7:
        suggestions.append(
            "Start more bullets with strong action verbs (Engineered, Designed, Automated, Reduced...)"
        )

    # Highlighting
    if format_penalties.get("hl_remaining"):
        hl = format_penalties["hl_remaining"]
        suggestions.append(
            f"Remove {hl} remaining \\hl{{}} highlight(s) — replace with \\textbf{{}} or plain text"
        )

    # Markdown violations
    if format_penalties.get("markdown_violations"):
        suggestions.append(
            "Fix Markdown syntax violations — convert to LaTeX equivalents (see latex-rules.md)"
        )

    # Missing sections
    if format_penalties.get("missing_sections"):
        ms = format_penalties["missing_sections"]
        suggestions.append(
            f"Add missing ATS sections: {', '.join(ms)}"
        )

    if not suggestions:
        suggestions.append("Resume looks well-optimised! Review missing keywords above for any final tweaks.")

    return suggestions[:5]


def print_report(
    kw_score: float,
    bullet_score: float,
    skills_score: float,
    format_score: float,
    matched: list[str],
    missing: list[str],
    bullet_stats: dict,
    skills_stats: dict,
    format_penalties: dict,
) -> None:
    total = kw_score + bullet_score + skills_score + format_score
    label = rating_label(total)
    emoji = rating_emoji(total)

    q_count, q_total = bullet_stats.get("quantified", (0, 0))
    v_count, v_total = bullet_stats.get("action_verbs", (0, 0))
    req_found, req_total = skills_stats.get("required", (0, 0))
    pref_found, pref_total = skills_stats.get("preferred", (0, 0))

    top_matched = matched[:10]
    top_missing = missing[:10]

    w = 50
    sep = "═" * w
    thin = "─" * w

    print(f"\n╔{sep}╗")
    print(f"║{'ATS COMPATIBILITY REPORT':^{w}}║")
    print(f"╠{sep}╣")
    print(f"║  Overall Score: {total:.0f}/100  {emoji} {label:<{w - 28}}║")
    print(f"╠{sep}╣")
    print(f"║  {'Component Scores':<{w - 2}}║")
    print(f"║  {'Keyword Match:':<28} {kw_score:.1f} / 40{'':<{w - 41}}║")
    print(f"║  {'Bullet Quality (exp. relevance):':<28} {bullet_score:.1f} / 30  [{q_count}/{q_total} quantified, {v_count}/{v_total} action verbs]{'':>{max(0, w - 73)}}║")
    print(f"║  {'Skills Coverage:':<28} {skills_score:.1f} / 20  [required {req_found}/{req_total}, preferred {pref_found}/{pref_total}]{'':>{max(0, w - 76)}}║")
    print(f"║  {'Format Compliance:':<28} {format_score:.1f} / 10{'':<{w - 41}}║")
    print(f"╠{sep}╣")

    if top_matched:
        matched_str = ", ".join(top_matched[:8])
        print(f"║  {'TOP MATCHED KEYWORDS':<{w - 2}}║")
        # Word-wrap matched keywords
        words = matched_str
        while len(words) > w - 4:
            cut = words[:w - 4].rfind(",")
            if cut == -1:
                cut = w - 4
            print(f"║  {words[:cut + 1]:<{w - 2}}║")
            words = "  " + words[cut + 2:].strip()
        print(f"║  {words:<{w - 2}}║")
    else:
        print(f"║  {'No keywords matched — review JD alignment':<{w - 2}}║")

    print(f"╠{sep}╣")

    if top_missing:
        print(f"║  {'TOP MISSING KEYWORDS':<{w - 2}}║")
        missing_str = ", ".join(top_missing[:8])
        words = missing_str
        while len(words) > w - 4:
            cut = words[:w - 4].rfind(",")
            if cut == -1:
                cut = w - 4
            print(f"║  {words[:cut + 1]:<{w - 2}}║")
            words = "  " + words[cut + 2:].strip()
        print(f"║  {words:<{w - 2}}║")
    else:
        print(f"║  {'All significant JD keywords matched!':<{w - 2}}║")

    print(f"╠{sep}╣")
    suggestions = generate_suggestions(missing, bullet_stats, format_penalties, total)
    print(f"║  {'IMPROVEMENT SUGGESTIONS':<{w - 2}}║")
    for i, s in enumerate(suggestions, 1):
        # Word-wrap long suggestions
        line = f"{i}. {s}"
        while len(line) > w - 4:
            cut = line[:w - 4].rfind(" ")
            if cut == -1:
                cut = w - 4
            print(f"║  {line[:cut]:<{w - 2}}║")
            line = "   " + line[cut + 1:]
        print(f"║  {line:<{w - 2}}║")

    print(f"╚{sep}╝\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="ATS Score Calculator — scores a LaTeX resume against a JD."
    )
    parser.add_argument(
        "--resume", required=True,
        help="Path to the tailored *_Resume.tex file"
    )
    jd_group = parser.add_mutually_exclusive_group(required=True)
    jd_group.add_argument(
        "--jd", metavar="PATH",
        help="Path to a plain-text JD file (.txt)"
    )
    jd_group.add_argument(
        "--jd-text", metavar="TEXT",
        help="JD text passed directly as a string"
    )
    args = parser.parse_args()

    # Read resume
    try:
        with open(args.resume, encoding="utf-8", errors="replace") as f:
            tex_content = f.read()
    except FileNotFoundError:
        print(f"ERROR: Resume file not found: {args.resume}", file=sys.stderr)
        sys.exit(1)

    # Read JD
    if args.jd:
        try:
            with open(args.jd, encoding="utf-8", errors="replace") as f:
                jd_text = f.read()
        except FileNotFoundError:
            print(f"ERROR: JD file not found: {args.jd}", file=sys.stderr)
            sys.exit(1)
    else:
        jd_text = args.jd_text

    if not jd_text.strip():
        print("ERROR: JD text is empty.", file=sys.stderr)
        sys.exit(1)

    # Strip LaTeX for plain-text comparisons
    resume_plain = strip_latex(tex_content)

    # Compute scores
    kw_score, matched, missing = compute_keyword_score(resume_plain, jd_text)
    bullet_score, bullet_stats = compute_bullet_quality_score(tex_content)
    skills_score, skills_stats = compute_skills_score(resume_plain, jd_text)
    format_score, format_penalties = compute_format_score(tex_content)

    # Print report
    print_report(
        kw_score, bullet_score, skills_score, format_score,
        matched, missing,
        bullet_stats, skills_stats, format_penalties,
    )


if __name__ == "__main__":
    main()
