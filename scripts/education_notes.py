"""Editorial metadata, Why This Still Matters notes, and original Curriculum Roadmap for the Education & Curriculum Vault shelf."""

from __future__ import annotations

COLLECTION_ID = "v-11"
COLLECTION_GUIDE_ID = "V-11"
COLLECTION_SLUG = "v-11-education-and-curriculum"
COLLECTION_TITLE = "Education & Curriculum: Foundations to Advanced"
COLLECTION_DATA_DIR = "education-curriculum"
COLLECTION_PREFIX = "education-curriculum"
COLLECTION_ZIP = "education-curriculum-complete.zip"
UPDATED = "2026-12-30"

COLLECTION_SUMMARY = (
    "A complete, self-contained K-through-college public-domain curriculum organized from "
    "Foundations to Intermediate to Advanced: phonics, spelling, grammar, rhetoric, arithmetic, "
    "algebra, geometry, calculus, physics, chemistry, botany, formal logic, and political economy, "
    "paired with an original Mental Bunker study roadmap."
)

COLLECTION_WHY = [
    "If the internet blinks out for a month — or if you simply want to teach a kid (or yourself) "
    "how the world actually works without twenty subscription logins — you need a real sequence of "
    "books that starts with the alphabet and ends with differential calculus and Boolean logic.",
    "Modern textbooks are mostly copyright-locked, bloated with sidebars, and rewritten every three "
    "years to defeat the used-book market. The pre-1931 classics gathered here were written for "
    "one-room schoolhouses, kitchen tables, and self-taught mechanics. They assume you have a pencil, "
    "a slate, and a willingness to think — and they explain their subjects with a clarity that still "
    "puts most modern editions to shame.",
    "Start with the Mental Bunker Curriculum Roadmap to map your track, then work through Foundations, "
    "Intermediate, and Advanced at your own pace. Every text is 100% copyright-clean (U.S. public "
    "domain pre-1931 or original Mental Bunker writing) and ships as both a clean web edition and a "
    "print-ready US Letter PDF.",
]

COLLECTION_CANON_NOTE = (
    "Twenty works across four shelves: one original Mental Bunker curriculum roadmap plus nineteen "
    "verified pre-1931 U.S. public-domain textbooks and foundational treatises (published 1790–1918). "
    "Project Gutenberg headers, footers, and license boilerplate have been stripped; LaTeX and HTML "
    "source editions have been normalized to clean prose and Unicode mathematics for reliable web "
    "and US Letter print reading."
)

COLLECTION_SOURCE_NOTE = (
    "Nineteen pre-1931 U.S. public-domain works sourced from Project Gutenberg plain-text, HTML, "
    "and TeX archives (all originally published 1790–1918, verified U.S. public domain) with all "
    "Project Gutenberg boilerplate removed, plus one original Mental Bunker curriculum roadmap "
    "(2026). Formatted for web and US Letter PDF by Mental Bunker."
)

SHELVES = [
    {
        "id": "roadmap",
        "title": "Curriculum Roadmap",
        "blurb": "Start here: an original Mental Bunker study sequence showing how to move from first letters and counting all the way to calculus, chemistry, and formal logic.",
    },
    {
        "id": "foundations",
        "title": "Foundations",
        "blurb": "Reading, phonics, spelling, elementary English grammar, conceptual arithmetic, and first principles of science — the bedrock every higher subject rests on.",
    },
    {
        "id": "intermediate",
        "title": "Intermediate",
        "blurb": "Upper-grade reading, crisp prose and rhetoric, introductory algebra and plane geometry, experimental chemistry, and everyday physics.",
    },
    {
        "id": "advanced",
        "title": "Advanced",
        "blurb": "Euclid's Elements, differential and integral calculus, Lavoisier's chemistry, systematic botany, George Boole's symbolic logic, and Frédéric Bastiat's economic reasoning.",
    },
]

ROADMAP_SECTIONS = [
    {
        "id": "how-to-use-this-shelf",
        "label": "1. How to Use This Shelf",
        "blocks": [
            {
                "type": "prose",
                "paragraphs": [
                    "Civilization is mostly a relay race where each generation hands the next one four things: literacy, numeracy, a working model of physical nature, and the habit of clear argument. Lose any one of those four and even a warehouse full of tools turns into mysterious scrap metal.",
                    "This Vault shelf is designed to be a complete, offline-ready curriculum that works equally well for three kinds of readers: parents homeschooling or supplementing their kids, adults filling in gaps that school glossed over, and small communities needing a one-room schoolhouse library that does not require Wi-Fi, logins, or batteries.",
                    "Do not try to read these books cover-to-cover like novels. Textbooks are workshops, not movies. Keep a notebook and a pencil beside you, work the exercises by hand, narrate what you learned out loud, and refuse to move past a chapter until you can explain its main idea to someone else in plain English.",
                ],
            },
            {
                "type": "note",
                "text": "Rule of thumb: 45 minutes a day of focused pencil-and-paper study beats four hours of passive skimming. In one year at 45 minutes a day, a motivated learner can clear an entire level of this shelf.",
            },
        ],
    },
    {
        "id": "stage-1-foundations",
        "label": "2. Stage I — Foundations (Ages 5–11 or Adult Reset)",
        "blocks": [
            {
                "type": "heading",
                "text": "Reading, Phonics, and Spelling",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "Start with _McGuffey's Eclectic Primer_ (1881) for letter sounds, short words, and gentle repetition. Pair it immediately with oral phonics — have the learner sound out syllables aloud rather than guessing words from pictures. Once the Primer reads smoothly, advance to _McGuffey's First Eclectic Reader_ (1879) for short stories, articulation drills, and sentence cadence.",
                    "Alongside the First Reader, introduce _McGuffey's Eclectic Spelling Book_ (1879) at a pace of one short word list per day. Spelling by syllable structure trains both reading speed and clear pronunciation. Have the student copy five words neatly, spell them aloud without looking, and use two in spoken sentences.",
                ],
            },
            {
                "type": "heading",
                "text": "Arithmetic and Grammar",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "For mathematics, work through Augustus De Morgan's _Elements of Arithmetic_ (1846). Unlike drill-only workbooks that hide why carrying, borrowing, and fractions work, De Morgan explains place value, operations, fractions, decimals, ratios, and proportions from first principles. For younger learners, the teacher reads De Morgan's explanation and writes ten fresh practice problems on a slate or scratch pad; older learners can study De Morgan directly.",
                    "Once a student reads comfortably, begin Alonzo Reed and Brainerd Kellogg's _Graded Lessons in English_ (1894). Take two lessons a week. Understanding how subjects, predicates, modifiers, and clauses fit together turns writing from guesswork into carpentry.",
                ],
            },
            {
                "type": "heading",
                "text": "First Science",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "Close out Foundations with Thomas Henry Huxley's _Science Primers: Introductory_ (1880). It requires zero prior technical jargon and teaches the single most important scientific habit: watching ordinary things — water, air, stones, plants — closely enough to ask why they behave the way they do.",
                ],
            },
            {
                "type": "note",
                "text": "Foundations Mastery Check: Read a page of prose aloud without stumbling; write a clean one-paragraph letter with correct punctuation; add, subtract, multiply, and divide whole numbers, fractions, and decimals on paper without a calculator; explain what distinguishes a guess from an observed physical law.",
            },
        ],
    },
    {
        "id": "stage-2-intermediate",
        "label": "3. Stage II — Intermediate (Ages 11–15 or High School Core)",
        "blocks": [
            {
                "type": "heading",
                "text": "Literature, Style, and Rhetoric",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "Move up to _McGuffey's Fourth Eclectic Reader_ (1879) for sustained reading comprehension, vocabulary definitions, historical speeches, and poetry. Read one selection twice a week and summarize its argument in five sentences.",
                    "Next, read William Strunk Jr.'s original 1918 _The Elements of Style_ in a single weekend, then keep it on your desk forever. Its rules — omit needless words, use definite concrete language, put statements in positive form — are the fastest writing upgrade in the English language. Follow Strunk with Stratton Brooks and Marietta Hubbard's _Composition-Rhetoric_ (1905) for structured practice in narration, description, exposition, and persuasion.",
                ],
            },
            {
                "type": "heading",
                "text": "Algebra and Plane Geometry",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "When arithmetic feels automatic, open George Albert Wentworth's _The First Steps in Algebra_ (1894). Algebra is simply arithmetic where you let a letter stand for a number you have not found yet. Work through linear equations, factoring, fractions, and word problems before touching quadratics.",
                    "In parallel or immediately after algebra, work through Bernhard Marks' _First Lessons in Geometry_ (1868). Marks introduces lines, angles, triangles, polygons, and circles through concrete drawings and paper folding — the ideal visual bridge before tackling formal Euclidean proofs.",
                ],
            },
            {
                "type": "heading",
                "text": "Experimental Chemistry and Practical Physics",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "Read Michael Faraday's _The Chemical History of a Candle_ (1861) slowly — one lecture per week — and actually light a candle while you read it. In six evenings Faraday walks you from capillary action in a wick to oxygen, hydrogen, carbon dioxide, and human respiration.",
                    "Pair Faraday with Joseph C. Martindale's _First Lessons in Natural Philosophy for Beginners_ (1872), a crisp question-and-answer physics manual covering gravity, levers, pulleys, fluid pressure, heat, sound, light, electricity, and magnetism. Every concept connects straight back to Mental Bunker's Shop Manuals and Power & Comms Field Guides.",
                ],
            },
            {
                "type": "note",
                "text": "Intermediate Mastery Check: Write a clear 500-word essay with zero filler; solve linear and quadratic equations and translate word problems into algebra; compute areas, angles, and perimeters of triangles and circles; explain combustion, levers, pressure, and basic circuits from memory.",
            },
        ],
    },
    {
        "id": "stage-3-advanced",
        "label": "4. Stage III — Advanced (Ages 15+ and College-Level Self-Study)",
        "blocks": [
            {
                "type": "heading",
                "text": "Deductive Geometry and Calculus",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "Now take on _The First Six Books of the Elements of Euclid_ (ed. John Casey, 1885). Abraham Lincoln famously studied Euclid by candlelight until he knew what it meant to 'demonstrate' a proposition. Do not merely read the proofs — cover the proof with an index card and try to reconstruct the steps yourself.",
                    "Once algebra and basic geometry are solid, open Silvanus P. Thompson's _Calculus Made Easy_ (1910/1914). Thompson's immortal motto — 'What one fool can do, another can' — strips away centuries of academic intimidation. You will learn derivatives, rates of change, maxima and minima, and integration with a smile on your face.",
                ],
            },
            {
                "type": "heading",
                "text": "Modern Chemistry and Systematic Botany",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "Antoine-Laurent de Lavoisier's _Elements of Chemistry_ (1790, trans. Robert Kerr) is the book that turned alchemy into modern chemistry: conservation of mass, systematic naming of compounds, acids, bases, gases, and laboratory apparatus. Even where 18th-century theory later evolved, Lavoisier's experimental discipline is timeless.",
                    "For life sciences — and practical survival literacy — study Asa Gray's _The Elements of Botany_ (1887). Knowing how roots, stems, leaves, flowers, pollination, and plant families work makes gardening, seed saving, and wild foraging ten times more reliable.",
                ],
            },
            {
                "type": "heading",
                "text": "Symbolic Logic and Economic Reasoning",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "George Boole's _An Investigation of the Laws of Thought_ (1854) shows how logical reasoning obeys exact algebraic rules — the same Boolean algebra that later made digital circuits and computers possible. Read the opening chapters carefully even if you treat the later probability chapters as a long-term challenge.",
                    "Round out the advanced shelf with Frédéric Bastiat's _Economic Sophisms_ (1845, trans. Patrick James Stirling, 1873). Bastiat's sharp, witty essays — including the famous Candlemakers' Petition — train you to spot hidden costs, broken-window fallacies, and bad civic math in five seconds flat.",
                ],
            },
            {
                "type": "note",
                "text": "Advanced Mastery Check: Reconstruct core Euclidean proofs from axioms; differentiate and integrate standard polynomials and trig functions; explain conservation of mass and acid-base reactions; identify major plant structures and families; evaluate an argument using formal logic and opportunity-cost reasoning.",
            },
        ],
    },
    {
        "id": "weekly-schedule-and-crosslinks",
        "label": "5. Sample Weekly Schedule & Mental Bunker Cross-Links",
        "blocks": [
            {
                "type": "heading",
                "text": "A Practical 5-Day Rhythm",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "Monday through Thursday: 30 minutes of Mathematics (De Morgan -> Wentworth -> Marks -> Euclid -> Thompson), 30 minutes of Language & Rhetoric (McGuffey -> Reed & Kellogg -> Strunk -> Brooks), and 30 minutes of Science or Logic (Huxley -> Faraday -> Martindale -> Lavoisier -> Gray -> Boole -> Bastiat).",
                    "Friday is Review and Shop Day: close the books, take a one-page written or oral narration test on the week's lessons, and apply one principle with your hands — build a lever, light Faraday's candle, classify five backyard plants with Gray, or pair your math with a Mental Bunker Field Guide on carpentry, solar power, or homestead water systems.",
                ],
            },
            {
                "type": "heading",
                "text": "Pairing This Shelf With Wing 1 Field Guides",
            },
            {
                "type": "prose",
                "paragraphs": [
                    "Education sticks fastest when theory meets the workbench. Pair Martindale's Natural Philosophy with Wing 1 Power & Comms and Shop Manuals; pair Asa Gray's Botany with Wing 1 Food, Water & Wildcraft gardening and foraging guides; pair De Morgan, Wentworth, and Marks with Wing 1 Homestead Construction timber framing and layout; and pair Bastiat and Strunk with Wing 1 Rebuilding & Civilization and Vault V-07 U.S. Foundational Documents.",
                ],
            },
        ],
    },
]

# Ordered catalog of all 20 works
WORKS_META = [
    # --- ROADMAP (1) ---
    {
        "slug": "curriculum-roadmap",
        "title": "Mental Bunker Curriculum Roadmap",
        "fullTitle": "The Mental Bunker Self-Study & Homeschool Curriculum Roadmap: Foundations to Advanced",
        "kind": "essay",
        "shelf": "roadmap",
        "author": "Mental Bunker",
        "date": "2026",
        "byline": "Original Mental Bunker Study Guide · Foundations → Intermediate → Advanced",
        "provenance": "original",
        "source_file": None,
        "why": [
            "A stack of great textbooks without a map is just a heavy doorstop. This guide turns nineteen classic public-domain works into a clear, step-by-step curriculum from first phonics to differential calculus and Boolean logic.",
            "Whether you are teaching kids at the kitchen table, filling in your own gaps on a quiet Tuesday, or keeping an offline schoolhouse ready in a binder, start here for the sequence, pacing, and mastery checks.",
        ],
        "sourceNote": "Original Mental Bunker curriculum guide (2026). 100% original writing, free to print and share for home and community education.",
        "searchAliases": ["curriculum", "roadmap", "homeschool", "study guide", "syllabus", "self study", "lesson plan"],
    },

    # --- FOUNDATIONS (6) ---
    {
        "slug": "mcguffey-eclectic-primer",
        "title": "McGuffey's Eclectic Primer",
        "fullTitle": "McGuffey's Eclectic Primer, Revised Edition",
        "kind": "document",
        "shelf": "foundations",
        "author": "William Holmes McGuffey",
        "date": "1881",
        "byline": "William Holmes McGuffey · Revised Edition (1881)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "mcguffey-eclectic-primer.txt",
        "pg_id": 14642,
        "why": [
            "Before apps promised to gamify literacy with cartoon owls, McGuffey's Primer quietly taught millions of frontier kids to read using nothing more complicated than phonics, repetition, and short, memorable sentences.",
            "It still works because the human brain has not changed its wiring since 1881. Start here to build letter sounds and early reading confidence from scratch.",
        ],
        "sourceNote": "William Holmes McGuffey, McGuffey's Eclectic Primer, Revised Edition (1881). U.S. public domain (pre-1931). Transcribed text from Project Gutenberg #14642 with Gutenberg headers and boilerplate removed.",
        "searchAliases": ["phonics", "alphabet", "early reading", "primer", "mcguffey", "literacy"],
    },
    {
        "slug": "mcguffey-first-reader",
        "title": "McGuffey's First Eclectic Reader",
        "fullTitle": "McGuffey's First Eclectic Reader, Revised Edition",
        "kind": "document",
        "shelf": "foundations",
        "author": "William Holmes McGuffey",
        "date": "1879",
        "byline": "William Holmes McGuffey · Revised Edition (1879)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "mcguffey-first-reader.txt",
        "pg_id": 14640,
        "why": [
            "The immediate next rung after the Primer: graded short stories, articulation drills, and carefully paced new vocabulary so a young reader moves from sounding out syllables to reading whole pages aloud.",
            "The moral tales are delightfully earnest in a 19th-century way, and the pacing is rock-solid for daily read-aloud practice.",
        ],
        "sourceNote": "William Holmes McGuffey, McGuffey's First Eclectic Reader, Revised Edition (1879). U.S. public domain (pre-1931). Source text from Project Gutenberg #14640 with Gutenberg boilerplate removed.",
        "searchAliases": ["first reader", "reading", "phonics", "mcguffey", "elementary reading"],
    },
    {
        "slug": "mcguffey-eclectic-spelling-book",
        "title": "McGuffey's Eclectic Spelling Book",
        "fullTitle": "McGuffey's Eclectic Spelling Book, Revised Edition",
        "kind": "document",
        "shelf": "foundations",
        "author": "Alexander H. McGuffey",
        "date": "1879",
        "byline": "Alexander Hamilton McGuffey · Revised Edition (1879)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "mcguffey-eclectic-spelling-book.txt",
        "pg_id": 15456,
        "why": [
            "Spellcheck is great right up until you are holding a Sharpie or writing on a chalkboard. Alexander McGuffey's classic speller organizes English words by sound patterns, syllables, and roots so spelling stops feeling like random trivia.",
            "Work through one short list a day and watch both reading fluency and written confidence climb together.",
        ],
        "sourceNote": "Alexander H. McGuffey, McGuffey's Eclectic Spelling Book, Revised Edition (1879). U.S. public domain (pre-1931). Source text from Project Gutenberg #15456 with Gutenberg boilerplate removed.",
        "searchAliases": ["spelling", "phonics", "syllables", "pronunciation", "speller", "mcguffey"],
    },
    {
        "slug": "de-morgan-elements-of-arithmetic",
        "title": "Elements of Arithmetic",
        "fullTitle": "The Elements of Arithmetic",
        "kind": "document",
        "shelf": "foundations",
        "author": "Augustus De Morgan",
        "date": "1846",
        "byline": "Augustus De Morgan · Fifth Edition (1846)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "de-morgan-elements-of-arithmetic.txt",
        "pg_id": 68662,
        "why": [
            "Most arithmetic books hand you mechanical recipes and tell you not to ask why. Augustus De Morgan — one of the sharpest mathematicians of the 19th century — actually explains why place value, division, fractions, decimals, ratios, and proportions work.",
            "If you want to understand numbers deeply enough to do shop math, accounting, and algebra without ever reaching for a phone, this is the gold standard.",
        ],
        "sourceNote": "Augustus De Morgan, The Elements of Arithmetic (5th ed., 1846). U.S. public domain (pre-1931). Source text from Project Gutenberg #68662 with Gutenberg boilerplate removed.",
        "searchAliases": ["arithmetic", "math", "fractions", "decimals", "ratios", "proportions", "de morgan", "numeracy"],
    },
    {
        "slug": "reed-kellogg-graded-lessons-english",
        "title": "Graded Lessons in English",
        "fullTitle": "Graded Lessons in English: An Elementary English Grammar",
        "kind": "document",
        "shelf": "foundations",
        "author": "Alonzo Reed & Brainerd Kellogg",
        "date": "1894",
        "byline": "Alonzo Reed & Brainerd Kellogg · Revised Edition (1894)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "reed-kellogg-graded-lessons-english.txt",
        "pg_id": 7010,
        "why": [
            "Reed and Kellogg invented the famous sentence-diagramming method that lets you see the skeleton of any English sentence at a glance. Once you can spot the subject, predicate, and modifiers like parts on a workbench, grammar stops being mysterious.",
            "One hundred short, practical lessons that take a learner from basic nouns and verbs to clean, well-built compound sentences.",
        ],
        "sourceNote": "Alonzo Reed & Brainerd Kellogg, Graded Lessons in English (1894). U.S. public domain (pre-1931). Source text from Project Gutenberg #7010 with Gutenberg boilerplate removed.",
        "searchAliases": ["grammar", "english", "sentence diagramming", "parts of speech", "reed kellogg", "punctuation"],
    },
    {
        "slug": "huxley-introductory-science-primer",
        "title": "Science Primers: Introductory",
        "fullTitle": "Science Primers: Introductory",
        "kind": "document",
        "shelf": "foundations",
        "author": "Thomas Henry Huxley",
        "date": "1880",
        "byline": "Thomas Henry Huxley (1880)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "huxley-introductory-science-primer.txt",
        "pg_id": 60289,
        "why": [
            "Huxley opens by noting that science is nothing more than trained and organized common sense. In a brisk, crystal-clear primer, he walks through matter, motion, water, air, living bodies, and how we test cause and effect.",
            "The best possible on-ramp to physics, chemistry, and biology before the equations show up.",
        ],
        "sourceNote": "Thomas Henry Huxley, Science Primers: Introductory (1880). U.S. public domain (pre-1931). Source text from Project Gutenberg #60289 with Gutenberg boilerplate removed.",
        "searchAliases": ["science primer", "scientific method", "nature", "matter", "huxley", "elementary science"],
    },

    # --- INTERMEDIATE (7) ---
    {
        "slug": "mcguffey-fourth-reader",
        "title": "McGuffey's Fourth Eclectic Reader",
        "fullTitle": "McGuffey's Fourth Eclectic Reader, Revised Edition",
        "kind": "document",
        "shelf": "intermediate",
        "author": "William Holmes McGuffey",
        "date": "1879",
        "byline": "William Holmes McGuffey · Revised Edition (1879)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "mcguffey-fourth-reader.txt",
        "pg_id": 14880,
        "why": [
            "By the Fourth Reader, the training wheels come off: full-length essays, historical narratives, poetry, articulation exercises, and vocabulary definitions that would make a modern middle-schooler sit up straight.",
            "A superb anthology for building reading stamina, oral delivery, and cultural literacy in one compact volume.",
        ],
        "sourceNote": "William Holmes McGuffey, McGuffey's Fourth Eclectic Reader, Revised Edition (1879). U.S. public domain (pre-1931). Source text from Project Gutenberg #14880 with Gutenberg boilerplate removed.",
        "searchAliases": ["fourth reader", "reading comprehension", "elocution", "literature", "mcguffey"],
    },
    {
        "slug": "strunk-elements-of-style",
        "title": "The Elements of Style (1918)",
        "fullTitle": "The Elements of Style (Original 1918 Cornell Edition)",
        "kind": "document",
        "shelf": "intermediate",
        "author": "William Strunk Jr.",
        "date": "1918",
        "byline": "William Strunk Jr. · Cornell University (1918)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "strunk-elements-of-style.txt",
        "pg_id": 37134,
        "why": [
            "Before E. B. White ever expanded it, Professor William Strunk Jr. printed this razor-sharp little booklet for his Cornell students and shouted 'Omit needless words!' three times in a row during lectures.",
            "Short enough to read in an afternoon and punchy enough to improve every manual, letter, and report you write for the rest of your life.",
        ],
        "sourceNote": "William Strunk Jr., The Elements of Style (1918 original Cornell edition; U.S. public domain pre-1931). Source text from Project Gutenberg #37134 with Gutenberg boilerplate removed.",
        "searchAliases": ["writing", "style", "composition", "strunk", "omit needless words", "grammar"],
    },
    {
        "slug": "brooks-composition-rhetoric",
        "title": "Composition-Rhetoric",
        "fullTitle": "Composition-Rhetoric",
        "kind": "document",
        "shelf": "intermediate",
        "author": "Stratton D. Brooks & Marietta Hubbard",
        "date": "1905",
        "byline": "Stratton D. Brooks & Marietta Hubbard (1905)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "brooks-composition-rhetoric.txt",
        "pg_id": 12088,
        "why": [
            "Strunk teaches you how to sharpen a sentence; Brooks and Hubbard teach you how to build an entire essay, speech, or argument from the ground up — narration, description, exposition, and persuasion.",
            "Packed with concrete models and exercises that show how clear organization does half the persuading before you even raise your voice.",
        ],
        "sourceNote": "Stratton D. Brooks & Marietta Hubbard, Composition-Rhetoric (1905). U.S. public domain (pre-1931). Source text from Project Gutenberg #12088 with Gutenberg boilerplate removed.",
        "searchAliases": ["rhetoric", "composition", "essay writing", "persuasion", "exposition", "brooks"],
    },
    {
        "slug": "wentworth-first-steps-in-algebra",
        "title": "The First Steps in Algebra",
        "fullTitle": "The First Steps in Algebra",
        "kind": "document",
        "shelf": "intermediate",
        "author": "George Albert Wentworth",
        "date": "1894",
        "byline": "G. A. Wentworth (1894)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "wentworth-first-steps-in-algebra.tex",
        "pg_id": 36670,
        "why": [
            "Algebra is the moment mathematics stops calculating one specific number and starts describing every similar problem at once. Wentworth's 1894 primer was famous for getting straight to the point with crisp examples and real word problems.",
            "Covers equations, factoring, fractions, simultaneous equations, and quadratics — everything you need to tackle geometry, physics, and calculus.",
        ],
        "sourceNote": "George Albert Wentworth, The First Steps in Algebra (1894). U.S. public domain (pre-1931). Normalized to clean prose and Unicode math from Project Gutenberg TeX edition #36670 with Gutenberg boilerplate removed.",
        "searchAliases": ["algebra", "equations", "factoring", "quadratics", "wentworth", "mathematics"],
    },
    {
        "slug": "marks-first-lessons-in-geometry",
        "title": "First Lessons in Geometry",
        "fullTitle": "Marks' First Lessons in Geometry: Objectively Presented",
        "kind": "document",
        "shelf": "intermediate",
        "author": "Bernhard Marks",
        "date": "1868",
        "byline": "Bernhard Marks · Principal, Lincoln School, San Francisco (1868)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "marks-first-lessons-in-geometry.txt",
        "pg_id": 54300,
        "why": [
            "Too many people hit Euclid cold and bounce right off the axioms. Bernhard Marks wrote this hands-on, visual geometry book so learners first see and draw lines, angles, triangles, polygons, and circles in the real world.",
            "Practical enough for laying out a timber frame or a garden plot, and the ideal ramp up to Euclid's formal proofs.",
        ],
        "sourceNote": "Bernhard Marks, Marks' First Lessons in Geometry (1868). U.S. public domain (pre-1931). Source text from Project Gutenberg #54300 with Gutenberg boilerplate removed.",
        "searchAliases": ["geometry", "angles", "triangles", "circles", "plane geometry", "marks"],
    },
    {
        "slug": "faraday-chemical-history-of-a-candle",
        "title": "The Chemical History of a Candle",
        "fullTitle": "The Chemical History of a Candle: A Course of Six Lectures",
        "kind": "document",
        "shelf": "intermediate",
        "author": "Michael Faraday",
        "date": "1861",
        "byline": "Michael Faraday · Edited by William Crookes (1861)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "faraday-chemical-history-of-a-candle.txt",
        "pg_id": 14474,
        "why": [
            "Michael Faraday — a self-taught bookbinder's apprentice who became one of history's greatest experimentalists — stood in front of a room full of teenagers in London and explained half of chemistry and physics using a single burning wax candle.",
            "Genuinely fun to read on a normal Tuesday, and proof that great science teaching never talks down to its audience.",
        ],
        "sourceNote": "Michael Faraday, The Chemical History of a Candle (1861, ed. William Crookes). U.S. public domain (pre-1931). Source text from Project Gutenberg #14474 with Gutenberg boilerplate removed.",
        "searchAliases": ["chemistry", "combustion", "candle", "faraday", "oxygen", "hydrogen", "science"],
    },
    {
        "slug": "martindale-natural-philosophy",
        "title": "First Lessons in Natural Philosophy",
        "fullTitle": "First Lessons in Natural Philosophy for Beginners",
        "kind": "document",
        "shelf": "intermediate",
        "author": "Joseph C. Martindale",
        "date": "1872",
        "byline": "Joseph C. Martindale, M.D. (1872)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "martindale-natural-philosophy.txt",
        "pg_id": 53778,
        "why": [
            "In 1872, 'natural philosophy' meant practical physics: gravity, levers, pulleys, water pressure, steam, heat, light, sound, electricity, and magnetism — explained in crisp question-and-answer format.",
            "If you want to understand why a siphon works, how a block-and-tackle multiplies force, or why lightning strikes, Martindale gives you the straight answer in two paragraphs.",
        ],
        "sourceNote": "Joseph C. Martindale, First Lessons in Natural Philosophy for Beginners (1872). U.S. public domain (pre-1931). Source text from Project Gutenberg #53778 with Gutenberg boilerplate removed.",
        "searchAliases": ["physics", "natural philosophy", "mechanics", "levers", "electricity", "heat", "light", "martindale"],
    },

    # --- ADVANCED (6) ---
    {
        "slug": "euclid-elements-books-1-6",
        "title": "The Elements of Euclid (Books I–VI)",
        "fullTitle": "The First Six Books of the Elements of Euclid",
        "kind": "document",
        "shelf": "advanced",
        "author": "Euclid (ed. John Casey)",
        "date": "1885",
        "byline": "Euclid · Edited with Copious Annotations by John Casey (1885)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "euclid-elements-books-1-6.html",
        "pg_id": 21076,
        "why": [
            "For over two thousand years, Euclid's Elements has been the world's premier gym for the human mind. Starting from five simple postulates, Euclid builds the entire cathedral of plane geometry brick by unassailable brick.",
            "John Casey's 1885 edition pairs clean English proofs with rich exercises — the same rigorous training that sharpened Abraham Lincoln's logic by firelight.",
        ],
        "sourceNote": "Euclid, The First Six Books of the Elements of Euclid, ed. John Casey (3rd ed., 1885). U.S. public domain (pre-1931). Parsed from Project Gutenberg HTML edition #21076 with Gutenberg boilerplate removed.",
        "searchAliases": ["euclid", "elements", "geometry", "proofs", "axioms", "deductive logic", "casey"],
    },
    {
        "slug": "thompson-calculus-made-easy",
        "title": "Calculus Made Easy",
        "fullTitle": "Calculus Made Easy: Being a Very-Simplest Introduction to Those Beautiful Methods of Reckoning",
        "kind": "document",
        "shelf": "advanced",
        "author": "Silvanus P. Thompson",
        "date": "1914",
        "byline": "Silvanus P. Thompson, F.R.S. · Second Edition (1914)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "thompson-calculus-made-easy.html",
        "pg_id": 33283,
        "why": [
            "Silvanus Thompson opens with the greatest prologue in textbook history: 'Considering how many fools can calculate, it is surprising that it should be thought either a difficult or a tedious task for any other fool to learn how to master the same tricks.'",
            "A century later, this is still the fastest, funniest, most intuitive way on Earth to learn derivatives, integrals, and differential equations.",
        ],
        "sourceNote": "Silvanus P. Thompson, Calculus Made Easy (2nd ed., 1914; first published 1910). U.S. public domain (pre-1931). Parsed from Project Gutenberg HTML edition #33283 with Gutenberg boilerplate removed.",
        "searchAliases": ["calculus", "derivatives", "integrals", "thompson", "differential", "mathematics"],
    },
    {
        "slug": "lavoisier-elements-of-chemistry",
        "title": "Elements of Chemistry",
        "fullTitle": "Elements of Chemistry, in a New Systematic Order, Containing All the Modern Discoveries",
        "kind": "document",
        "shelf": "advanced",
        "author": "Antoine-Laurent de Lavoisier",
        "date": "1790",
        "byline": "Antoine-Laurent de Lavoisier · Translated by Robert Kerr (1790)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "lavoisier-elements-of-chemistry.txt",
        "pg_id": 30775,
        "why": [
            "This is the book that ended alchemy and founded modern chemistry. Lavoisier insisted on weighing everything before and after a reaction, proving conservation of mass and giving us the systematic naming of elements, acids, and salts.",
            "Reading Lavoisier is like watching the lights turn on in a dark laboratory — complete with practical chapters on distillation, furnaces, and experimental apparatus.",
        ],
        "sourceNote": "Antoine-Laurent de Lavoisier, Elements of Chemistry, trans. Robert Kerr (1790). U.S. public domain (pre-1931). Source text from Project Gutenberg #30775 with Gutenberg boilerplate removed.",
        "searchAliases": ["chemistry", "lavoisier", "elements", "conservation of mass", "acids", "laboratory", "distillation"],
    },
    {
        "slug": "gray-elements-of-botany",
        "title": "The Elements of Botany",
        "fullTitle": "The Elements of Botany for Beginners and for Schools",
        "kind": "document",
        "shelf": "advanced",
        "author": "Asa Gray",
        "date": "1887",
        "byline": "Asa Gray · Harvard University (1887)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "gray-elements-of-botany.txt",
        "pg_id": 33757,
        "why": [
            "Asa Gray was the dean of American botany, and this textbook teaches you how to actually see plants — roots, stems, buds, leaves, flowers, pollination, seeds, and systematic classification.",
            "Whether you are saving heirloom seed, grafting fruit trees, or identifying wild edibles, Gray gives you the biological vocabulary and structure that turns guesswork into real plant literacy.",
        ],
        "sourceNote": "Asa Gray, The Elements of Botany for Beginners and for Schools (1887). U.S. public domain (pre-1931). Source text from Project Gutenberg #33757 with Gutenberg boilerplate removed.",
        "searchAliases": ["botany", "plants", "biology", "seeds", "flowers", "asa gray", "agriculture"],
    },
    {
        "slug": "boole-laws-of-thought",
        "title": "An Investigation of the Laws of Thought",
        "fullTitle": "An Investigation of the Laws of Thought, on Which Are Founded the Mathematical Theories of Logic and Probabilities",
        "kind": "document",
        "shelf": "advanced",
        "author": "George Boole",
        "date": "1854",
        "byline": "George Boole (1854)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "boole-laws-of-thought.tex",
        "pg_id": 15114,
        "why": [
            "George Boole asked a wild question in 1854: can human logic be written as exact algebra using 0 and 1? The answer was yes — and ninety years later, Claude Shannon used Boole's algebra to design the switching circuits behind every modern computer.",
            "A crown jewel for the advanced shelf: formal deductive logic, symbolic reasoning, and the mathematical foundations of probability in one landmark treatise.",
        ],
        "sourceNote": "George Boole, An Investigation of the Laws of Thought (1854). U.S. public domain (pre-1931). Normalized to clean prose and Unicode math from Project Gutenberg TeX edition #15114 with Gutenberg boilerplate removed.",
        "searchAliases": ["logic", "boolean algebra", "boole", "symbolic logic", "probability", "computing", "reasoning"],
    },
    {
        "slug": "bastiat-economic-sophisms",
        "title": "Economic Sophisms",
        "fullTitle": "Economic Sophisms (First & Second Series)",
        "kind": "document",
        "shelf": "advanced",
        "author": "Frédéric Bastiat",
        "date": "1873",
        "byline": "Frédéric Bastiat · Translated by Patrick James Stirling (1873)",
        "provenance": "us-public-domain-pre-1931",
        "source_file": "bastiat-economic-sophisms.txt",
        "pg_id": 44145,
        "why": [
            "Economics textbooks have a reputation for inducing sleep. Frédéric Bastiat is the glorious exception — a 19th-century French writer who dismantled bad economic arguments with razor wit, including the immortal petition of the candlemakers demanding the government block out the sun.",
            "Teaches trade, scarcity, incentives, and opportunity cost in crisp essays that make you laugh out loud while sharpening your civic judgment.",
        ],
        "sourceNote": "Frédéric Bastiat, Economic Sophisms (1845–1848), translated by Patrick James Stirling (1873). U.S. public domain (pre-1931). Source text from Project Gutenberg #44145 with Gutenberg boilerplate removed.",
        "searchAliases": ["economics", "political economy", "bastiat", "trade", "candlemakers", "sophisms", "civics"],
    },
]
