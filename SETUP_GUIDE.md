# Publishing Your Obsidian Liquid Glass GitHub Profile

Everything inside this folder is **production-ready**, self-hosted (no broken external embeds or third-party templates), and wired to auto-update daily via GitHub Actions.

---

## 1. Go to the Right Folder in PowerShell

Your terminal opens in `C:\Users\admin`, so use the **full path**:

```powershell
cd "C:\Users\admin\Documents\Codex\2026-12-01\files-pasted-by-the-user-gpr\github-profile-salik-kazi"
```

Verify you're in the right place:

```powershell
ls
```

You should see `README.md`, `SETUP_GUIDE.md`, `assets`, `scripts`, and `.github`.

---

## 2. Push to `salik-kazi/salik-kazi`

Run these commands one by one:

```powershell
git init -b main
git add .
git commit -m "feat: obsidian liquid glass profile, holo card, solar system & auto trail"
git remote add origin https://github.com/salik-kazi/salik-kazi.git
git push -u origin main --force
```

> **If Git asks for login:** A browser window (Git Credential Manager) will pop up — sign in to your `salik-kazi` GitHub account and authorize it.
>
> **If `git` isn't recognized:** Install Git from https://git-scm.com/download/win, reopen PowerShell, and re-run Step 1 & 2.
>
> **Alternative (no command line):** Open https://github.com/salik-kazi/salik-kazi → **Add file** → **Upload files**, and drag in `README.md`, `assets/`, `scripts/`, and `.github/` (note: uploading `.github/` via the web UI requires creating `.github/workflows/update-profile.yml` using **Add file → Create new file**).

---

## 3. Turn On Automatic Daily Updates (GitHub Actions)

1. Open `https://github.com/salik-kazi/salik-kazi/settings/actions`
2. Under **Workflow permissions**, select **Read and write permissions** → click **Save**.
3. Open `https://github.com/salik-kazi/salik-kazi/actions`
4. Click **Update Obsidian Glass Profile** on the left → **Run workflow** → **Run workflow**.
5. Wait ~20 seconds and refresh your profile `https://github.com/salik-kazi` — your **real live GitHub contribution heatmap, streak, repo count, stars, and primary language** will now auto-refresh every single day at `00:00 UTC`.

---

## 4. Polish Your GitHub Profile Sidebar (5 Minutes)

Go to `https://github.com/settings/profile`:

- **Avatar:** Upload `assets\avatar-github-512.jpg` (512×512 optimized from your uploaded image).
- **Name:** `Salik Kazi`
- **Bio:** `Founder · Aletheia & Sesus Labs | CSE (AI & ML) | Intelligence begins in code. Sovereignty ends in silicon.`
- **Company:** `Aletheia`
- **Social link:** `https://www.linkedin.com/in/salik-kazi-275811448`

Then on `https://github.com/salik-kazi`, click **Customize your pins** and pin:
1. `Data-Science-machine-learning-project`
2. `dsa-learning-lab`
3. `neetcode-submissions`
4. `salik-kazi.github.io` *(once you add a portfolio site there)*

---

## 5. Folder Contents

| File | Purpose |
| :--- | :--- |
| `README.md` | Minimal layout stitching all custom SVGs + real repository table |
| `assets/hero-banner.svg` | Liquid glass hero + animated iridescent **Holographic Developer ID Card** |
| `assets/manifesto-frame.svg` | **From Models to Metal** — animated 3-layer stack blueprint (Intelligence → Infra → Silicon) |
| `assets/solar-system.svg` | Animated orbital **Solar System** mapping Aletheia, Sesus Labs, GPR Connect & repos |
| `assets/telemetry-glass.svg` | 3-pane glass signal card, **live GitHub stats**, and domain focus bars |
| `assets/contribution-trail.svg` | 53×7 obsidian-to-emerald heatmap with your **animated avatar sweeper** |
| `assets/stack-glass.svg` | 4-column glass stack matrix (`AI/ML`, `MLOps`, `MERN`, `Silicon & Systems`) |
| `assets/footer-glass.svg` | Minimal closing specular rule |
| `scripts/generate_assets.py` | Pure-Python SVG generator — customize text, colors, or planets anytime |
| `scripts/update_profile.py` | Live GitHub REST + GraphQL telemetry updater |
| `.github/workflows/update-profile.yml` | Daily GitHub Action keeping metrics & heatmap live |
