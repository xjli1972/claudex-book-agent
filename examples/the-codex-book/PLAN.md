# The Codex Book: plan, as finished

The chapter map and research areas of The Codex Book (29 chapters in 8 parts), kept as a worked
example of Phase 2 of the method. Word targets are prose words. The finished book is at
https://xjli1972.github.io/the-codex-book-public/.

## Numbers

| Measure | Value |
|---|---|
| Research notes | 8, about 1,240 anchored facts |
| Writer agents | 10, two or three chapters each; about 45 note errors corrected |
| Audit agents | 7; about 1,140 claims re-derived, about 100 errors fixed |
| Prose words | about 74,000 (about 88,000 with code and tables) |
| Diagrams | 27 archify diagrams |
| Code map rows | 215, all checked against the pinned commit |
| Outputs | EPUB (0 EPUBCheck errors), PDF (216 pages), Word |

## Research notes

| Note | Covers |
|---|---|
| r01-architecture-surfaces.md | crate layers, cli, npm wrapper, app-server protocol, TUI, exec, SDKs |
| r02-engine-core.md | ThreadManager, CodexThread, Session, Op/Event, tasks, turn loop |
| r03-model-context-compaction.md | model client, providers, retries, context assembly, AGENTS.md, compaction |
| r04-tools-execution.md | tool pipeline, exec, unified exec, apply_patch, code mode, other tools |
| r05-safety-sandbox-approvals.md | approvals, permission profiles, Seatbelt, Landlock/bwrap, Windows, execpolicy, network proxy, guardian |
| r06-mcp-extensions-agents.md | MCP, skills, plugins, hooks, extension API, multi-agent |
| r07-state-config-ops.md | rollouts, state DB, config, features, auth, otel, build/test/release, history |
| r08-public-sources.md | public OpenAI writing, cross-checked |

## Chapter map (draft; targets in words)

| Ch | File | Title | Words |
|---|---|---|---|
| 0 | ch00-how-to-read.md | How to Read This Book | 1,100 |
| | ch00z-part1.md | Part I. The Agent and Its Shape | |
| 1 | ch01-what-codex-is.md | What Codex Is | 2,400 |
| 2 | ch02-architecture.md | The Architecture at a Glance | 2,800 |
| 3 | ch03-one-turn.md | One Turn, End to End | 2,800 |
| | ch03z-part2.md | Part II. The Engine | |
| 4 | ch04-threads-sessions.md | Threads, Sessions, and the Protocol | 2,600 |
| 5 | ch05-turn-loop.md | The Turn Loop | 2,800 |
| 6 | ch06-model-client.md | Talking to the Model | 2,600 |
| 7 | ch07-context-window.md | Building the Context Window | 2,600 |
| 8 | ch08-compaction.md | Compaction and the Token Budget | 2,400 |
| | ch08z-part3.md | Part III. The Harness | |
| 9 | ch09-tool-system.md | The Tool System | 2,600 |
| 10 | ch10-running-commands.md | Running Commands | 2,600 |
| 11 | ch11-apply-patch.md | Editing Files with apply_patch | 2,400 |
| 12 | ch12-code-mode-and-more.md | Code Mode and the Other Tools | 2,200 |
| | ch12z-part4.md | Part IV. Safety | |
| 13 | ch13-approvals.md | Approvals and Permission Profiles | 2,600 |
| 14 | ch14-sandboxes.md | Operating-System Sandboxes | 2,800 |
| 15 | ch15-execpolicy.md | Execpolicy and Command Safety | 2,200 |
| 16 | ch16-network-guardian.md | The Network Proxy and the Guardian | 2,400 |
| | ch16z-part5.md | Part V. Extending Codex | |
| 17 | ch17-mcp.md | MCP: Tools from Other Processes | 2,600 |
| 18 | ch18-skills-plugins-hooks.md | Skills, Plugins, and Hooks | 2,600 |
| 19 | ch19-extension-api.md | The Extension API | 2,200 |
| 20 | ch20-multi-agent.md | Many Agents, One Tree | 2,600 |
| | ch20z-part6.md | Part VI. The Runtime and Its Surfaces | |
| 21 | ch21-app-server.md | The App Server and Its Protocol | 2,800 |
| 22 | ch22-tui.md | The Terminal UI | 2,400 |
| 23 | ch23-headless.md | Headless Codex: exec and the SDKs | 2,200 |
| | ch23z-part7.md | Part VII. Operating Codex | |
| 24 | ch24-persistence.md | Rollouts, State, and Resume | 2,600 |
| 25 | ch25-config-auth.md | Configuration, Features, and Sign-In | 2,600 |
| 26 | ch26-observe-test-ship.md | Observing, Testing, and Shipping | 2,600 |
| | ch26z-part8.md | Part VIII. Reference | |
| 27 | ch27-patterns.md | Design Patterns in Codex | 2,400 |
| 28 | ch28-glossary.md | Glossary | 1,500 |
