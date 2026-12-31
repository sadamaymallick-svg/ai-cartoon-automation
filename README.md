# AI Cartoon YouTube Automation — Free Starter

This is a **starter automation**, not a guaranteed passive-income system. It creates original template-based 2D cartoon videos, renders them with FFmpeg, and can upload them through the YouTube Data API.

## What it does
- Daily vertical 9:16 Short (default target: about 45–60 seconds).
- Weekly horizontal 16:9 story video (template-based; expand scripts before relying on it for 4–6 minute publishing).
- Consistent minimalist cartoon character.
- Offline English voice using `espeak-ng`.
- Captions baked into scene images.
- GitHub Actions schedule + manual run.
- YouTube upload is **private by default** for safe testing.

## Important limitations
- No free system can guarantee views, monetization, or income.
- This starter does not use a generative AI model. Its scripts are built from original templates and a topic bank. For genuinely researched, high-quality scripts, review and improve the writing before publication.
- The first render is a demo-quality visual system. Check every video for pronunciation, pacing, visual quality, factual accuracy, and copyright before making it public.
- GitHub Actions has usage limits. Scheduled workflows can be delayed and may be disabled in inactive repositories.
- YouTube API OAuth setup is required once. Never paste credentials into source files or commit them.

## Android setup (no Termux)
1. Create a GitHub account and sign in using Chrome.
2. Download this ZIP and extract it on your phone.
3. Open `github.com` → create a **public** repository named `ai-cartoon-automation`.
4. Use GitHub's **Add file → Upload files** in the browser. Upload the extracted project files and commit.
5. Open the repository's **Settings → Secrets and variables → Actions → New repository secret**.
6. Add these four secrets:
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`
   - `YT_PRIVACY_STATUS` = `private`
7. Follow the OAuth instructions below to obtain the three OAuth values.

## Google / YouTube OAuth setup
1. Open Google Cloud Console: https://console.cloud.google.com/
2. Create a project and enable **YouTube Data API v3**.
3. Configure the OAuth consent screen. For a personal test, choose External and add your own Google account as a test user if required.
4. Create OAuth Client ID → **Web application**.
5. Add this authorized redirect URI: `https://developers.google.com/oauthplayground`
6. Open https://developers.google.com/oauthplayground
7. Click the settings gear → enable **Use your own OAuth credentials**. Enter the Client ID and Client Secret.
8. In Step 1, enter scope: `https://www.googleapis.com/auth/youtube.upload` and authorize with the same YouTube channel owner account.
9. In Step 2, exchange the authorization code for tokens. Copy the **refresh_token**.
10. Save Client ID, Client Secret, and refresh token as the GitHub Actions secrets above. Do not share them with anyone.

If Google does not return a refresh token, revoke the app's access from your Google Account permissions and repeat OAuth authorization with offline access / consent. Do not publish or expose token values.

## Run
- Open the repository → Actions → `Build and Upload Cartoons` → Run workflow.
- First run stays private. Watch the Actions log and check the private video in YouTube Studio.
- Only after checking several videos, change `YT_PRIVACY_STATUS` to `public` if you deliberately want automatic public publishing.

## Schedule
The workflow runs daily at 10:00 UTC (15:30 India time). Sunday runs also create the weekly landscape video. GitHub cron is UTC and may be delayed.

## Customize
Edit `content/topics.json` to add topics. Edit `src/generator.py` to change the story templates, colors, character, scene count, or video format.

## Safety checklist
- Keep videos private until manually reviewed.
- Use only original scripts and assets or assets with a license allowing commercial use.
- Do not imitate another channel's exact characters, scripts, or distinctive visual identity.
- Avoid unsupported financial/health claims and fabricated statistics.
- Check YouTube's current monetization rules before scaling.
