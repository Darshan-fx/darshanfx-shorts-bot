# Darshan Fx — 24/7 YouTube Shorts Automation Setup Guide

Ye folder ek **100% Free, No-API-Key (no OpenAI/Gemini billing)** YouTube Shorts automation hai jo **GitHub Actions** par **24/7** chalta hai — aapka PC band ho tab bhi!

### Isme kya hai?
- **210 Unique Graphic Design Tips** (`data/tips_bank.json`): Photoshop, Real Estate Posters/Carousels, Illustrator, Typography, CorelDRAW, Color Theory & Freelancing — round-robin interleaved (roz varied topics!).
- **Automatic Video Generator** (`scripts/generate_video.py`): 1080×1920 (9:16) Full HD **Software-Tutorial style MP4** — realistic Photoshop / Illustrator / CorelDRAW dark UI window, live canvas Before→After transformation, smooth animated mouse cursor, Hindi/Hinglish voiceover (`edge-tts` — `hi-IN-MadhurNeural`), **official `assets/logo.png`**, and your **real animated `assets/outro.mp4`!**
- **Automatic YouTube Uploader** (`scripts/upload_youtube.py`): Direct **Public** YouTube Short upload with SEO title, `#Shorts`, description & tags.
- **Schedule**: Har 2 ghante mein 1 Short — **8 AM, 10 AM, 12 PM, 2 PM, 4 PM, 6 PM, 8 PM, 10 PM, 12 AM IST** (9 Shorts/day).
- **23+ din tak zero repeat**, phir automatically next cycle loop!

---

## Step 1: Code Ko GitHub Repo Par Push Karo
✅ Repo already ban chuka hai: **`https://github.com/Darshan-fx/darshanfx-shorts-bot`** (Private)
✅ Local folder alag aa chuka hai: **`D:\WEB Projects\youtube-shorts-automation`** (`git init` aur initial commit already done!)

Bas PowerShell open karke ye 4 commands copy-paste karo:

```powershell
cd "D:\WEB Projects\youtube-shorts-automation"
git remote add origin https://github.com/Darshan-fx/darshanfx-shorts-bot.git
git branch -M main
git push -u origin main
```

> Note: Agar `remote origin already exists` aaye, to pehle `git remote set-url origin https://github.com/Darshan-fx/darshanfx-shorts-bot.git` run karke `git push -u origin main` chalana.
> Folder ko apni `darshanfx` website repo mein kabhi push mat karna (warna har 2 ghante Vercel rebuild hogi).

---

## Step 2: YouTube Data API v3 Credentials Nikalo (1 baar, Free)
1. [Google Cloud Console](https://console.cloud.google.com/) open karo (usi Google account se jisme **Darshan Fx** channel hai).
2. Naya project banao (e.g., `darshanfx-shorts`).
3. **APIs & Services → Library** → search **`YouTube Data API v3`** → **Enable** karo.
4. **APIs & Services → OAuth consent screen**:
   - User Type: **External** → App name: `Darshan Fx Shorts Bot` → save karo.
   - **Audience / Test users** mein apna Gmail add karo (jisse Darshan Fx channel hai).
   - **Publish status**: **"In production"** karo ya test user rakho — **NOTE:** Testing mode mein refresh token 7 din mein expire ho sakta hai! **In Production** par click karoge toh refresh token **expire nahi hoga**. (Warning screen aaye to *Advanced → Go to app* click karke login kar lena.)
5. **APIs & Services → Credentials → Create Credentials → OAuth client ID**:
   - Application type: **Desktop app**
   - Download JSON karo aur file ka naam **`client_secret.json`** rakh kar **`D:\WEB Projects\youtube-shorts-automation\`** mein save karo.

---

## Step 3: `YOUTUBE_REFRESH_TOKEN` Generate Karo (1 baar)
Apne PC par Python 3.11+ install hona chahiye (https://www.python.org/downloads/) — install karte waqt **"Add python.exe to PATH"** tick zaroor karna! Phir:

```powershell
cd "D:\WEB Projects\youtube-shorts-automation"
pip install google-auth-oauthlib
python scripts/get_refresh_token.py
```

Browser khulega → **Darshan Fx** Google account select karo → Allow karo. Terminal mein 3 values print hongi:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`

---

## Step 4: GitHub Secrets Add Karo
Apne naye GitHub repo `darshanfx-shorts-bot` mein jao:
**Settings → Secrets and variables → Actions → New repository secret**

Ye 3 secrets add karo:
1. `YOUTUBE_CLIENT_ID`
2. `YOUTUBE_CLIENT_SECRET`
3. `YOUTUBE_REFRESH_TOKEN`

> Security: `client_secret.json` aur ye tokens kabhi kisi ko share mat karna (`.gitignore` already protect karta hai).

---

## Step 5: Pehla Dry-Run Test (Video Preview Dekho!)
1. GitHub repo → **Actions** tab → **`Darshan Fx - 24/7 YouTube Shorts Bot`**.
2. **Run workflow** click karo → **`dry_run`** checkbox **ON** karo → Run!
3. ~1 minute baad green tick aayega → neeche **Artifacts → `preview-short-mp4`** download karke apna pehla generated Short dekho aur awaz suno!

---

## Step 6: Live 24/7 Start!
Jab preview pasand aa jaye:
- Bas kuch aur karne ki zaroorat nahi! Workflow apne aap **har 2 ghante (9 Shorts/day)** **Public** upload karta rahega!
- Turant ek live upload test karna ho to **Run workflow** → `dry_run` **OFF** → `privacy: public` → Run!

---

## Optional Upgrades
- **Dry-run pehle kyun?** Step 5 mein real Hindi/Hinglish voiceover (`hi-IN-MadhurNeural`) wala FINAL Short MP4 bina YouTube par upload kiye preview karne milega!
- **Apna Logo & Outro**: Aapka official HD **`assets/logo.png`** aur animated pen-nib **`assets/outro.mp4`** already lag chuke hain! Kabhi replace karna ho toh same filename se overwrite karke ye run karo: `git add assets; git commit -m "update brand assets"; git push`.
- **Background Music**: Royalty-free track (YouTube Audio Library se) `assets/bg_music.mp3` naam se daal do — bot automatically soft volume par mix kar dega!
- **Female Hindi Voice**: GitHub **Settings → Secrets and variables → Actions → Variables** mein `TTS_VOICE` = `hi-IN-SwaraNeural` set kar do!
- **Schedule change**: `.github/workflows/upload-shorts.yml` mein `cron` line edit kar do (e.g., 2 Shorts/day = `'30 4,14 * * *'`).
- **History / Progress**: `state/history.json` mein har upload ka video ID, URL aur timestamp auto-save hota hai.
