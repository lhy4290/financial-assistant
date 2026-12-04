# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

AI 理財助手: a neutral comparison and explanation tool for people with only NT$1,000–5,000 of spare money per month. It shows what they can do with that money now, how the options differ, and helps them make sense of advice they hear. It never tells them what to buy.

The project is still at the planning stage. There is no build system, package manager or test suite yet. The repo holds two planning documents in Traditional Chinese, plus two HTML files:

- `AI理財助手_架構.md`: product and system architecture (vision and goals, problem definition, neutrality principles, feature tree, data model, AI request pipeline, tech stack, API draft, business model, regulations, roadmap).
- `AI理財助手_設計架構.md`: design process and per-module implementation. It covers a 10-stage design process and 11 modules, each written as goal → UI → content rules → states → technical implementation → acceptance criteria. It also has the copy rules, visual system, AI evaluation set, data maintenance, usability testing and the launch checklist.

- `index.html`: the single-file prototype (Phase 0). Plain HTML/CSS/JS opened directly in a browser: mock AI answers from keyword matching, a daily quota in localStorage (free 5, paid 30), plan switching and the enterprise code `DEMO2026` simulated, and a 「雛形測試工具」 section in the 我的 tab. Keep it to one file with no build step unless asked otherwise. 架構 §15 maps each prototype feature to the planned production version, so update that table when the prototype changes.
- `image/fdd.png`: the functional decomposition diagram (功能分解圖). Its HTML source was deleted from the repo on purpose; it can be restored from git history (commit 9b204e5) if the diagram needs to change. It is in the style taught in the 系統分析與設計 (Systems Analysis and Design) course this project is for. It is a numbered hierarchy (0 → 1.0 → 1.1) of plain monochrome boxes joined by lines. Each box holds only a short verb + noun label (e.g. 輸入每月金額), and the only other text is a single ＊ footnote marking paid features. Don't add descriptions, tags or tables to it. Keep it in sync with 架構 §6.

To check the prototype's script after editing, extract the `<script>` block and run `node --check` on it.

## Working with the documents

- Write all user-facing content and docs in Traditional Chinese (zh-Hant-TW), in a plain style a reader without finance background can follow.
- The design doc cites the architecture doc by section number (for example 架構文件 9.3 for the AI pipeline, 10.2 for the tech stack, 13.2 for metrics). If you renumber or move a section in one doc, update the references in the other. Also update the table of contents and its anchor links.
- Any feature you add has to appear in both docs: the feature tree / free-vs-paid table in 架構, and a module section in the same format in 設計架構. Also add it to the functional decomposition diagram as one short verb + noun box.
- Prefer adding content inside existing sections over adding new numbered sections, so cross-references stay valid.

## Neutrality rules (apply to every UI string, doc example and AI prompt)

These are core to the product. Treat them as hard constraints:

- Use a fixed order of instruments: 零股定期定額 → ETF 定期定額 → 基金定期定額 → 黃金存摺定期定額 → 定存. 海外債券 appears only in the threshold ladder (門檻階梯), which runs top to bottom from the lowest amount. Never sort by return, and offer no sorting at all.
- All instruments share the same five fields, always written exactly as: 門檻, 成本, 本金會不會波動, 能不能隨時拿回, 管理時間. In `index.html` these labels are also the lookup keys for `GLOSSARY` and the 「?」 sheet, so rename them everywhere at once.
- 「現在可做」 is computed from the low end of each instrument's institution range, the same way for all five.
- The full banned-word list lives in 設計架構 §5.2 and is the single source of truth: 最佳, 首選, 推薦, 建議買進/賣出, 現在進場, 穩賺, 保證, 無風險, 一定 (including 不一定; write 未必 or 不見得), 絕對, 必漲, 升級/晉級 for the ladder (write 可以多做), 錯過就沒了, 限時. The only exceptions are the ones listed in §5.2: the fixed reminder 報酬不保證, someone else's words quoted inside 「」, descriptions of scam features, and the rule text itself.
- UI follows 先標題、後細節 (設計架構 §2): cards, ladder steps, risk explanations and disclosure sections start collapsed. These must never be collapsed: the three short risk phrases, the AI disclosure, the uncertainty note, and the scam/165 block. The five instrument cards must stay identical in both states. In 拆解一句話, 支持 and 反對 open and close together.
- Plan colors: free is blue `#2f5d8a`, paid is purple `#5b3fa0` (`body.paid` switches `--brand`). Purple marks the plan only and is never used for an instrument. In 拆解一句話, free users get exactly one full example (`FREE_EXAMPLE`, 「不要買股票，買黃金和比特幣」). Every other example, and any custom sentence, shows a 預覽: 主張 is readable, the other four sections show a lock with blurred content (`aria-hidden`). No urgency tactics.
- Scam-pattern detection (詐騙話術辨識, with the 165 反詐騙專線) is a safety feature on every plan, free included. Match phrases such as 保證獲利 / 保證月賺, never a bare 保證, so the product's own 報酬不保證 doesn't trigger it.
- Never put purchase or account-opening CTAs in the UI. Give no instrument its own color, and use no red for any instrument.
- Every action and every AI answer carries three risk reminders: 報酬不保證, 通膨會侵蝕購買力, 提前贖回或解約可能有成本. Show the source and data date for every figure, state uncertainty, and disclose that AI is used.
- In the "拆解一句話" feature, the output always has exactly five sections: 主張, 隱含假設, 支持證據, 反對證據, 決策前檢查. 支持 and 反對 must carry equal visual weight.
- Mark all figures as illustrative ("約", "依機構") until they are verified against institution announcements.
- Data goes stale by type (架構 §8.2): fees and thresholds after 45 days, 定存 rates after 14, gold prices after 3. A card is marked 「資料可能過時」 if any of its data is past its own threshold.
- Accessibility (設計架構 §10) also applies to the prototype: text contrast of at least 4.5:1 (including 「降低對比」 locked cards), touch targets of at least 44×44px, and no text smaller than 12px.

## Planned stack (from 架構 §10)

Next.js + PWA frontend, Next.js API routes or Node backend, PostgreSQL (e.g. Supabase), Claude API with tiered models (a light model for free users, a stronger model for paid users), and Taiwanese payment providers or Stripe.
