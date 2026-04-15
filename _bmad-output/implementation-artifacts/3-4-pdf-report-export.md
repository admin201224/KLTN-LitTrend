# Story 3.4: PDF Report Export

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user**,
I want to click "Export PDF Report" and download a professionally branded PDF containing all charts and summary cards,
so that I can share the analysis with stakeholders or submit it as evidence in an IP acquisition decision.

## Acceptance Criteria

1. **Given** the analysis results section is fully populated and user clicks "Export PDF Report".
2. **When** `html2pdf.js` executes the export.
3. **Then** a PDF file downloads named `littrend-report-{run_id}.pdf`.
4. **And** the PDF captures ONLY the results section (charts + summary cards) — hero input and agent activity panel are excluded (UX-DR14).
5. **And** the exported PDF uses dark background (`#0d0f14`) and brand colors matching the on-screen visual identity (UX-DR14).
6. **And** all 5 charts are fully rendered (not blank) in the exported PDF.
7. **And** the export completes in under 10 seconds for a standard analysis result.

## Tasks / Subtasks

- [x] Integrate `html2pdf.js` in `frontend/index.html`
  - [x] Add the CDN script tag for `html2pdf.js`.
- [x] Implement export logic in `frontend/js/app.js`
  - [x] Create `exportReport()` function.
  - [x] Configure `html2pdf` options:
    - `filename`: `littrend-report-${runId}.pdf`
    - `image`: `{ type: 'jpeg', quality: 0.98 }`
    - `html2canvas`: `{ scale: 2, backgroundColor: '#0d0f14', logging: false }`
    - `jsPDF`: `{ unit: 'in', format: 'letter', orientation: 'portrait' }`
  - [x] Target the results container for capture.
  - [x] Handle the pulse animation and button state during export.

## Dev Notes

- **Client-Side Export**: Using `html2pdf.js` (a wrapper for `html2canvas` and `jsPDF`) is the selected approach to avoid server-side overhead and ensure what the user sees is what they get.
- **Background Color**: Ensure `html2canvas` is configured with the correct background color (`#0d0f14`) so the glassmorphism effects look correct in the PDF.
- **Canvas Rendering**: Sometimes `html2canvas` captures blank Chart.js canvases if they haven't finished animating or if the browser hasn't repainted. Ensure the export is triggered *after* charts are stable.
- **Exclusion**: Use CSS or specific selectors to exclude the hero and processing sections from the export.

### Project Structure Notes

- `frontend/index.html`: Add `html2pdf.js` CDN.
- `frontend/js/app.js`: Implementation of the export function.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 3.4: PDF Report Export]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR14]
- [Source: _bmad-output/planning-artifacts/architecture.md#Decision Impact Analysis — Report generation]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `frontend/index.html`
- `frontend/js/app.js`
