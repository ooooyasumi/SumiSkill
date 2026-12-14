---
name: restrained-ui_SUMI
description: Design and refine HTML/Web, Android, desktop, and other user-facing interfaces by removing redundant prompts, repetitive explanations, and decorative copy, achieving restrained UI through conventional interactions, concise functional labels, limited visual hierarchy, and refined typography. Use for UI creation, page refactoring, and UI review; do not use for pure backend tasks or standalone prose writing.
author: ooooyasumi
repository: https://github.com/ooooyasumi/SumiSkill
---

# Restrained UI

Make interfaces feel as natural and usable as mature software: copy serves tasks, controls express actions, and typography establishes order. Respect user-specified branding, platform conventions, and existing design systems; reduce noise within those constraints without silently changing product functionality.

## Copy & Interaction

Evaluate every piece of visible text to verify whether it performs a concrete function: identifying a location or object, expressing an action, displaying content or state, explaining a necessary constraint, or helping recover from an error. Delete any text without a clear purpose. User content such as articles, messages, and business data is not interface chrome and must not be altered or trimmed.

- **Name labels directly**: Use "Settings", "Save", "Export" instead of "Settings Center — Manage your personalized experience" or "Click here to save". When distinguishing targets is needed, use "Save Copy" or "Export PDF" — never sacrifice accuracy just to reduce word count.
- **Avoid filler copy**: Do not add a subtitle under every heading, do not attach an explanation to every button, and do not display self-promotional blurbs like "Minimalist Design", "Responsive Layout", or "Easy to Use" on the page. Put technical implementation notes, demo explanations, and developer remarks in delivery notes instead.
- **Eliminate permanent tutorial hints**: Do not persistently display instructional hints like "Click to enlarge", "Click to view details", "Clickable", or "Scroll down". Express affordance through platform-familiar buttons, links, thumbnails, disclosure arrows, selected states, and feedback — and actually implement the corresponding behavior.
- **Do not replace all buttons with icons**: Use icons for familiar, unambiguous actions; keep concise text for unfamiliar or critical actions. Give icon-only controls accessible names; desktop apps may supplement with hover tooltips and keyboard focus hints, while touch interfaces must never rely on hover to understand or complete a task.
- **Reveal secondary explanations on demand**: Place explanations of complex options inside help triggers, expandable sections, or contextual tooltips. Never hide essential information where users cannot find it.
- **Keep explicit labels on form inputs**: Do not rely solely on placeholder text; show format or validation constraints only when non-obvious and relevant to input. Display errors next to the source with both cause and recovery path — never just "Failed".
- **Preserve decision-critical information**: Keep details that affect user decisions, such as pricing, permission scope, and irreversible consequences. Provide clear feedback for loading, save results, and errors so trimming text never creates an unresponsive feel; avoid popping up a toast notification for every trivial click.
- **Keep empty states concise**: Usually pair one factual statement with one actionable entry point, e.g., "No files yet" + "Import". Add extra onboarding only when the task is genuinely complex.

These examples serve as decision references rather than mechanical string replacements:

| Redundant Presentation | Appropriate Presentation & Behavior |
| --- | --- |
| "Settings · Manage all your settings here" | Heading "Settings", followed directly by the setting items |
| "Click image to view full size" | Image or clean zoom control opens preview; supports close, back, and keyboard navigation |
| "Click the button below to add your first project" | "No projects yet" + "New Project" button |
| Writing "Enter keywords to search" below a search box | Clear search label or accessible name, optionally with placeholder "Search files" |
| Writing "Supports drag-and-drop upload" at the top of the page | Dedicated upload zone may show "Drop files or choose files" with a real file picker; do not repeat elsewhere |

## Hierarchy & Typography

By default, converge visual emphasis to roughly three levels: page title or core content, group headers or primary controls, and secondary metadata. This refers to visual weight rather than mechanically limiting font-size counts, DOM depth, or navigation levels; when content is complex, group by task, split into steps, or disclose progressively instead of cramming everything onto one screen.

- **One clear primary action per task area**: Use secondary buttons, text buttons, or overflow menus for other actions; never give every action the accent color.
- **Group with whitespace, alignment, weight, and subtle contrast first**: Use cards or borders only when separating genuinely independent units. Avoid cards nested inside cards, screens full of pill badges, excessive dividers, and heavy shadows.
- **Maintain consistent content bounds, grid, and spacing rhythm**: Keep related elements close and separate distinct groups; keep button heights, input sizes, corner radii, and icon dimensions consistent.
- **Use a small, stable scale of font sizes and weights**: Keep secondary text at readable contrast — never chase a "premium look" with tiny font sizes or ultra-faint gray. Avoid oversized hero titles taking half the screen without reason, and constrain line length for long-form text.
- **Keep color restrained**: Reserve accent colors for primary actions, active selections, and critical states. Avoid meaningless gradients, decorative icons, badges, and background textures while preserving genuine brand expression.
- **Adapt gracefully across windows and viewports**: Check long titles, text scaling, and narrow screens without squishing text, truncating key labels, or shrinking tap targets. Dense admin tables can be clean and elegant — do not force airy showcase spacing onto data-heavy tools.
- **Follow platform-native interactions**: Semantic HTML controls and keyboard focus on Web, back navigation and touch ergonomics on Android, keyboard shortcuts and window layouts on desktop. Essential actions must never live exclusively behind hidden gestures or hover states.

## Implementation & Verification

Before coding, identify the page's primary task, essential information, and primary action; in existing projects, inspect component and visual conventions first and scope changes accordingly. Never render this internal analysis as UI copy inside the product.

Implement copy reduction and interaction together. When removing "Click to enlarge", verify that clicking the image actually opens a preview; never leave visually styled fake buttons. Follow the user's chosen tech stack — do not introduce unrelated dependencies or rewrite the product just to apply this skill.

After implementation, inspect the live UI and key flows in a preview or running environment when available:

- Is every visible UI sentence genuinely necessary? Are there repeated headings, button tutorials, developer notes, or promotional filler?
- Without extra instructions, can users locate the primary action, recognize selected states, and navigate back or close the current view?
- After removing hints, are controls still discoverable and operable across both keyboard and touch paths?
- Does the page maintain a small number of clear visual focal points with consistent alignment, spacing, and density?
- Are empty, loading, error, and success states clear and proportionate? Do narrow screens and long content remain readable and usable?

Prioritize fixing real observed issues. When previewing or running is unavailable, clearly state what was not verified rather than claiming visual or interactive checks passed. Summarize changes and verification concisely in the delivery note without embedding this checklist into the product UI.

---

> **Author:** [ooooyasumi](https://github.com/ooooyasumi)  
> **Skill Repository:** [ooooyasumi/SumiSkill](https://github.com/ooooyasumi/SumiSkill)
