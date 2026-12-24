<!-- Shared guidance from fezzlk/agent-kit @ 1089cb3036e50c7d354c63dbc3c7236321feb6f7. Project-specific guidance follows. -->

# Shared AI development guidance

- Keep changes small, preserve existing user work, and run appropriate verification.
- Do not expose secrets or commit environment values.
- Before cloud or paid API changes, state the likely cost and impact.
- pico is the long-term memory: read its project context and decisions when needed; record completed facts and decisions only when asked.
- Plane is the only source of task status, priority, owner, due date, and next actions. Do not duplicate them here or in pico.
- For AI features, add versioned evaluation cases, expected behavior, and failure handling before expanding scope.

## Project-specific guidance

Add repository-specific commands, architecture constraints, and verification steps here.

## 画像処理（Pillow）

- 週次の習慣カレンダー画像の配信は停止中。Pillow 13.0.0 の脆弱性 CVE-2026-137940 に修正版がなく、デプロイ前の脆弱性検査が通らないため、依存から外した（2026-12-24）。
- この機能の再開や、画像を生成・加工する類似機能を作るときは、CVE-2026-137940 が修正された版の Pillow か、代替ツールを使う。13.0.0 は使わない。脆弱性検査の除外指定で通さない。
- 再開するときは、`src/routes/api.py` の配信エンドポイントと画像エンドポイントを git の履歴から戻し、`requirements.txt` に依存を足す。描画コードは `src/services/HabitCalendarImageService.py` に残してある。
