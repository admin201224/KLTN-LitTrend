---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8, 9]
inputDocuments: ["prd.md", "product-brief-LitTrendAI.md", "product-brief-LitTrendAI-distillate.md"]
---

# UX Design Specification KLTN

**Author:** Linh
**Date:** 2026-04-13

---

<!-- UX design content will be appended sequentially through collaborative workflow steps -->

## Executive Summary

### Project Vision

LitTrend AI is a B2B SaaS platform powered by a Multi-Agent System architecture, functioning as an "intelligent editorial committee" to analyze and forecast the commercial potential of web fiction IP (Intellectual Property). Beyond its business utility, the project serves as a thesis defense artifact, meaning the UX must not only optimize the IP acquisition workflow but also visually demonstrate complex technical architecture (Cyclic Logic debates, RAG pipeline, LangGraph state machine) in a way that is immediately convincing to an academic evaluation panel.

### Target Users

1. **IP Acquisition Managers (Publishers / Film Studios):** Professionals who need to overcome the "text overload" problem and reduce guesswork when purchasing literary IP rights. They require clean, intuitive dashboards with commercial scoring (Leaderboard), trend charts, and professional Executive Summary exports.
2. **Academic Evaluation Committee:** Technical evaluators who need full observability into system behavior â€” they want to see the agents' real-time reasoning, Vector DB (Qdrant) connectivity status, agent cross-validation (Cyclic Logic), and LangSmith tracing. For them, the "debug view" is as important as the analytics dashboard.

### Key Design Challenges

- **Visualizing Abstract Processes:** Rendering the "Cyclic Logic" mechanism (agents debating and cross-checking outputs) and "Time Travel" (rewinding to a prior processing step with adjusted LLM parameters) in a UI that is understandable without overwhelming non-technical users.
- **Managing Long Wait States:** A full analysis pipeline can take several minutes. The system must maintain user trust through rich, real-time progress indicators (streaming agent logs, step-by-step status updates) so the wait feels productive and transparent, not broken.
- **Dual Audience Information Architecture:** The interface must simultaneously serve a business-facing view (clean charts, KPIs, summary cards) and a technical debug view (agent conversation logs, graph state, model routing decisions) without each compromising the other.

### Design Opportunities

- **Premium Visual Identity:** Leverage a high-end dark-mode aesthetic with glassmorphism panels, vibrant accent colors (Cyan, Purple, gradient Blues), and micro-animations to create an immediate "Wow" first impression that communicates technical sophistication.
- **Simulating a Real Editorial Room:** Design the "Run Analysis" flow as a cinematic, stage-by-stage experience that literally shows agents "talking to each other" â€” making the multi-agent architecture the hero of the interface, not a hidden backend detail.


## Core User Experience

### Defining Experience

The defining experience of LitTrend AI is a two-act flow:
1. **Act 1 - Input & Witness:** The user submits a novel link or text, triggers the analysis, and watches the multi-agent system process the content in real-time (the "editorial room" comes alive). This act must feel powerful and impressive.
2. **Act 2 - Read & Export:** The user reviews a beautifully composed analytics dashboard and exports a professional PDF report with one click. This act must feel polished and trustworthy.

The product's core value is experienced when the transition from "raw text in" to "beautiful, shareable report out" feels effortless and even cinematic.

### Platform Strategy

- **Primary Platform:** Web browser, desktop-first (minimum 1280px viewport)
- **Interaction Model:** Mouse and keyboard; no touch or mobile requirement for MVP
- **Browser Support:** Modern evergreen browsers (Chrome, Edge, Firefox)
- **Deployment Context:** Local or hosted demo environment for thesis defense; performance on a projected screen is a key design consideration (high contrast, large readable text, vivid chart colors)

### Effortless Interactions

The following interactions must require zero friction or cognitive overhead:
- **Submitting a novel for analysis:** Paste a link or text then single button click then done. No configuration dialogs, no required fields beyond the input itself.
- **Reading the results:** Every chart, score, and summary must be self-explanatory at a glance. Users should not need to hover over tooltips to understand the data.
- **Exporting the PDF report:** A single prominent "Export PDF" button generates and downloads a fully formatted, professional report. No settings, no previews required.

### Critical Success Moments

1. **The "Wow" Moment (Demo):** When the agent activity log panel lights up and shows agents actively communicating — scraper feeds data to analyzer, analyzer challenges forecaster — the viewer realizes this is not a static dashboard but a live intelligent system. This must be visually spectacular.
2. **The "Trust" Moment (Business User):** When the IP Scoring Leaderboard loads and the target novel appears with a clear commercial score and rationale, the user trusts the system's judgment over their gut feeling.
3. **The "Professional" Moment (Export):** When the downloaded PDF opens and looks like a McKinsey-grade analyst report — clean layout, branded charts, executive summary — the user feels confident sharing it with decision-makers.

### Experience Principles

1. **Beauty is a Feature:** The visual design is not decoration — it IS part of the product's value proposition. Premium dark-mode aesthetics signal intelligence and reliability.
2. **Make the Machine Visible:** The multi-agent process must never be a black box. Real-time agent communication logs should be a first-class UI element, not a hidden debug panel.
3. **One Action, Full Value:** Every primary task (submit, analyze, export) should resolve in a single deliberate user action. No multi-step wizards for core flows.
4. **Data Speaks for Itself:** Every visualization must be immediately interpretable. Titles, labels, and color choices must eliminate the need for external explanation.

## Desired Emotional Response

### Primary Emotional Goals

The overriding emotional goal of LitTrend AI is to make users feel **Powerful and Impressive** - as if they command a sophisticated AI research team that does in minutes what would take a human analyst days. The secondary goal is **Confidence**: users must trust the output enough to act on it (sign a contract, present findings to a board, award full marks at a thesis defense).

### Emotional Journey Mapping

| Stage | User Action | Desired Emotion | How We Achieve It |
|---|---|---|---|
| **Discovery / First Load** | Opens the app for the first time | Awe and Curiosity | Premium dark-mode hero UI, animated gradient background, bold product tagline |
| **Input** | Pastes a novel URL or file | Anticipation and Excitement | Glowing input field, bold "Run Analysis" CTA button with subtle pulse animation |
| **Processing / Wait** | Watches agents work | Fascination and Trust | Live agent chat log stream, step indicators, Qdrant status badge - the "editorial room" in action |
| **Results** | Reads the dashboard | Impressed and Convinced | Rich charts with smooth entrance animations, IP Leaderboard, color-coded scoring |
| **Export** | Downloads PDF | Pride and Professionalism | Instant download, report that looks boardroom-ready; user feels they produced something of value |
| **Returning** | Opens app again | Familiarity and Mastery | Consistent layout, no re-learning curve; system feels like a trusted tool |

### Micro-Emotions

- **Confidence (not Skepticism):** Achieved through transparent agent logs and cited data sources. Users see WHY the system scored a novel, not just WHAT score it gave.
- **Excitement (not Anxiety):** During the wait state, streaming logs replace the anxiety of "is this working?" with the excitement of watching intelligence unfold in real time.
- **Accomplishment (not Frustration):** The single-click export flow ensures users end every session with a tangible deliverable in hand.
- **Delight (not mere Satisfaction):** Micro-animations on chart entry, agent avatar icons, and a subtle success visual on analysis completion transform functional events into memorable moments.

### Design Implications

- **Awe - Visual Spectacle:** Use a dark background (#0d0f14) with vibrant cyan/purple gradients and glassmorphism cards. The first screen must communicate "this is not a normal dashboard."
- **Trust - Transparency First:** Agent log panel is always visible during processing — never hidden behind a loading spinner. Show model names, timestamps, and confidence scores.
- **Pride - Report Quality:** The PDF export must include the LitTrend AI logo, branded color charts, page numbers, and an executive summary. A cheap-looking export destroys the "professional moment."
- **Fascination - Animation with Purpose:** Chart data animates in on load. Agent messages appear with typing indicators. Progress stages illuminate sequentially like a pipeline diagram.

### Emotional Design Principles

1. **Never leave users in the dark:** Every system state (loading, processing, complete, error) communicates clearly and visually. Silence equals anxiety.
2. **Reward curiosity:** Hovering over chart elements, agent names, or score badges reveals helpful context — encouraging exploration without forcing it.
3. **Let success feel earned:** When analysis completes, mark it with a distinct success state (green completion badge, subtle animation) so users feel the satisfaction of closure.
4. **Design for the audience's audience:** The user showing this at a thesis defense is performing for a committee. The UI must make THEM look impressive — not just get the job done.

## UX Pattern Analysis & Inspiration

### Inspiring Products Analysis

**1. Perplexity AI (perplexity.ai)**
- What they do well: Makes AI reasoning transparent - shows sources, thinking steps, and citations inline. The "thinking process" is visible, not hidden.
- UX lesson: Transparency of AI reasoning = trust. Agent logs in LitTrend AI should follow this pattern: show what each agent "read" and "concluded," not just the final answer.
- Visual lesson: Clean dark interface with a strong central input bar as the hero element.

**2. Grafana / Retool (Data Dashboards)**
- What they do well: Dense data visualization that stays readable. Panel-based layout with resizable, self-contained widgets. Status indicators (green/red) for system health.
- UX lesson: The Qdrant connection badge and Agent status panels should use this color-coded system health pattern. Multiple charts coexist without visual chaos via consistent grid.
- Visual lesson: Dark backgrounds make colorful data visualizations pop dramatically - confirming our dark-mode-first strategy.

**3. Linear / Notion (Modern Productivity SaaS)**
- What they do well: Feels fast, beautiful, and premium without being flashy. Typography hierarchy is extremely clean. Empty states are helpful, not barren.
- UX lesson: LitTrend AI should avoid visual noise. Every element on screen earns its place. Empty state (no analysis yet) should guide users to their first action, not confuse them.
- Visual lesson: Glassmorphism panels with subtle borders create depth without clutter.

### Transferable UX Patterns

**Navigation Patterns:**
- **Single-page dashboard layout** (Grafana-style): All critical information visible on one scrollable page. No deep navigation trees. Tabs only for secondary views (Results vs. Agent Logs vs. Debug Trace).
- **Sticky hero input bar** (Perplexity-style): The "Enter novel URL" input remains accessible at the top at all times, so users can immediately start a new analysis from any scroll position.

**Interaction Patterns:**
- **Progressive disclosure for agent details** (expand/collapse log entries): Show high-level agent status by default; let users click to expand individual agent reasoning chains.
- **One-click primary action** (everywhere): "Run Analysis" and "Export PDF" are always large, prominent, and require exactly one click. Never buried in menus.
- **Live streaming updates** (terminal/log style): Agent activity scrolls in real-time like a terminal output - familiar, trustworthy, and visually engaging.

**Visual Patterns:**
- **Color-coded agent roles:** Each agent (Scraper, Analyzer, Forecaster) has a distinct accent color (Blue, Cyan, Purple) used consistently across logs, charts, and status badges.
- **Glassmorphism panels on dark backgrounds:** Cards use background: rgba(255,255,255,0.05) with backdrop-filter: blur() and subtle borders.
- **Gradient accent headers:** Section headers use brand gradient (cyan-to-purple) to create visual hierarchy and brand consistency.

### Anti-Patterns to Avoid

- **Loading spinner as the only feedback:** A spinner alone during a 3-minute analysis = user assumes it is broken. Always show progressive, meaningful activity.
- **Modal-heavy flows:** Avoid configuration modals before running analysis. All settings should be collapsible inline, not blocking dialogs.
- **Flat/light design:** A light-mode interface would conflict with the "premium AI platform" narrative. Dark mode is non-negotiable for this product's identity.
- **Static charts:** Charts that appear without animation feel cheap. Entrance animations (even 400ms ease-in) elevate perceived quality dramatically.
- **Unlabeled axes:** Academic evaluators and business users will scrutinize chart data. Every axis, legend, and data point must be clearly labeled.

### Design Inspiration Strategy

**Adopt directly:**
- Perplexity's transparency pattern: Always-visible agent reasoning log
- Grafana's color-coded status system: Agent role colors and system health badges
- Linear's typography hierarchy: Clean section headers, consistent spacing scale

**Adapt for LitTrend AI:**
- Grafana's panel grid: Simplify to a curated set of 6 fixed panels (not user-configurable) since this is a demo product, not a general-purpose tool
- Terminal-style streaming logs: Style with brand colors and agent avatars instead of raw monospace text, to bridge technical and non-technical audiences

**Avoid entirely:**
- Wizard-based multi-step forms
- Infinite scroll data tables without summary (use Leaderboard cards instead)
- Auto-playing audio or video feedback (thesis defense context = silent environment)

## Design System Foundation

### Design System Choice

**Selected Approach: Custom Design System built on Vanilla CSS + Chart.js**

Rather than adopting a third-party component library (Material UI, Ant Design, Chakra), LitTrend AI will use a hand-crafted CSS design system. This aligns with the project existing codebase (already built with HTML/CSS/JS + Chart.js) and is the only way to achieve the precise glassmorphism aesthetic and custom animations that define the product visual identity.

### Rationale for Selection

1. **Full aesthetic control:** Glassmorphism, custom gradients, and agent avatar animations cannot be achieved cleanly inside component library constraints without significant fighting.
2. **Existing codebase alignment:** Previous iterations of LitTrend AI dashboard were built in vanilla HTML/CSS/JS - continuing this approach avoids framework migration risk before the deadline.
3. **Demo performance:** No framework overhead means the dashboard loads instantly and renders at 60fps, critical for projected-screen presentations.
4. **Single developer velocity:** A design token system in CSS Custom Properties provides enough system structure for one developer without framework complexity.

### Implementation Approach

**CSS Design Tokens (via Custom Properties):**

Core color palette:
- --color-bg-primary: #0d0f14
- --color-bg-secondary: #13151c
- --color-accent-cyan: #00d4ff
- --color-accent-purple: #8b5cf6
- --color-accent-gradient: linear-gradient(135deg, #00d4ff, #8b5cf6)
- --color-text-primary: #f1f5f9
- --color-text-secondary: #94a3b8
- --color-success: #10b981

Glassmorphism tokens:
- --glass-bg: rgba(255, 255, 255, 0.04)
- --glass-border: rgba(255, 255, 255, 0.1)
- --glass-blur: blur(12px)

Typography:
- --font-primary: 'Inter', sans-serif
- --font-mono: 'JetBrains Mono', monospace

**Core Component Set:**
- `glass-card` - The primary panel container (glassmorphism)
- `agent-badge` - Color-coded agent role indicator
- `status-pill` - System health indicators (Qdrant: Connected)
- `chart-panel` - Chart.js wrapper with branded styling
- `agent-log` - Scrolling terminal-style log stream
- `btn-primary` / `btn-export` - CTA buttons with gradient/glow effects

### Customization Strategy

- **Google Fonts:** Inter (UI text) + JetBrains Mono (agent logs)
- **Chart.js theming:** All charts share the same brand color array: #00d4ff, #8b5cf6, #10b981, #f59e0b, #ef4444
- **Animation library:** CSS keyframe animations only (no external animation libraries) to keep bundle size minimal and performance maximum
- **PDF Export:** html2pdf.js or jsPDF to convert the results section to a branded PDF matching the on-screen visual identity as closely as possible

## 2. Core User Experience

### 2.1 Defining Experience

**LitTrend AI defining experience:** "Paste a novel link - watch a team of AI agents analyze it in real time - receive a professional investment report."

This is the product in one sentence. Every UX decision flows from it:
- The INPUT must be effortless (paste, click once)
- The PROCESS must be visually spectacular (agents visible, active, discussable)
- The OUTPUT must be professionally impressive (beautiful dashboard + downloadable PDF)

### 2.2 User Mental Model

**Current mental model (before LitTrend AI):** Users are accustomed to:
- Submitting a URL to a tool and waiting for a black-box result (e.g., SEO analyzers)
- Having no visibility into what the AI is doing or why it concluded what it did
- Receiving plain-text or spreadsheet outputs they must interpret themselves

**Expectation shift LitTrend AI creates:**
- From "black box result" to "transparent, watchable AI team working live"
- From "text output I must format" to "boardroom-ready report I can share now"
- From "I trust or distrust the AI blindly" to "I watched it reason, so I trust it"

**Where users might be confused:**
- What "agents" actually are (need visual labels: Scraper Bot, Literary Analyzer, Market Forecaster)
- Whether the system is still running or has frozen (need real-time heartbeat indicators)
- How to interpret commercial scores without context (need inline score explanations)

### 2.3 Success Criteria

The core experience is successful when:
1. **Speed of first value:** User sees the first agent log entry within 3 seconds of pressing "Run Analysis" - instant feedback that the system is alive.
2. **Comprehension without explanation:** A first-time visitor observing the demo understands what is happening without needing narration from the presenter.
3. **Report shareability:** The exported PDF can be sent to a non-technical stakeholder (publisher executive) and understood without any additional context.
4. **Zero dead states:** At no point during the analysis does the UI show a blank or frozen state. Loading = visible progress. Always.

### 2.4 Novel UX Patterns

**Established (familiar - no user education needed):**
- Text input + submit button (universal web pattern)
- Dashboard with chart cards (Grafana/Analytics pattern)
- Download button for report export

**Novel (requires thoughtful visual design):**
- **Live multi-agent conversation log:** Users have never "watched" multiple AI agents debate and hand off tasks to each other. This requires a dedicated UI panel with clear agent avatars, role labels, and message timestamps - designed like a team chat (Slack-like) rather than a raw terminal.
- **Agent-annotated charts:** Charts where hovering reveals "This data was provided by the Literary Analyzer Agent" - connecting visual output back to the agent that produced it.

### 2.5 Experience Mechanics

**The Core "Run Analysis" Flow:**

**1. Initiation:**
- Hero section at top of page with a large, glowing text input field
- Placeholder text: "Paste a Wattpad, AO3, or novel URL here..."
- A bold, gradient "Run Analysis" button pulses with a subtle animation to invite action
- Qdrant status badge visible: "Qdrant: Connected" (green) - signals system is ready

**2. Interaction (Processing Phase):**
- Button transitions to "Analyzing..." state with a spinner icon
- A dedicated "Agent Activity" panel slides open below
- Three agent cards appear sequentially: [Scraper] then [Literary Analyzer] then [Market Forecaster]
- Each card shows: agent name, role icon, current action, and a live message stream in monospace font with brand color highlights
- A progress bar at the top of the agent panel shows overall pipeline completion (0% to 100%)
- Cyclic Logic moments: When Analyzer challenges Forecaster, both cards highlight briefly with a "cross-checking" badge visible between them

**3. Feedback:**
- Each completed agent sub-task is marked with a green checkmark in the log
- Dashboard panels animate in one by one (staggered 150ms delay each) as data becomes available

**4. Completion:**
- Hero section transitions: "Run Analysis" button becomes "New Analysis" (secondary style)
- A success banner appears: "Analysis Complete - 3 agents, 47 sources processed"
- "Export PDF Report" button appears prominently with a download icon, pulsing once to draw attention
- User can now scroll through all charts, the IP Leaderboard, and the Executive Summary cards

## Visual Design Foundation

### Color System

**Brand Identity:** Dark, premium, intelligence-forward

| Token | Value | Usage |
|---|---|---|
| --color-bg-primary | #0d0f14 | Main page background |
| --color-bg-secondary | #13151c | Card/panel backgrounds |
| --color-bg-tertiary | #1a1d27 | Hover states, nested panels |
| --color-accent-cyan | #00d4ff | Primary accent, links, active states |
| --color-accent-purple | #8b5cf6 | Secondary accent, tags, forecaster agent |
| --color-accent-gradient | 135deg, #00d4ff to #8b5cf6 | Primary CTAs, section headers, highlights |
| --color-text-primary | #f1f5f9 | Headings, primary labels |
| --color-text-secondary | #94a3b8 | Body text, metadata, captions |
| --color-text-muted | #475569 | Disabled states, dividers |
| --color-success | #10b981 | Completion states, Qdrant badge |
| --color-warning | #f59e0b | Mid-score alerts |
| --color-error | #ef4444 | Error states, low-score indicators |
| --glass-bg | rgba(255,255,255,0.04) | Glassmorphism card fill |
| --glass-border | rgba(255,255,255,0.10) | Glassmorphism card border |

**Agent Role Colors:**
| Agent | Color | Hex |
|---|---|---|
| Scraper | Blue | #3b82f6 |
| Literary Analyzer | Cyan | #00d4ff |
| Market Forecaster | Purple | #8b5cf6 |

**Accessibility:** All text/background combinations target WCAG AA (4.5:1 contrast ratio minimum).

### Typography System

**Font Stack:**
- UI Text: Inter (Google Fonts) - clean, modern, legible at all sizes
- Agent Logs / Code: JetBrains Mono (Google Fonts) - monospace, technical credibility
- Fallback: system-ui, -apple-system, sans-serif

**Type Scale:**
| Token | Size | Weight | Usage |
|---|---|---|---|
| --text-xs | 11px | 400 | Timestamps, micro-labels |
| --text-sm | 13px | 400 | Agent log messages, captions |
| --text-base | 15px | 400 | Body text, card descriptions |
| --text-lg | 18px | 500 | Card titles, section labels |
| --text-xl | 22px | 600 | Sub-headings |
| --text-2xl | 28px | 700 | Dashboard section headers |
| --text-3xl | 36px | 800 | Hero headline, IP score numbers |

Line Heights: Body: 1.6 / Headings: 1.2 / Mono logs: 1.5

### Spacing & Layout Foundation

**Base Unit:** 8px grid (all spacing is a multiple of 8)

**Spacing Scale:**
- --space-xs: 4px, --space-sm: 8px, --space-md: 16px
- --space-lg: 24px, --space-xl: 32px, --space-2xl: 48px, --space-3xl: 64px

**Page Layout:**
- Max content width: 1440px, centered
- Side padding: 32px (desktop)
- Main grid: 12-column with 24px gutters
- Dashboard panels: 2-column or 3-column CSS Grid depending on chart size

**Layout Principles:**
1. Generous internal padding: Each glass card uses 24px internal padding
2. Purposeful whitespace: 48px vertical gap between major dashboard sections
3. Z-axis depth: Hero panel sits visually above the dashboard grid via box-shadow layering

### Accessibility Considerations

- Contrast: All text meets WCAG AA minimum (4.5:1). Active accent cyan (#00d4ff) on dark bg (#0d0f14) achieves approximately 8.5:1.
- Focus states: All interactive elements have a visible 2px cyan outline on keyboard focus
- Reduced motion: Animations respect prefers-reduced-motion media query
- Font sizing: Base font 15px ensures legibility on projected screens at distance (thesis defense context)
- Color not sole indicator: Status states use both color + icon. E.g., success = green + checkmark

## Design Direction Decision

### Design Directions Explored

Three distinct design directions were generated and evaluated, each applying the established design system (dark-mode, glassmorphism, cyan/purple palette) in a fundamentally different layout and interaction philosophy:

**Direction A — "Command Center":** Dense analytics grid, all charts visible simultaneously, Agent activity log in a fixed right sidebar. Optimized for power users who want maximum data density.

**Direction B — "Editorial Flow":** Single-column narrative layout with a large hero input section. During analysis, the pipeline visualization becomes the centerpiece. Charts reveal progressively below. The most cinematic and "Wow" experience.

**Direction C — "Split Intelligence":** Fixed 65/35 split layout — analytics dashboard on the left, Agent Hive Mind panel on the right. Both panels always co-visible and independently scrollable. Best demonstrates the multi-agent architecture to technical evaluators.

### Chosen Direction

**Primary: Direction B (Editorial Flow) as the main presentation layer, enhanced with elements from Direction C (Split Intelligence) for the academic debug view.**

- Default view = Direction B's editorial, narrative flow (best PDF export journey and best demo wow moment)
- A "Developer / Debug Mode" toggle reveals a Direction C-style split view (agent panels always visible alongside analytics)

### Design Rationale

1. **Direction B wins for the thesis defense demo:** The cinematic reveal of agents working in real-time, followed by charts animating into view, is the most impressive sequence for a room full of observers. The single-column flow is also the best "story" for the Export PDF flow — user scrolls top-to-bottom through analysis results.
2. **Direction C elements are essential for academic credibility:** Professors evaluating the multi-agent architecture need to see agents debugging each other. A "debug mode" toggle exposing the split view satisfies this without sacrificing the elegant default experience.
3. **Direction A is too dense for demo context:** A 3-minute analysis finishing with a crowded grid of 4 simultaneous charts is harder to narrate and harder to project clearly on a screen.

### Implementation Approach

- Default page layout: Editorial Flow (Direction B structure)
- Hero section: 380px min-height, centered, radial gradient background
- Analysis pipeline: Expandable center panel with stage indicators and agent log stream
- Results reveal: Staggered animation (150ms delay per card) as data arrives
- Debug mode: A toggle button in the header switches to side-by-side agent/analytics view
- Export PDF: Captures the results section only (not the hero or processing panels)
- HTML file for design review: `_bmad-output/planning-artifacts/ux-design-directions.html`
