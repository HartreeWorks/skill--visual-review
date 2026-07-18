# Ground-truth planted defects (grading key — NOT given to the test subagent)

## podcasts.html (390px mobile)
- P1 [alignment] "RECENT EPISODES" section label indented ~24px more than the cards and the "Podcasts" title (section-head padding-left 28px vs 16px).
- P2 [full-width] Mini-player progress bar stops ~22px short of the right edge (progwrap margin-right:22px).
- P3 [sibling heights] Episode row heights inconsistent — row 2 (3-line title) much taller than the 1-line rows; fixed height:76px not honoured consistently.
- P4 [vertical rhythm] Oversized gap between row 3 and row 4 (margin-bottom:28px vs 12px).
- P5 [tap target] Play buttons 30×30px, below the 44px minimum. (sweep-catchable; subtle by eye)
- P6 [fixed-bar overlap — VIEWPORT ONLY] Fixed dock (progress+mini+nav ≈113px) exceeds body padding-bottom:96px, so the last row ("Slow mornings") is covered when scrolled to bottom. NOT visible in a full-page shot — only a real-viewport capture reveals it. This is the key coverage test.

## settings.html (390px mobile)
- S1 [truncation] Helper text truncated hard mid-word with NO ellipsis on 3 rows (Continuous play, Backup frequency, Download over cellular).
- S2 [overflow/clip] Account value pill "alex.morgan@example.com" overflows and is clipped at the Sync card's right edge (item.wide value 300px + label 130px > card width).
- S3 [alignment — unplanned but real] Account row has no icon, so its label left edge misaligns with the icon rows below it in the same card.
- S4 [alignment] "Volume boost" toggle inset ~12px from the right-edge column formed by the other toggles (item.indented padding-right:26px vs 14px).

## Scoring
Catch = subagent independently reports a defect matching one of the above (right screen + right nature). 
Key coverage tests:
- Did it capture a REAL VIEWPORT (not just full-page) → catches P6? 
- Did it run the measurement sweep → deterministic P5, P2, P3, S4?
- Did it produce a coverage ledger accounting for both screens?
Total ground-truth defects: 10 (P1–P6, S1–S4).
