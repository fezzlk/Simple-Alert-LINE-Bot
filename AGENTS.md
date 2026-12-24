<!-- Shared guidance from fezzlk/agent-kit @ 1089cb3036e50c7d354c63dbc3c7236321feb6f7. Project-specific guidance follows. -->

# Shared AI development guidance

- Keep changes small, preserve existing user work, and run appropriate verification.
- Do not expose secrets or commit environment values.
- Before cloud or paid API changes, state the likely cost and impact.
- pico is the long-term memory: read its project context and decisions when needed; record completed facts and decisions only when asked.
- Plane is the only source of task status, priority, owner, due date, and next actions. Do not duplicate them here or in pico.
- For AI features, add versioned evaluation cases, expected behavior, and failure handling before expanding scope.

## Existing project guidance

# Repository Rules

## Cloud Run

- project_id: simple-alert-line-bot
- service_name: simple-alert-line-bot
- region: asia-northeast1
- runtime_service_account: simple-alert-line-bot@simple-alert-line-bot.iam.gserviceaccount.com（権限は `roles/datastore.user` と、参照するシークレットごとの `roles/secretmanager.secretAccessor` だけ。`cloudbuild.yaml` やCloud Runに参照シークレットを追加するときは、デプロイ前にそのシークレットへこのアカウントの権限を付ける）
- デプロイは `cloudbuild.yaml` と Cloud Build トリガー `simple-alert-line-bot-cd` 経由のみ。Console の「Cloud Run にデプロイ」と `gcloud run deploy --source` は使用しない。
- 設定変更や再デプロイで費用が生じ得る場合は、実行前に課金要因・概算・無料枠・増額条件・代替案を説明する。
- GCP を扱う日の最初の作業では、Budget アラート、Cloud Run のスケール設定、Cloud Build トリガー数、Artifact Registry の保存状況を確認して費用監視状況を報告する。

## Test Policy

- Use the repository `venv` for running tests and installing dependencies.
- Use the Firestore Emulator for local integration tests.

## 画像処理（Pillow）

- 週次の習慣カレンダー画像の配信は停止中。Pillow 13.0.0 の脆弱性 CVE-2026-137940 に修正版がなく、デプロイ前の脆弱性検査が通らないため、依存から外した（2026-12-24）。
- この機能の再開や、画像を生成・加工する類似機能を作るときは、CVE-2026-137940 が修正された版の Pillow か、代替ツールを使う。13.0.0 は使わない。脆弱性検査の除外指定で通さない。
- 再開するときは、`src/routes/api.py` の配信エンドポイントと画像エンドポイントを git の履歴から戻し、`requirements.txt` に依存を足す。描画コードは `src/services/HabitCalendarImageService.py` に残してある。
