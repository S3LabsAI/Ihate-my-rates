# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A single-page marketing site for **I Hate My Rates** (insurance comparison: auto, home, bundle, renters, life, business). The whole site is one file, `index.html` (~690 KB, originally exported as `I Hate My Rates website – I Hate My Rates v2.html`). It is a self-unpacking bundle exported from a design tool, not hand-written HTML. There is no package.json, build step, linter or test suite. It deploys to Vercel as a static site (`vercel.json`) from the GitHub repo `S3LabsAI/Ihate-my-rates`; pushes to `main` go to production.

**Preview:** open the file in a browser. It needs JavaScript and `DecompressionStream`, so use a current Chrome, Safari or Firefox. Nothing renders with JS disabled.

## How the bundle works

The outer document is only a loader. The real page is stored in `<script>` data islands:

- `__bundler/template`: the actual page HTML, stored as a **JSON-encoded string**. Asset references inside it are bare UUIDs (for example `src="16bcec7d-..."`).
- `__bundler/manifest`: a JSON map `uuid -> {mime, data (base64), compressed (gzip bool)}` holding every asset: the two PNG logos, the support runtime JS, React/ReactDOM 18.3.1 UMD, and the Archivo / JetBrains Mono woff2 subsets.
- `__bundler/ext_resources`: maps the original CDN URLs (jsdelivr React 18.3.1) to manifest UUIDs.
- `__bundler/page_order`: nested iframe pages. It is empty here.

At load, the bootstrap script decodes the manifest into blob/data URLs, replaces each UUID in the template, and swaps the template in as `document.documentElement`. The support runtime (manifest asset `b6f0ab93-…`, loaded by the template's first `<script src>`) then renders the `<x-dc>` component with React.

**Editing workflow:** `python3 tools/bundle.py unpack` writes the decoded template to `build/template.html` (git-ignored); edit that, then `python3 tools/bundle.py pack` writes it back into `index.html` with `</` escaped. `python3 tools/bundle.py inject` (run between the two) copies each `src/<name>.html` into its `<!-- <name>:start -->` … `<!-- <name>:end -->` block in the template `<head>`, so edit those blocks in `src/`, not in the template.

**Headline animation:** `src/shred.html` is the source for the sliced-letter effect on the hero H1 and the closing "Low price." H2 (the `TARGETS` pattern picks the H2s). Each headline plays once and never reverses: the hero on load (about 2.3 s), "Low price." when 35% of it is in view (about 2 s). It is paced to be read: lines assemble one after another (`LINE_GAP`), letters left to right (`LETTER_GAP`), and each slice glides for `SLICE_MS` from less than one letter height away. Change the speed with those constants at the top of the script. Each letter is cut into 4 to 6 slices, animated with the Web Animations API so the glide stays even while the page loads. Slices are clipped to the heading's own box, so they never cross into the next column, and they are removed from the DOM when the headline finishes. Two runtime quirks shaped it: the x-dc runtime discards anything in `<body>` outside `<x-dc>` and drops `data-*` attributes, so the script lives in `<head>`, waits until the raw template (`sc-if` / `sc-for`) has been rendered, finds the headings by tag and text, then tags them itself. The real heading text stays in the DOM (hidden with `-webkit-text-fill-color` while an `aria-hidden` overlay animates) and is shown again once assembled. It is skipped under `prefers-reduced-motion`.

**Reveal on scroll:** `src/reveal.html` eases content in once as it comes into view. Hooks in the template: `rv` (a block rises 24px and fades in), `rv-head` (a section H2 whose lines slide up; wrap each line as `<span class="ln"><span>…</span></span>`), `rv-rule` (a row whose bottom rule draws from the left while its content rises), `rv-fig0` / `rv-fig1` (the two out-of-pocket figures, which also fire `ihmr:figure` so the component rolls them up from $0), `rv-hero` and `slab` (hero chip, trust row and the form's black slab, on load). Blocks that enter together are staggered by 130 ms. The script marks elements `data-rv="wait"` then `"in"`; anything it has not marked is visible, so nothing stays hidden if the script fails. `.hero-lede` only glides and never fades, because it is the largest contentful paint: fading it moved LCP from about 1 s to 2.4 s on a throttled phone profile.

**Interaction motion:** `src/motion.html` holds the motion for controls and the shared easing `--glide`: 220 ms colour transitions on links and buttons, the `.press` hard shadow that form buttons push 4px into (kept at 100 ms so a tap feels immediate), the smaller `.tap` press on link-buttons and scenario tabs, `.arr` arrows that lean on hover, underlines that draw on header and footer links, the 420 ms slide between form steps (`.step-r` forward, `.step-l` back, set through `stepCls`), the thank-you check that draws itself (`.done-check`), the FAQ open and close (`.faq` / `.faq.open`, a grid-rows transition, so answers stay mounted) with a plus that turns into a minus (`.pm`), the scenario tabs (`.tab` / `.tab.on`) and text crossfade (`.stack>.on` / `.off`), and a small script that eases the `.quote-card` height when a click changes the step. The out-of-pocket figures roll for 1 s on a tab change through `roll()` in the component logic. All of it switches off under `prefers-reduced-motion`. Do not use a `ResizeObserver` that changes layout here: the loader shows any window `error` event, including "ResizeObserver loop" notices, in a visible box at the bottom of the page.

**Layout and control states:** `src/layout.html` holds everything that needs a media query or a pseudo-class, since the markup is inline-styled. It hides `<body>` until the runtime has rendered the template (the script adds `dc-ready` to `<html>`, with a 3 s failsafe), so the raw template never flashes. It sets `scroll-padding-top` to the sticky header's height and smooth scrolling (off under reduced motion). Under 600px it hides the two section links so the header stays on one row. Up to 960px the hero is one column and `.hero-copy` becomes `display:contents`, so the order is copy, form, trust row; from 961px the form card is top-aligned so its top edge does not move between steps. It also holds the one focus ring (ink, cream on dark sections), the disabled button look, the `.err` / `.msg` error styles, the square `.range` slider, and `.stack`, which puts every scenario's text in one grid cell so the comparison section keeps one height (`scenAll` in `renderVals()` renders all three, only the picked one visible). Its script moves keyboard focus to the new step's `<h2>` after a click changes the form step. The "Get my quote" buttons point at `#quote` (the form card wrapper); the logo points at `#top`.

**Page metadata:** the title, description and share tags are in the loader `<head>` at the top of `index.html` (what crawlers and link previews read) and the title and description are repeated in the template `<head>` (what the tab shows after the swap). Keep the two in step. The share image is `og-image.png` (1200×630) at the repo root. `og:url` and `og:image` are absolute `https://ihate-my-rates.vercel.app` URLs and must change when a custom domain is attached.

**Editing:** the template is an escaped JSON string inside a 690 KB line-oriented file, so don't make text replacements in the outer file blindly. Do this instead: parse the `__bundler/template` island with `json.loads`, edit the decoded HTML, then write it back with `json.dumps`. Make sure the result contains no literal `</script>` (escape it as `<\/script>`). Edit assets the same way: base64-decode, gunzip if `compressed`, change, re-encode. Keep the UUIDs stable. Keep the OFL font-license comment at the top of the file, because it is required when the file is redistributed.

## Template language (`<x-dc>` component format)

The decoded template has this structure:

- `<helmet>…</helmet>`: content that goes in `<head>` (the `@font-face` rules and a small global `<style>`).
- The markup body, with **inline styles everywhere**. The only classes are the hooks from `src/motion.html` (`press`, `tap`, `arr`, `tab`, `pm`, `done-check`, `quote-card`, `faq`, `step-r` / `step-l`), `src/reveal.html` (`rv`, `rv-head`, `ln`, `rv-rule`, `rv-fig0` / `rv-fig1`, `rv-hero`, `slab`) and `src/layout.html` (`nav`, `hero-copy`, `hero-chip`, `hero-lede`, `hero-trust`, `hero-form`, `type-btn`, `range`, `stack`, `err`, `msg`). The runtime keeps `class`, `id`, `aria-*` and inline `<svg>`; it drops `data-*`.
- `<script type="text/x-dc" data-dc-script data-props='…'>`: the component logic.

The template syntax:

- `{{ expr }}` interpolates values returned from `renderVals()`.
- `<sc-if value="{{ bool }}">` and `<sc-for list="{{ arr }}" as="item">` handle conditionals and loops. Inside a loop, read fields as `{{ item.field }}`. Conditionals take only booleans, so `renderVals` precomputes flags such as `s0..s4`, `headA/B/C` and `tb.on`, and class strings such as `stepCls`, `f.cls`, `tb.cls` and `sc.cls`.
- `sc-camel-on-click`, `sc-camel-on-change`, `sc-camel-max-length` and similar attributes map to React camelCase props (`onClick`, `maxLength`, and so on).
- `style-hover` and `style-focus` set inline style overrides for those pseudo-states.
- `hint-placeholder-val` and `hint-placeholder-count` only control how the design editor previews the page. Keep them in sync when you add `sc-if` or `sc-for` blocks.
- `data-props` declares editor-exposed props. Right now that's `headline`, an enum of three hero headlines that switches the H1 through `headA/B/C`.

How the logic is written:

- It's a `class Component extends DCLogic` with React-style `state` and `setState`.
- `renderVals()` returns every value and handler the template uses.
- The scenario copy for the "Price vs. value" section is in the top-level `SCEN` object. The "How it works" steps and the FAQs are inline arrays in `renderVals()`.

## Page structure and behavior

The page runs top to bottom:

1. Sticky header with the logo PNG
2. Hero (`#top`) with a 4-step quote widget: type → ZIP → monthly premium slider → contact → thank-you
3. `#value`: Auto/Home/Bundle tabs comparing a cheap policy with the right policy on out-of-pocket cost after a claim
4. `#how`: five steps
5. FAQ accordion
6. CTA band
7. Footer with the disclaimer

**One carrier.** The site sells Allstate only, so no line may promise several carriers, competing quotes or shopping around. `[AGENCY NAME]` in the footer disclaimer is a placeholder and must be filled before this goes to production.

**The quote widget has no backend.** Validation is client-side only: a 5-digit ZIP, plus a name, an email matching `.+@.+\..+` and a phone with ≥10 digits. A field shows its error (red border and a `.msg` line) only after focus has left it (`seen` in the component state). "Submitting" only moves to step 4. Footer links (Privacy, Terms, Licensing, Contact) are `href="#"` placeholders.

## Design tokens (inline, keep consistent)

- **Colors:**
  - Background `#F2EFE8`
  - Ink `#111`
  - Accent `#FF3B1F`
  - Rules and panels `#E6E1D6` and `#CFC9BC`
  - Muted text `#BDB8AE`, `#8a857c` and `#444`/`#666`
  - Dark sections `#111` with `#3a3a3a` borders
- **Type:** Archivo is a variable-width face. Headlines use weight 900, uppercase and tight line-height (.84–.95), with two widths: `font-stretch` 72% for display sizes and 75% for everything smaller. JetBrains Mono 700 at 12px is used for labels and tags. Body text is 16px or 18px, links 14px, small print 12px. Small red text uses `#C4270F` (the step label, error messages), because `#FF3B1F` is only 3.56:1 on white.
- **Layout:** borders are 2–3px solid `#111`. Corners are square, with no border-radius except the accent dot. Max width is 1320px, padding is `clamp(16px,4vw,40px)`, and sizes are fluid `clamp()` values.
