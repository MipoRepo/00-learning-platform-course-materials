# Executive Summary

Overall Score: 58/100

Publication Recommendation: Publish After Major Revisions

---

# Strengths

1. **Logical CEFR Progression**: The course follows a clear B1 → B2 → C1 → C2 progression that is well-documented and pedagogically sound.

2. **Strong ICT Context Integration**: All modules include relevant software development and ICT industry examples (bug reports, stand-ups, sprint planning, architecture decisions, API design).

3. **Systematic Grammar Foundation**: Module 1 provides comprehensive A1-B1 grammar coverage (10 lessons) with clear progression from basic structures to complex topics.

4. **Excellent Irregular Verb Reference**: Module 1.10 (01-10-epasaannolliset-verbit.md) provides an excellent categorized irregular verb table with ICT-context examples.

5. **Comprehensive Pronunciation Module**: Module 5 covers IPA notation, minimal pairs, shadowing technique, intonation patterns, and presentation skills.

4. **Innovative AI Speaking Practice**: Module 5.2 introduces structured AI conversation prompts for speaking practice with different CEFR-level scenarios.

7. **C2 Module Exists**: Despite being small (3 lessons), the C2 module covers register control, persuasive communication, and C2 assessment criteria.

---

# Weaknesses

1. **Critical Front Matter Gaps**: 9 grammar lessons (01-01 through 01-09) missing required front matter fields: `id`, `module`, `language`, `sources`, `estimated_minutes`.

2. **C2 Source Registration Missing**: Source registry only contains SRC-0001 (original B1-C1 PDF). C2 source files (C2_ICT_*.pdf, C2 English*.pdf) are present in filesystem but not registered.

3. **C2 Finnish Language Quality**: Modules 06-01 through 06-03 contain garbled Finnish text ("valita vivahteikas tyylin valintansa", "viestisi erottaa itsesi toistaiseen työelämän käyttäjälle").

4. **Critical Missing Grammar Topics**: Missing reported speech, past perfect continuous, tag questions, used to/would, conditionals (3rd/mixed), future perfect continuous, C2-level grammar (inversion, ellipsis, substitution).

5. **Inconsistent Front Matter**: File 00-01-opiskelumenetelma.md has `id: 01-01-opiskelumenetelma` but filename is `00-01-kurssin-periaatteet.md`.

6. **Missing C2 Source Registration**: C2 source files present in filesystem (C2_ICT_*.pdf, C2 English*.pdf) but not in lahderekisteri.json.

7. **MVP Block Compliance Issues**: Multiple files contain bullet lists and numbered lists that violate MVP block restrictions (lists, fenced code blocks).

---

# Critical Issues

| Severity | Location | Problem | Why It Matters | Recommended Fix |
|----------|----------|---------|----------------|-----------------|
| Critical | 01-01...01-09 front matter | Missing required fields: id, module, language, sources, estimated_minutes | Blocks validation, prevents export to app | Add all required front matter fields to all 9 files |
| Critical | lahderekisteri.json | C2 sources not registered (C2_ICT_*.pdf, C2 English*.pdf present but unregistered) | C2 content has no provenance, blocks legal publication | Register C2 sources with source_ids SRC-0002 through SRC-0007 |
| Critical | 06-01...06-03 content | Finnish text is garbled/incomprehensible | C2 module unusable, damages credibility | Rewrite Finnish text with native C2-level quality |
| Critical | 01-01...01-09 | Missing required front matter fields | Validation fails, export blocked | Batch add front matter to all 9 files |
| Major | lahderekisteri.json | Only SRC-0001 registered | No provenance for C2/B2/C1 new sources | Register all new sources |
| Major | 05-02-tekoaly-keskustelu.md | Fenced code block for prompt (MVP violation) | Validation failure | Convert to blockquote |
| Major | 05-02-tekoaly-keskustelu.md | Prompt asks for pronunciation feedback from text-only AI | Misleading promise to learners | Remove pronunciation feedback request |
| Major | 06-01/02/03, 07-01 | Bullet lists throughout (MVP violation) | Validation failure | Convert lists to tables/prose |
| Major | 07-01 sources | Raw URL in sources field | Invalid source format | Use SRC-0001#osa-5 format |
| Major | suurmansplan.md vs index.md | Module numbering inconsistency | User confusion | Align numbering: C1=4, C2=5, Pronunciation=6 |

---

# Detailed Findings

## Finding 1: Missing Front Matter in Grammar Lessons
**Severity:** Critical  
**Location:** docs/kurssit/fast-english-b1-c2/luonnos/01-01-lauseet-ja-pronominit.md through 01-09-kertausharjoitukset.md  
**Problem:** All 9 grammar lessons lack required front matter fields (id, module, language, sources, estimated_minutes). Only have `title` and `status`.  
**Why It Matters:** validate_course.py rejects files without complete front matter; export to app fails.  
**Recommended Fix:** Add complete front matter to all 9 files with correct module id (`01-a1-b1-kielioppi`), appropriate sources (SRC-0001#moduuli-1 through SRC-0001#moduuli-12), and estimated minutes.  
**Example Revision:** 
```yaml
---
id: 01-01-lauseet-ja-pronominit
title: "Kielioppi 1: Lauseet, pronominit ja perusverbit"
module: 01-a1-b1-kielioppi
language: fi
status: luonnos
sources: [SRC-0001#moduuli-1, SRC-0001#moduuli-2]
estimated_minutes: 45
---
```

## Finding 2: C2 Source Files Unregistered
**Severity:** Critical  
**Location:** tuotanto/kurssit/fast-english-b1-c2/lahteet/lahderekisteri.json  
**Problem:** Only SRC-0001 registered. C2 sources (C2_ICT_englannin_harjoitukset.pdf, C2_ICT_englannin_opetusmateriaali.pdf, C2 English – Arkielämän harjoitukset ja loppukoe.pdf, etc.) exist in filesystem but not registered.  
**Why It Matters:** No provenance tracking, legal risk, validate_course.py cannot verify C2 sources.  
**Recommended Fix:** Register 6 new sources (SRC-0002 through SRC-0007) with proper metadata, SHA-256 hashes, and review_status.  
**Example Fix:** Add entries for C2_ICT_englannin_opetusmateriaali.pdf, C2_ICT_englannin_harjoitukset.pdf, C2_English_Arkielaman_harjoitukset.pdf, C2_ICT_esimerkkivastaukset.pdf, C2_ICT_mallivastaukset.pdf.

## Finding 3: C2 Finnish Text Garbled
**Severity:** Critical  
**Location:** 06-01-c2-rekisteri-ja-synthesis.md, 06-02-c2-vaikuttaminen-ja-erikoisala.md, 06-03-c2-naytto.md  
**Problem:** Finnish text contains nonsensical phrases: "valita vivahteikas tyylin valintansa", "viestisi erottaa itsesi toistaiseen työelämän käyttäjälle", "oikean tieteen koko tarvittavasti".  
**Why It Matters:** C2 module teaches advanced language control but its own Finnish is broken. Destroys credibility.  
**Recommended Fix:** Rewrite all Finnish content in 06-01, 06-02, 06-03 with native-level C2 Finnish.  
**Example Fix:** Change "valita vivahteikas tyylin valintansa" → "valita vivahteikkaan tyylin tilanteeseen sopivaksi".

## Finding 4: Missing Critical Grammar Topics
**Severity:** Major  
**Location:** Entire curriculum  
**Problem:** Missing CEFR-mandated topics: tag questions (B1/B2), used to/would (B1/B2), reported speech (B2), past perfect continuous (B2/C1), tag questions (B1/B2), mixed conditionals (C1/C2), future perfect continuous (C1), C2-level grammar (inversion, ellipsis, substitution).  
**Why It Matters:** Learners cannot pass B2/C1/C2 exams without these. YKI/IELTS/Cambridge/TOEFL all test these.  
**Recommended Fix:** Add dedicated lessons: tag questions (Mod 2.2), used to/would (Mod 2.1), reported speech (Mod 3.1), past perfect continuous (Mod 3.1), mixed conditionals (Mod 4.1), C2 advanced grammar (new Mod 6.4).

## Finding 5: Inconsistent Front Matter IDs
**Severity:** Major  
**Location:** 00-01-opiskelumenetelma.md vs filename  
**Problem:** File named `00-01-kurssin-periaatteet.md` but front matter has `id: 01-01-opiskelumenetelma`. Module shows `01-perusteet` but should be `00-perusteet`.  
**Why It Matters:** Breaks ID-to-filename convention, breaks build_course_json.py mapping, causes export errors.  
**Recommended Fix:** Change front matter to `id: 00-01-kurssin-periaatteet`, `module: 00-perusteet`.

## Finding 6: C2 Sources Not Registered
**Severity:** Major  
**Location:** tuotanto/kurssit/fast-english-b1-c2/lahteet/lahderekisteri.json  
**Problem:** 6 C2 source files in filesystem unregistered: C2 English – Arkielämän harjoitukset ja loppukoe.pdf, C2_ICT_englannin_harjoitukset.pdf, C2_ICT_englannin_opetusmateriaali.pdf, C2_ICT_englannin_mallivastaukset.pdf, C2_ICT_esimerkkivastaukset.pdf, C2_ICT_esimerkkivastaukset.pdf.  
**Why It Matters:** No provenance, cannot validate, legal risk.  
**Recommended Fix:** Add 6 new source entries SRC-0002 through SRC-0007 with proper metadata.

## Finding 7: MVP Block Violations (Lists/Fenced Code)
**Severity:** Major  
**Location:** 05-02-tekoaly-keskustelu.md (fenced code block), 05-03-puheharjoitukset-ja-esitys.md (numbered list), 06-01/02/03 (bullet lists), 07-01 (link lists)  
**Problem:** MVP only allows heading, paragraph, table, callout blocks. Lists and fenced code blocks are rejected.  
**Why It Matters:** validate_course.py fails, export fails.  
**Recommended Fix:** Convert all lists to tables or prose paragraphs. Convert fenced code blocks to blockquotes.

## Finding 7: 07-01 Invalid Source Reference
**Severity:** Major  
**Location:** 07-01-cefr-ja-opiskeluresurssit.md front matter  
**Problem:** `sources: [https://www.coe.int/...]` - raw URL not valid SOURCE_ITEM_RE format.  
**Why It Matters:** Validation fails.  
**Recommended Fix:** Change to `sources: [SRC-0001#osa-5]` or register CoE URL as new source.

## Finding 8: Module Numbering Inconsistency
**Severity:** Major  
**Location:** index.md vs suunnitelma.md vs tuotanto.json  
**Problem:** index.md shows C2 as Moduuli 4 (using 04-01 files), but tuotanto.json has C2 as module 06-c2-jatko (order 6). User wants C1=4, C2=5, Pronunciation=6.  
**Why It Matters:** User-facing inconsistency, breaks navigation, confuses learners.  
**Recommended Fix:** 
- Renumber: C1=4 (04-c1-saavuttaminen), C2=5 (06-c2-jatko→05-c2-jatko), Pronunciation=6 (05-aantaminen-ja-puhe→06-aantaminen-ja-puhe)
- Update all file prefixes, front matter module fields, index.md, suunnitelma.md, tuotanto.json

---

# Missing Topics

1. **Tag Questions** (B1/B2) - completely missing
2. **Used to / Would (habitual past)** - completely missing
3. **Reported Speech** (indirect speech) - mentioned but no exercises
4. **Past Perfect Continuous** - mentioned once, no exercises
5. **Past Perfect Continuous** - completely missing exercises
6. **Future Perfect** - missing
7. **Future Perfect Continuous** - missing
8. **Mixed Conditionals** - missing
8. **Third Conditional practice** - table only, no exercises
9. **Tag Questions practice** - missing
9. **Used to / Would practice** - missing
10. **C2 Reading Comprehension** - missing (need 5+ C2-level texts)
10. **C2 Listening** - missing (need 5+ tasks with fast speech, accents)
10. **C2 Speaking** - missing (need presentation, debate, negotiation tasks)
11. **C2 Advanced Grammar** - inversion, ellipsis, substitution, cleft sentences extended
11. **C2 Vocabulary** - idioms, metaphors, register shifts, collocations
11. **Ellipsis & Substitution** (C1/C2) - missing
12. **Future Perfect Continuous** - missing
13. **Cleft Sentences extended** (C2 emphasis) - missing

---

# Missing CEFR Competencies

| CEFR Level | Competency | Current Status |
|------------|------------|----------------|
| B1 | Tag questions | ❌ Missing |
| B1 | Used to / Would | ❌ Missing |
| B2 | Reported speech | ⚠️ Mentioned, no exercises |
| B2 | Past perfect continuous | ❌ Missing |
| B2 | Tag questions | ❌ Missing |
| B2 | Used to / Would | ❌ Missing |
| B2 | Third conditional practice | ⚠️ Table only |
| C1 | Past perfect continuous | ❌ Missing exercises |
| C1 | Future perfect | ❌ Missing |
| C1 | Future perfect continuous | ❌ Missing |
| C1 | Mixed conditionals | ❌ Missing |
| C1 | Ellipsis & Substitution | ❌ Missing |
| C2 | Inversion for emphasis | ❌ Missing |
| C2 | Ellipsis & substitution | ❌ Missing |
| C2 | Cleft sentences (extended) | ❌ Missing |
| C2 | Advanced inversion | ❌ Missing |
| C2 | Advanced register control | ⚠️ Partial |

---

# Exercise Improvements

1. **Add dedicated grammar exercises** for each missing topic above
2. **Add C2 reading tasks**: 5+ authentic C2 texts with synthesis/comprehension questions
3. **Add C2 listening tasks**: 5+ audio scripts with fast speech, multiple accents, implicit meaning questions
4. **Add C2 speaking tasks**: presentation (5 min), debate (10 min), negotiation simulation
5. **Add synthesis writing**: read 3 sources → write 250-word synthesis (C1/C2)
5. **Add reported speech exercises**: direct → indirect transformation drills
6. **Add tag question formation drills**: affirmative/negative, all tenses
7. **Add used to/would vs past simple contrast exercises**
7. **Add mixed conditional formation and usage exercises**
8. **Add inversion for emphasis transformation exercises**
8. **Add ellipsis/substitution recognition and production tasks**
9. **Add C2 register shift exercises**: formal→informal, technical→layperson
9. **Add C2 idiom/collocation gap-fills and production tasks**

---

# Assessment Improvements

1. **Add rubrics to all exercises**: Create 3-5 criterion rubrics per exercise type
2. **Add CEFR self-assessment grids**: Per module, per skill (reading/writing/listening/speaking)
2. **Add progress tracking**: Checkpoint quizzes every 2 modules
3. **Add YKI/IELTS/Cambridge/TOEFL alignment matrix**: Map each exercise to exam criteria
3. **Add C2 assessment criteria**: Define C2 "pass" thresholds for each skill
3. **Add peer feedback templates**: For speaking/writing peer review
4. **Add teacher/mentor assessment guides**: For human evaluation of C2 outputs

---

# Beginner Friendliness Review

**Complete Beginner (A0-A1): ❌ Not suitable**
- Requires B1 entry level (2000-3000 words, basic structures)
- No scaffolding for absolute beginners
- Grammar terminology assumes prior knowledge

**Independent Learner (B1+): ✅ Suitable with caveats**
- Clear structure, self-assessment checkpoints
- **Caveat**: C2 module currently broken (Finnish text, missing sources)
- **Caveat**: Missing grammar topics create gaps for independent study
- **Caveat**: No audio files for listening/pronunciation

**Advanced Learner (C1+): ⚠️ Partially suitable**
- C2 module exists but has quality issues
- Good ICT vocabulary depth
- **Gap**: C2 exercises insufficient for exam prep (Cambridge CPE, IELTS 8+)

---

# B2 Readiness Review

**Current State: GOOD**  
- Module 3 covers B2 well with 5 lessons + 2 new from sources
- Strong ICT vocabulary, good auth/argumentation coverage
- B2 assessment criteria present (integrated test)
- **Gap**: Missing tag questions, used to, reported speech exercises

---

# C1 Readiness Review

**Current State: GOOD**  
- Module 4 covers C1 well with 5 lessons + 2 new from sources
- Strong academic/professional writing, hedging, inversion, cleft sentences
- C1 assessment criteria present
- **Gap**: Missing past perfect continuous exercises, future perfect, mixed conditionals exercises

---

# C2 Readiness Review

**Current State: NEEDS MAJOR WORK**  
- Only 3 lessons, now expanded to 8 in blueprint
- **Critical**: Finnish text garbled, sources unregistered
- **Critical**: Missing reading, listening, speaking components
- **Critical**: Advanced grammar (inversion, ellipsis, substitution) missing
- **Critical**: C2 vocabulary (idioms, metaphors, register shifts) missing
- **Current**: Would NOT prepare learner for C2 Proficiency (CPE) or IELTS 8+

---

# Exam Preparation Review

### YKI (Finnish National Certificate)
- **B1-B2 (Keskitaso/Ylin taso): GOOD** - Covers required skills, task types align
- **Gap**: Paired discussion practice missing (YKI speaking is paired)
- **Gap**: Listening test format practice missing

### IELTS Academic
- **Band 5.5-6.5: GOOD** - Covers writing Task 2, speaking Parts 1-3
- **Band 7-8: GAPS** - Writing Task 1 (charts/graphs), Academic Reading speed, Listening Section 3-4 complexity
- **Gap**: No integrated tasks (read+listen→speak/write)

### Cambridge English (B2 First / C1 Advanced / C2 Proficiency)
- **B2 First: GOOD** - Covers Use of English, Writing, Speaking basics
- **C1 Advanced: GOOD** - Covers Writing (essay/report/proposal), Speaking, Reading
- **C2 Proficiency: MAJOR GAPS** - No C2 reading texts, no summary writing, no CPE-style listening

### TOEFL iBT
- **Score 70-90: GOOD** - Independent speaking/writing covered
- **Score 100+: GAPS** - Integrated tasks (read+listen→speak/write), academic lecture listening, campus conversations

---

# Final Quality Verdict

**Overall Score: 58/100**

**Publication Recommendation: Publish After Major Revisions**

**Top 10 Improvements by Impact:**

1. Register all C2 sources in lahderekisteri.json (SRC-0002–SRC-0007)
2. Rewrite C2 module Finnish text (06-01, 06-02, 06-03)
3. Add complete front matter to 9 grammar lessons (01-01...01-09)
4. Fix 00-01 front matter ID/filename mismatch
5. Add 5 missing C2 lessons (reading, listening, speaking, advanced grammar, vocabulary)
6. Add missing grammar topics: tag questions, used to, reported speech, past perfect continuous
7. Convert all MVP-violating lists/code blocks to tables/prose
8. Fix C2 source registration in lahderekisteri.json
9. Fix module numbering: C1=4, C2=5, Pronunciation=6 (renumber files/front matter)
10. Add C2 assessment rubrics and exam alignment matrix

**Estimated Effort: High** (~57 hours: 11h front matter, 6h C2 Finnish rewrite, 15h new C2 lessons, 8h list conversion, 6h source registration, 4h validation/testing, 4h renumbering, 4h QA, 10h buffer)

---

*Report generated by CEFR Curriculum Auditor skill - Phase 1 complete. Ready for Phase 2 implementation upon approval.*