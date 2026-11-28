---
name: markdown-a11y
description: Write and review Markdown for accessible rendered documentation. Use when improving headings, links, image alternatives, tables, lists, or other content read with assistive technology.
---

# Markdown accessibility

## Review the rendered page

1. Identify the target renderer and preview the page there. Check its generated page title, heading anchors, table markup, and handling of HTML, diagrams, and Markdown extensions.
2. Prioritize content or actions that are otherwise unavailable, such as a chart without its takeaway or a linked badge without a usable name. Then fix structure, navigation, and readability. Preserve the author's voice.
3. Inspect the rendered heading outline, accessible names of images and links, and table headers. Try keyboard navigation through links and interactive elements. If available, use a screen reader's headings and links lists. Check changed internal anchors, including links from other pages.

## Content decisions

- **Headings**: Follow the rendered page hierarchy. Start sections below the page title, accounting for titles supplied by the template. Nest subsections one level deeper and return to a higher level when a section ends. Use real headings so they appear in the outline.
- **Links**: Name the destination or action, such as `[API authentication guide](...)`. Prefer wording that works in a screen reader's links list. Distinguish similar links when they go to different places. Mention file type or other relevant expectations when a link downloads something.
- **Images**: Inspect the actual asset and its context. Use concise alt text for information the image adds, and empty alt text for decorative images or images whose purpose is already fully covered by nearby text. If the image is the sole content of a link, its alt text should name the link's purpose. For charts and diagrams, put the takeaway and any data or relationships needed to understand it in nearby prose, a table, or a linked description. If an asset is unavailable, flag the missing context instead of inventing alt text.
- **Tables**: Use simple tables for data with clear headers, units, and a nearby label when needed. Verify that the renderer exposes header cells. If readers need row headers, multi-level headers, or captions that Markdown cannot express, use supported semantic HTML or restructure the content.
- **Lists, text, and status**: Use ordered lists where sequence matters and unordered lists for sets. Include visible status words when color, icons, or emoji convey meaning. Use short instructions and keep copyable commands and error messages in text.

A linked status badge can identify both the target and the status.

```markdown
[![Build results for main (passing)](build-status.svg)](https://example.com/builds)
```

## Lint and report

Use the repo's existing Markdown lint configuration. If `markdownlint-cli2` is already installed locally, run it with a file or quoted glob.

```sh
./node_modules/.bin/markdownlint-cli2 'docs/**/*.md'
```

For custom checks, point `--config` at a config file such as `.markdownlint-cli2.yaml`, with rule settings under `config`. Useful structural rules include MD001 (heading increments) and MD045 (image alt text check). Linters cannot judge image purpose or link wording, and a project may need different rules for template-generated headings. Report the location, reader impact, and suggested or applied fix. State which checks depended on unavailable assets or renderers.

[W3C image alt decision tree](https://www.w3.org/WAI/tutorials/images/decision-tree/) · [WCAG link purpose](https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html)
