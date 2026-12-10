# The shape of the book

The Codex Book's structure works for most systems: start with the whole, go layer by layer from the
core outward, then cover operations, and end with reference chapters. Rename the parts to match the
layers your survey found.

## Parts

| Part | Role | The Codex Book |
|---|---|---|
| Front | How to read the book, reading paths by role | 0 How to Read This Book |
| I. The system and its shape | What it is, the architecture at a glance, one operation end to end | 1 What Codex Is; 2 The Architecture at a Glance; 3 One Turn, End to End |
| II. The core | The central engine: its state, its main loop, its key algorithms | 4 Threads, Sessions, and the Protocol; 5 The Turn Loop; 6 Talking to the Model; 7 Building the Context Window; 8 Compaction and the Token Budget |
| III. The machinery around the core | The layer that turns decisions into actions | 9 The Tool System; 10 Running Commands; 11 Editing Files with apply_patch; 12 Code Mode and the Other Tools |
| IV. Safety and trust | Permissions, isolation, policy | 13 Approvals and Permission Profiles; 14 Operating-System Sandboxes; 15 Execpolicy and Command Safety; 16 The Network Proxy and the Guardian |
| V. Extending it | Plugins, protocols, extension APIs, composition | 17 MCP; 18 Skills, Plugins, and Hooks; 19 The Extension API; 20 Many Agents, One Tree |
| VI. Runtime and surfaces | Servers, protocols, clients, user interfaces, SDKs | 21 The App Server and Its Protocol; 22 The Terminal UI; 23 Headless Codex: exec and the SDKs |
| VII. Operating it | Persistence, configuration, observability, testing, release | 24 Rollouts, State, and Resume; 25 Configuration, Features, and Sign-In; 26 Observing, Testing, and Shipping |
| VIII. Reference | Patterns and glossary | 27 Design Patterns in Codex; 28 Glossary |

A smaller repository may need only five parts and 15 chapters. Keep Part I, the core, operations, and
the reference part; merge the rest by subsystem.

## File names

- Chapters: `book/chNN-<slug>.md`, numbered from `ch00`.
- Part pages sort just before their first chapter: `book/ch00z-part1.md`, `book/ch03z-part2.md`, and
  so on. A part page is `# Part N. Title {.part}` plus one line.
- The build concatenates `book/ch*.md` in name order, so the names are the table of contents.

## Chapter archetypes

| Archetype | Use for | Diagram type | Typical extras |
|---|---|---|---|
| Overview | What it is, the architecture | `architecture` or `tree` | a table of layers or crates |
| Trace | One operation end to end | `sequence` | numbered steps tied to functions |
| Mechanism | A loop, an algorithm, a state machine | `lifecycle` or `workflow` | math for anything computed |
| Data path | Context assembly, persistence, config layering | `dataflow` | a worked example of the data |
| Policy | Permissions, rules, safety decisions | `workflow` | a decision table |
| Protocol | Wire formats, APIs, client protocols | `sequence` | real messages as JSON |
| History | Releases, evolution of a subsystem | `timeline` | dates read from the code or tags |
| Patterns | The design patterns across the book | `tree` | a table: pattern, where, why |
| Glossary | Terms | none | a table: term, meaning, chapters |

## Every chapter has

1. `# N. Title`, then a `::: bigidea` box of one or two sentences.
2. Opening paragraphs: why it matters and what the chapter covers.
3. `## The picture`: one archify diagram and a walkthrough paragraph.
4. Teaching sections with H3 subsections, code excerpts of at most 25 lines, tables, worked examples,
   and numbered equations where the code computes something.
5. A `::: status` box where maturity labels or platform limits apply.
6. `## What breaks`: a table of Symptom, Cause, Check.
7. `## Code map`: 4 to 8 rows of What it is, `key:path`, `Identifier`. `tools/check_codemap.py`
   checks that every path exists and contains its identifier.
8. `## Recall check`: five bold questions, each answered on the next line.

See `assets/EXAMPLE-CHAPTER.md` in any book project for a complete chapter in this shape.
