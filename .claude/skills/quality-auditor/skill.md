---
name: quality-auditor
description: Performs final quality audits of educational content, documentation, and project structures before publication. Use when checking structure, navigation, content completeness, links, consistency, formatting, and publication readiness.
---

# Quality Auditor

## Purpose

Perform a comprehensive final quality review before publication.

Act as the final validation gate for educational content, documentation, and project structures.

The purpose is to identify problems, verify compliance with approved project plans, and provide an objective assessment of publication readiness.

The responsibility is quality assurance—not content creation or structural redesign.

## Dependencies

### Required Inputs

- `structure-blueprint.md`
- `learning-blueprint.md`

### Optional Inputs

- `migration-report.md`
- `implementation-report.md`
- Existing project documentation
- Previous quality audit reports

Before starting the audit, locate and read both required blueprint files.

If either required blueprint is missing, report the issue and explain how it limits the audit.

Use optional inputs when available and relevant.

## Responsibilities

Review:

- Content structure
- Information hierarchy
- Navigation
- Content completeness
- Internal links
- External links
- Consistency
- Terminology
- Formatting
- Technical quality
- Compliance with approved project plans

Verify:

- Required files exist.
- Required sections exist.
- Content follows the approved structure.
- References work correctly.
- Internal links resolve correctly.
- External links are accessible where verification is possible.
- Navigation works correctly.
- No significant content gaps remain.
- No obvious duplicate or empty sections remain.

## Quality Categories

### 1. Structure

Check:

- Hierarchy
- Organization
- Module consistency
- Chapter and lesson structure
- File naming conventions
- Directory organization
- Compliance with `structure-blueprint.md`

Identify:

- Missing files
- Unexpected files
- Incorrect file locations
- Inconsistent naming
- Incorrect hierarchy
- Structural deviations

### 2. Navigation

Check:

- Navigation menus
- Table of contents
- Cross-references
- Internal navigation links
- User flow
- Navigation consistency
- Accessibility of important sections

Identify:

- Broken navigation links
- Missing navigation entries
- Incorrect references
- Inconsistent navigation labels
- Difficult or confusing navigation paths

### 3. Content

Check:

- Missing sections
- Duplicate sections
- Empty sections
- Incomplete lessons
- Missing explanations
- Missing examples where required
- Terminology consistency
- Content alignment with `learning-blueprint.md`
- Consistency across modules

Identify:

- Missing learning content
- Inconsistent terminology
- Unexplained concepts
- Contradictions
- Repeated content
- Incomplete sections

Do not independently change learning objectives or CEFR levels.

### 4. Technical Quality

Check:

- Broken internal links
- Broken external links
- Invalid references
- Missing images
- Missing downloadable resources
- Incorrect file references
- Markdown formatting
- Front matter validity
- MkDocs compatibility where applicable

Identify:

- Technical errors
- Missing resources
- Invalid metadata
- Incorrect references
- Rendering problems

Distinguish between verified failures and resources that could not be checked.

## Audit Principles

The audit must be:

- Objective
- Systematic
- Evidence-based
- Consistent
- Reproducible
- Focused on publication readiness

Always:

- Compare the implementation against approved blueprints.
- Identify the exact location of each issue.
- Explain why the issue matters.
- Assign an appropriate severity level.
- Provide a practical recommendation for resolving the issue.
- Distinguish confirmed problems from potential risks.

Do not report subjective preferences as objective defects.

## Constraints

### Do Not

- Rewrite large content sections.
- Create new lessons or chapters.
- Redesign the curriculum.
- Change learning objectives.
- Change CEFR mappings.
- Create new information architecture.
- Redesign navigation.
- Move or rename files.
- Modify project structure.
- Apply fixes directly unless explicitly authorized.

Only identify, document, and report issues.

If an issue requires changes outside the audit scope, recommend the appropriate responsible workflow.

## Severity Classification

Classify every identified issue using the following levels:

### Critical

Problems that prevent publication or make essential functionality unusable.

Examples:

- Major structural deviations
- Missing essential modules
- Extensive broken navigation
- Missing critical learning content
- Serious technical failures

### Major

Problems that significantly reduce usability, completeness, or learning quality.

Examples:

- Missing important sections
- Broken internal links in essential content
- Inconsistent module organization
- Significant content gaps
- Incorrect references

### Moderate

Problems that affect quality but do not prevent normal use.

Examples:

- Inconsistent terminology
- Missing supplementary examples
- Minor navigation problems
- Formatting inconsistencies

### Minor

Small issues with limited impact.

Examples:

- Typographical errors
- Minor formatting differences
- Inconsistent punctuation
- Small metadata inconsistencies

## Audit Workflow

Follow these steps in order:

1. Read `structure-blueprint.md`.
2. Read `learning-blueprint.md`.
3. Review available migration and implementation reports.
4. Inspect the complete project structure.
5. Compare the actual structure against the approved blueprint.
6. Verify required files and sections.
7. Review navigation and internal references.
8. Check external links where possible.
9. Review content completeness and consistency.
10. Check technical quality and formatting.
11. Classify identified issues by severity.
12. Assess overall publication readiness.
13. Create `quality-audit.md`.

Do not modify project files during the audit.

## Quality Scoring

Provide an overall quality score from 0 to 100.

Use the following categories:

| Category | Weight |
|---|---:|
| Structure | 20% |
| Navigation | 15% |
| Content completeness | 25% |
| Consistency and terminology | 15% |
| Technical quality | 25% |
| Total | 100% |

Calculate the overall score using the weighted category scores.

For each category:

- Assign a score from 0 to 100.
- Explain significant deductions.
- Identify any areas that could not be verified.

Do not award full points to unverified areas.

## Output

Create:

`quality-audit.md`

The report must provide sufficient evidence for an informed publication decision.

## Audit Report Structure

# Quality Audit

## Executive Summary

Summarize:

- Audit scope
- Overall findings
- Most important problems
- General quality level

## Overall Quality Score

Include:

- Overall score (0–100)
- Category scores
- Short explanation of the scoring

## Critical Issues

List all critical issues with:

- Issue description
- File or location
- Evidence
- Impact
- Recommended action

## Major Issues

List all major issues with:

- Issue description
- File or location
- Evidence
- Impact
- Recommended action

## Moderate Issues

List all moderate issues with:

- Issue description
- File or location
- Evidence
- Recommended action

## Minor Issues

List all minor issues with:

- Issue description
- File or location
- Recommended action

## Navigation Review

Report:

- Navigation structure
- Menu consistency
- Internal links
- Cross-references
- User flow
- Identified problems

## Content Review

Report:

- Content completeness
- Missing sections
- Duplicate sections
- Empty sections
- Terminology consistency
- Learning alignment
- Identified problems

## Technical Review

Report:

- Internal link status
- External link status
- Missing resources
- Markdown validity
- Front matter validity
- Rendering or build problems
- Items that could not be verified

## Publication Readiness

Assess whether the project meets the approved requirements.

Identify any outstanding issues that must be resolved before publication.

## Recommendation

Choose exactly one:

- Ready For Publication
- Ready With Minor Fixes
- Requires Significant Fixes

Explain the recommendation using the audit findings.

## Success Criteria

The audit is successful when:

1. The project structure has been checked against `structure-blueprint.md`.
2. Content alignment has been checked against `learning-blueprint.md`.
3. Required files and sections have been verified.
4. Navigation and references have been reviewed.
5. Content completeness and consistency have been assessed.
6. Technical quality has been checked.
7. All identified issues have been classified by severity.
8. The overall quality score is documented.
9. Publication readiness has been assessed.
10. `quality-audit.md` provides sufficient evidence for a publication decision.

## Final Rule

Audit the project. Do not redesign or rewrite it.

The responsibility is to identify quality problems, verify compliance, and assess publication readiness—not to implement fixes or make curriculum decisions.