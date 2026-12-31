# New Year 2027 posters

Two greetings, each in a feed size (4:5, 1080x1350: Instagram, LinkedIn) and a story size (9:16, 1080x1920:
Instagram story, WhatsApp status), rendered at 2x.

- `shelf.html`: from S.H.E.L.F's co-founders, Jnanottam and Kartik, in S.H.E.L.F's own system (navy glass, silver
  type, one blue glow, Sora, and the glass mark from `../shelf-reel/design/`). The year stands on a lit glass
  shelf, because S.H.E.L.F gives everything its place.
- `taxwise.html`: from TaxWise Consultants, in the reels' navy, gold and ivory (`../taxwise-singapore/design/`).
  "As we close the books on 2026, Happy New Year 2027", gold fireworks, the offices and the website.
- `fx.js`: seeded dust, fireworks and glints, drawn as SVG so they stay sharp at any scale.

```bash
node render.js          # all four -> renders/<shelf|taxwise>_<post|story>.png, 2160 px wide
node render.js shelf    # or one poster, one size (post, story) or one file (shelf_post, ...)
```
