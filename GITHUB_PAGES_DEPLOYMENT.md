# 🚀 GitHub Pages Deployment Guide

This guide explains how to properly deploy your EmoVoice application to GitHub Pages.

## ❌ What Was Wrong

Your current setup was deploying **documentation (markdown files)** instead of the **React application**. Here's what was missing:

1. ❌ **No built React app** - Only markdown files in repo
2. ❌ **No build workflow** - Wasn't running `npm run build`
3. ❌ **Wrong base path** - Vite config didn't have GitHub Pages path
4. ❌ **No deployment step** - Workflow wasn't actually deploying
5. ❌ **No backend configuration** - Frontend couldn't talk to API

## ✅ What's Fixed

### 1. **Updated Vite Config**
```typescript
base: process.env.VITE_BASE_URL || '/Speech-Emotion-Recognition/'
```
- Now uses the correct GitHub Pages URL path
- Allows override via environment variables

### 2. **Complete GitHub Actions Workflow**
- Builds React app: `npm run build`
- Uploads to GitHub Pages
- Deploys automatically on push

### 3. **API Configuration**
- Frontend can connect to a deployed backend
- Configurable via environment variables

---

## 🎯 Deployment Architecture

```
┌─────────────────────────────────────┐
│   Your Local Repository             │
│  (React + FastAPI + Docs)           │
└──────────────┬──────────────────────┘
               │ git push
               ↓
┌─────────────────────────────────────┐
│   GitHub Repository                 │
│  (amulyaagnihotri/Speech-Emotion... │
└──────────────┬──────────────────────┘
               │ GitHub Actions Workflow
               ├─→ npm install
               ├─→ npm run build (creates dist/)
               └─→ Deploy dist/ to GitHub Pages
                       ↓
┌──────────────────────────────────────┐
│   GitHub Pages                       │
│   https://amulyaagnihotri.github...  │
│   /{repository-name}/                │
│                                      │
│   ✅ React App Running Here          │
└──────────────────────────────────────┘
```

---

## 📋 Step-by-Step Setup

### Step 1: Verify GitHub Repository Settings

1. Go to your GitHub repository
2. Click **Settings**
3. Scroll to **Pages**
4. Under "Build and deployment":
   - **Source**: Select "GitHub Actions"
   - Click Save

### Step 2: Build and Push Latest Code

```bash
cd "e:\Speech Emotion Recognition (SER)"

# Build the React app locally
cd app
npm install
npm run build

# Verify build was created
cd dist
ls  # Should show index.html, assets/, etc.

cd ../..

# Commit and push
git add .
git commit -m "Fix: Enable GitHub Pages deployment with correct base path"
git push origin main
```

### Step 3: Monitor GitHub Actions

1. Go to GitHub repository
2. Click **Actions** tab
3. Watch the "Deploy to GitHub Pages" workflow
4. Wait for it to complete (usually 1-2 minutes)

### Step 4: Access Your Deployed App

After deployment completes:
```
https://amulyaagnihotri.github.io/Speech-Emotion-Recognition/
```

---

## ⚙️ Backend Configuration

Your frontend needs a backend to function. You have three options:

### Option A: Deploy Backend to Render/Railway (Recommended)

1. **Render** (Free tier available)
   - https://render.com
   - Deploy the `backend/` folder
   - Note the deployed URL

2. **Railway** (Free tier available)
   - https://railway.app
   - Deploy the `backend/` folder
   - Note the deployed URL

3. **Set GitHub Secret**
   ```
   Go to Settings → Secrets and variables → Actions
   Create new secret: VITE_API_URL
   Value: https://your-backend-url.com
   ```

### Option B: Use Local Backend (Development Only)

For testing locally:
```bash
# Terminal 1: Backend
cd backend && python app.py

# Terminal 2: Frontend
cd app && npm run dev
```

### Option C: Use Public Demo Backend

If you have a demo backend running:
```
Add VITE_API_URL to GitHub repository secrets
```

---

## 🔐 GitHub Secrets Configuration

For the deployment to work properly with a backend:

1. Go to **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret**
3. Add this secret:

```
Name: VITE_API_URL
Value: https://your-deployed-backend-url.com
        (or leave empty for demo mode)
```

4. The workflow will use this in the build:
```yaml
env:
  VITE_API_URL: ${{ secrets.VITE_API_URL }}
```

---

## 📁 What Gets Deployed

### ✅ Deployed to GitHub Pages
```
dist/
├── index.html          # Main app entry
├── assets/
│   ├── index-*.js     # React app (bundled & minified)
│   └── index-*.css    # Styles (bundled & minified)
└── vite.svg            # Assets
```

### ❌ NOT Deployed
- Documentation files (markdown)
- Backend code (Python)
- Source code (TypeScript/JSX)
- node_modules
- Virtual environments

---

## 🧪 Testing Deployment

### Test 1: Check Build Locally
```bash
cd app
npm run build
npm run preview
# Open: http://localhost:4173/Speech-Emotion-Recognition/
```

### Test 2: Check GitHub Actions
1. Go to **Actions** tab
2. Click latest "Deploy to GitHub Pages" run
3. Verify all steps passed (green checkmarks)

### Test 3: Check Live Site
```
https://amulyaagnihotri.github.io/Speech-Emotion-Recognition/
```

Should show:
- ✅ Navigation bar
- ✅ Hero section with title
- ✅ Performance metrics
- ✅ Buttons (Analyze, Research)
- ✅ All styling and layout

---

## 🚨 Troubleshooting

### Issue: Still Showing Documentation Files

**Problem**: GitHub Pages is serving markdown instead of React app

**Solution**:
```bash
# Make sure dist/ is in the repo (remove from .gitignore)
# Or: Rebuild and push
cd app && npm run build
git add app/dist/
git commit -m "Add built dist folder"
git push
```

### Issue: Blank Page or 404

**Problem**: React Router or base path issue

**Solution**:
```bash
# Verify vite.config.ts has correct base
# base: '/Speech-Emotion-Recognition/'

# Rebuild
npm run build

# Test locally
npm run preview
# Should work at http://localhost:4173/Speech-Emotion-Recognition/
```

### Issue: "GitHub Actions" not available in Pages settings

**Problem**: Need to enable GitHub Actions

**Solution**:
1. Go to **Settings** → **Actions** → **General**
2. Make sure "Allow all actions and reusable workflows" is selected
3. Go back to **Pages**
4. Should now see "GitHub Actions" option

### Issue: API Calls Failing (CORS Error)

**Problem**: Backend not configured

**Solution**:
1. Deploy backend to Render/Railway
2. Add VITE_API_URL to GitHub secrets
3. Update frontend code to use environment variable:

```typescript
// In useApi.ts or similar
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
```

### Issue: "Permission denied" Error in Workflow

**Problem**: Insufficient permissions

**Solution**: Check **Settings** → **Actions** → **General**:
- Read and write permissions: ✅ Selected
- Allow GitHub Actions to create PRs: ✅ Selected

---

## 📊 Expected Result After Deployment

```
┌─────────────────────────────────────────────┐
│  https://amulyaagnihotri.github.io/...      │
├─────────────────────────────────────────────┤
│  [🎙️ EmoVoice] [HOME] [ANALYZE] [RESEARCH] │
├─────────────────────────────────────────────┤
│                                             │
│     Turn Speech into Understanding           │
│                                             │
│     AI-Powered Emotion Recognition          │
│     from Speech Audio                       │
│                                             │
│  [📊 Analyze Audio] [📖 View Research]     │
│                                             │
├─────────────────────────────────────────────┤
│  Performance Metrics                        │
│  ├─ Random Forest: 72.4%                   │
│  ├─ CNN Model: 84.7%                       │
│  └─ Emotions: Happy, Sad, Angry, Neutral   │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🔄 Workflow Diagram

```
Developer pushes code
         ↓
GitHub receives push
         ↓
GitHub Actions triggers workflow
         ↓
Checkout code
         ↓
Setup Node.js 20
         ↓
Install npm dependencies
         ↓
Build React app (npm run build)
         ↓
Create dist/ folder with optimized files
         ↓
Upload artifact
         ↓
Deploy to GitHub Pages
         ↓
✅ App available at github.io URL
```

---

## 💡 Pro Tips

### Tip 1: Auto-Deploy on Every Push
The workflow is already set to trigger on every push to `main`. No additional setup needed.

### Tip 2: Manual Deploy Anytime
```
Go to Actions → Deploy to GitHub Pages → Run workflow
```

### Tip 3: Track Deployment Status
Watch the Actions tab to see:
- Build time
- Deployment size
- Any errors

### Tip 4: Preview Before Publishing
```bash
npm run preview
# Opens http://localhost:4173/Speech-Emotion-Recognition/
```

### Tip 5: Keep Dist Up to Date
```bash
# After making changes
npm run build
git add app/dist/
git commit -m "Update dist after changes"
git push
```

---

## 📚 File Changes Made

```diff
app/vite.config.ts
- base: './',
+ base: process.env.VITE_BASE_URL || '/Speech-Emotion-Recognition/',

.github/workflows/deploy.yml
+ - name: Deploy to GitHub Pages
+   id: deployment
+   uses: actions/deploy-pages@v4
```

---

## ✅ Verification Checklist

Before considering deployment complete:

- [ ] Repository settings → Pages shows "GitHub Actions"
- [ ] Latest GitHub Actions workflow shows ✅ all steps passed
- [ ] Visiting https://amulyaagnihotri.github.io/Speech-Emotion-Recognition/ shows React app
- [ ] Navigation bar displays
- [ ] Hero section visible
- [ ] Styling and layout correct
- [ ] API endpoint configured (if backend needed)

---

## 🎉 After Deployment

### Share Your App
```
🚀 Check out my Speech Emotion Recognition app!
https://amulyaagnihotri.github.io/Speech-Emotion-Recognition/
```

### Monitor Performance
- Check GitHub Actions for build times
- Monitor any errors in the workflow
- Test regularly to ensure it's working

### Continuous Updates
```bash
# After making changes
npm run build        # Build locally
git add .
git commit -m "Your changes"
git push             # Auto-deploys!
```

---

## ❓ FAQ

**Q: Why do I need to build the app?**
A: The React app needs to be compiled from TypeScript/JSX into JavaScript that browsers understand. `npm run build` creates the optimized `dist/` folder.

**Q: Can I edit files directly in GitHub?**
A: No. Always make changes locally, build, and push. GitHub Pages only deploys the built app.

**Q: How long does deployment take?**
A: Usually 1-2 minutes from push to live. Check Actions tab for status.

**Q: Can I use a custom domain?**
A: Yes. Go to Settings → Pages → Custom domain. Then update DNS records.

**Q: What if deployment fails?**
A: Check the GitHub Actions workflow logs for errors. Most common: missing dependencies or build errors.

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| Build locally | `cd app && npm run build` |
| Preview build | `npm run preview` |
| Deploy | `git push origin main` |
| Check status | GitHub → Actions tab |
| View live app | `https://amulyaagnihotri.github.io/Speech-Emotion-Recognition/` |
| View workflow logs | GitHub → Actions → Latest run |

---

**Status**: ✅ Ready for GitHub Pages Deployment

**Next Step**: Follow "Step-by-Step Setup" above to deploy!
