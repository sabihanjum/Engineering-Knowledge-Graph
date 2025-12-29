# 🚀 QUICK DEPLOY TO RENDER

## 1️⃣ Push to GitHub

```bash
cd "C:\Users\Sabiha Anjum\Documents\Engineering Knowledge Graph"

git init
git add .
git commit -m "Engineering Knowledge Graph - Ready for deployment"

# Create repo on GitHub first, then:
git remote add origin https://github.com/YOUR_USERNAME/ekg.git
git branch -M main
git push -u origin main
```

## 2️⃣ Deploy on Render

1. Go to **https://dashboard.render.com**
2. Click **"New +"** → **"Blueprint"**
3. Connect your GitHub account
4. Select your `ekg` repository
5. Render detects `render.yaml` automatically
6. Click **"Apply"**
7. Wait ~3 minutes ⏳

## 3️⃣ Your App is Live! 🎉

```
https://engineering-knowledge-graph-XXXX.onrender.com
```

Test it:
```bash
curl https://YOUR_APP.onrender.com/health
curl -X POST https://YOUR_APP.onrender.com/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Who owns payment-service?"}'
```

## ⚙️ Optional: Add Gemini API Key

In Render Dashboard:
- Go to your service → **Environment**
- Add variable: `GEMINI_API_KEY` = `your_key_here`
- Save (triggers redeploy)

## 📝 Files Created for Render

- ✅ `render.yaml` - Deployment config
- ✅ `build.sh` - Build script
- ✅ `.gitignore` - Git ignore rules
- ✅ `DEPLOY_RENDER.md` - Full guide

## 🎬 Record Demo Video

Once live:
1. Open your Render URL
2. Show web UI
3. Run 5-6 example queries
4. Show path/blast radius queries
5. Done! 🎥

## 💰 Cost

**Free Tier:**
- ✅ Free forever
- ⚠️ Spins down after 15 min (wakes in ~30s)
- ✅ 750 hours/month included
- ✅ Public HTTPS URL

**Paid ($7/mo):**
- ✅ Always on (no sleep)
- ✅ Faster performance

## 🔧 Troubleshooting

**Build fails?**
- Check Logs in Render dashboard
- Verify Python 3.11+ in `render.yaml`

**App crashes?**
- Check Logs tab
- Ensure `PORT=8000` and `HOST=0.0.0.0`

**Need help?**
- See `DEPLOY_RENDER.md` for detailed guide
- Render docs: https://render.com/docs

---

**That's it! Your EKG is now live on the internet.** 🌍
