# Design notes

The frontend uses a dark interface with translucent panels, gradients, and motion for state changes. The implementation is primarily in `frontend/src/App.css`, `frontend/src/index.css`, and component-specific CSS files.

## Principles

- Keep the active conversation and selected personality easy to identify.
- Use motion to communicate state changes, not as decoration alone.
- Preserve readable contrast for text, controls, and error states.
- Keep keyboard and screen-reader behavior aligned with visible controls.
- Prefer reusable component styles over page-specific overrides.

## Main areas

- **Conversation setup:** personality selection and the start action.
- **Chat:** message history, recording controls, and response playback.
- **Voice library:** voice-sample upload, analysis, and preview controls.
- **Debate view:** participant selection, topic input, and transcript output.

## Styling guidance

Use the existing color and spacing tokens before introducing new hard-coded values. New controls need visible focus styles, accessible labels, and states for loading, disabled, empty, and error conditions. Test layout changes at narrow and wide viewport widths.

## Accessibility checks

- Navigate primary flows using only a keyboard.
- Ensure icon-only controls have accessible names.
- Do not rely on color alone to communicate status.
- Respect reduced-motion preferences for nonessential animation.
- Verify dialog-like views retain a sensible focus order.

Visual changes should be reviewed in the browser alongside the relevant component tests.
