# Product Design QA — 绿链融通小程序

- final result: passed
- tested at: 2026-08-07

## 2026-08-07 visual enrichment pass

- source visual truth: `C:/Users/14804/.codex/generated_images/019fd6e2-4daa-7140-bede-0f9f7a833e41/exec-a0bae3ca-2225-401e-8426-cf3545bca036.png`
- implementation: `design/full-demo.html#carbon`
- implementation screenshot: `D:/工行杯/output/playwright/greenchain-carbon-before.png`
- full comparison: `D:/工行杯/output/playwright/greenchain-carbon-qa-comparison-pass2.png`
- viewport: 426 × 922 CSS px
- source pixels: 853 × 1844
- implementation pixels: 852 × 1844 at device scale factor 2
- state: farmer carbon account, 520 available points, before redemption

The selected direction is now implemented with a real low-saturation orchard photograph, white-over-image balance hierarchy, overlapping impact metrics, the red redemption action, and a lightweight verified activity list. The home screen and quality-insurance screen use matching documentary cold-chain photography without changing their task flows.

### Findings and comparison history

1. Pass 1 found the orchard hero darker and flatter than the selected visual target. The overlay was reduced from 54% to 40%, then the same viewport and state were recaptured.
2. Pass 2 shows the intended image subject, hero proportion, typography hierarchy, red/white/green token balance, metric grouping, action prominence, activity-list density, and bottom navigation all aligned with the selected direction. No actionable P0, P1, or P2 difference remains.
3. The decorative metric and activity pictograms from the generated concept were intentionally omitted rather than approximated with CSS or mismatched glyphs; this preserves the existing app icon inventory and keeps the screen more restrained. This is accepted as a P3 product-level simplification.

Focused-region comparison was not required: the full-resolution side-by-side image renders the hero copy, metrics, action, activity rows, dates, and navigation text legibly at identical density.

Browser verification covered eight routes and six core actions, including carbon redemption. Console errors: 0. Page-level business tests also passed.
- source design: `design/reference-option-2.png`
- implementation: `design/apply-preview.html`
- final screenshot: `design/implementation-option-2-pass3.png`
- full comparison: `design/qa-comparison-pass3.png`
- focused form comparison: `design/qa-form-region-pass3.png`
- viewport: 426 × 922 CSS px
- screenshot: 852 × 1844 px at device scale factor 2
- state: loan application default state, current date 2026-08-06

## Full demo extension

- implementation: `design/full-demo.html`
- tested screenshot: `D:/工行杯/output/playwright/greenchain-apply.png`
- comparison: `D:/工行杯/output/playwright/greenchain-qa-comparison.png`
- product home screenshot: `D:/工行杯/output/playwright/greenchain-home.png`
- viewport: 426 × 922 CSS px at device scale factor 2
- browser result: passed

The extension keeps the selected solid-red brand bar, black/red/gray hierarchy, white canvas, thin borders, modest radii, green positive states, and deliberately low decorative density. The product home, quick loan, quality insurance, carbon account, loan list, bank workbench, and alliance management screens all reuse the same tokens and spacing logic.

The full demo application state intentionally marks product selection as completed and form entry as active. It also exposes a restrained role-switch control and farmer tab navigation needed to exercise the requested multi-role workflow. These are functional additions rather than visual deviations in the underlying component language.

## Visual comparison

The final implementation preserves the selected direction's solid ICBC-red brand bar, black/red/gray hierarchy, two-step progress indicator, three product metrics, green verification state, light-gray outlined form, red primary action, and red-outline voice action. It uses no gradients, decorative shadows, emoji, or improvised SVG/CSS artwork.

Intentional product-level differences from the image mock:

- Amount guidance uses the actual product unit and limit, `1–20万元`, instead of the mock's equivalent raw-yuan range.
- Loan purpose remains a free-text field because the existing miniapp/backend contract accepts user-entered purpose text.
- The production miniapp uses WeChat's native navigation bar; the browser QA harness includes the brand bar so the selected composition can be compared at the same viewport.

## Comparison history

1. Pass 1: found actions inside the form outline, compressed vertical rhythm, missing term guidance, and overlong verification copy.
2. Pass 2: moved actions outside the form and corrected copy/guidance; remaining mismatch was vertical compression.
3. Pass 3: increased row heights and action/date spacing. Full-screen and focused-region comparisons show no remaining actionable P0, P1, or P2 visual issue.

## Interaction verification

- Amount input accepts `12`.
- Term selector changes to `36个月`.
- Purpose input accepts `采购冷链设备`.
- Voice control changes to `正在录音，点击结束`.
- Primary CTA opens a confirmation dialog containing the entered amount, term, and purpose.
- Browser console errors: 0.
- Four product routes open from the farmer product home.
- Quick loan completes auto-approval.
- Insurance quote returns the expected premium and creates a policy.
- Carbon redemption updates both account and home summary.
- Bank approval and alliance violation/freeze actions update visible state.

## Static verification

- JavaScript syntax: 25 files passed.
- JSON parse: 12 files passed.
- WXML/WXSS visual-policy scan: 21 files passed.
- Remaining severity counts: P0 0, P1 0, P2 0.
