# Deployment Guide - Render.com

## Quick Deploy to Render (Free Tier)

### Option 1: Deploy via render.yaml (Recommended)

1. **Push to GitHub:**
   ```bash
   cd "C:\Users\Sabiha Anjum\Documents\Engineering Knowledge Graph"
   git init
   git add .
   git commit -m "Initial commit: Engineering Knowledge Graph"
   git remote add origin https://github.com/YOUR_USERNAME/engineering-knowledge-graph.git
   git push -u origin main
   ```

2. **Deploy on Render:**
   - Go to https://dashboard.render.com
   - Click "New +" → "Blueprint"
   - Connect your GitHub repository
   - Render will auto-detect `render.yaml` and deploy

3. **Set Environment Variable (Optional):**
   - In Render dashboard → Environment
   - Add `GEMINI_API_KEY` if you want LLM fallback

4. **Access:**
   - Your app will be live at `https://engineering-knowledge-graph-XXXX.onrender.com`

### Option 2: Manual Web Service Creation

1. **Create Web Service:**
   - Go to https://dashboard.render.com
   - Click "New +" → "Web Service"
   - Connect your GitHub repo

2. **Configure:**
   ```
   Name: engineering-knowledge-graph
   Region: Oregon (or closest to you)
   Branch: main
   Runtime: Python 3
   Build Command: pip install -r requirements.txt && python -m scripts.cli ingest
   Start Command: python main.py
   Instance Type: Free
   ```

3. **Environment Variables:**
   ```
   PORT=8000
   HOST=0.0.0.0
   GRAPH_STORE_PATH=/opt/render/project/src/data/graph.json
   GEMINI_API_KEY=(optional, add your key)
   ```

4. **Deploy:**
   - Click "Create Web Service"
   - Wait ~5 minutes for build

### Configuration Files Included

- `render.yaml` - Infrastructure as Code for Render
- `build.sh` - Build script (installs deps + builds graph)
- `requirements.txt` - Python dependencies
- `main.py` - Entry point (FastAPI server)

### Important Notes

**Free Tier Limitations:**
- Service spins down after 15 min inactivity (first request takes ~30s to wake)
- 750 hours/month free compute
- Public URL with SSL included

**Persistence:**
- Graph data persists in `/opt/render/project/src/data/graph.json`
- Survives deployments (files in project root persist)

**Cold Starts:**
- First request after inactivity: ~30 seconds (service wake up)
- Subsequent requests: <100ms

### Testing Deployment

Once deployed, test:

```bash
# Health check
curl https://YOUR_APP.onrender.com/health

# Query test
curl -X POST https://YOUR_APP.onrender.com/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Who owns payment-service?"}'
```

### Troubleshooting

**Build fails:**
- Check Python version (3.11+ required)
- Verify `requirements.txt` has all deps
- Check build logs in Render dashboard

**Service crashes:**
- Check "Logs" tab in Render dashboard
- Ensure `PORT` env var is set to 8000
- Verify `HOST` is 0.0.0.0 (not localhost)

**Graph not building:**
- Ensure `data/` directory exists in repo
- Check `build.sh` executed (`python -m scripts.cli ingest`)
- Review build logs for connector errors

### Scaling Up

For production (paid plans):
- **Starter ($7/mo):** No sleep, faster CPU
- **Standard ($25/mo):** More RAM, autoscaling
- **Pro ($85/mo):** Dedicated resources

With paid plans:
- Add disk for persistent volume
- Enable autoscaling
- Set up health checks
- Configure alerts

### Alternative: Neo4j Add-on

If using Neo4j instead of NetworkX:

1. Add Neo4j database on Render
2. Update `chat/api.py`:
   ```python
   from graph.storage_neo4j import Neo4jStorage
   storage = Neo4jStorage(os.getenv("NEO4J_URI"))
   ```
3. Add `NEO4J_URI` to environment variables

### CI/CD

Render auto-deploys on git push to main:
```bash
# Make changes
git add .
git commit -m "Update connectors"
git push origin main
# Render auto-builds and deploys
```

### Custom Domain

In Render dashboard:
- Settings → Custom Domains
- Add your domain (e.g., ekg.yourcompany.com)
- Update DNS CNAME record

### Monitoring

Free tier includes:
- Basic metrics (CPU, memory, requests)
- Logs (last 7 days)
- Email alerts for crashes

For advanced monitoring, integrate:
- Sentry for error tracking
- Datadog/New Relic for APM
- LogDNA for log aggregation

### Security

Render provides:
- Free SSL/HTTPS
- DDoS protection
- Automatic security updates

To add auth:
```python
# In chat/api.py
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/query", dependencies=[Depends(security)])
def query(...):
    ...
```

### Cost Estimate

**Free Tier:**
- 1 web service: $0/mo (with sleep)
- 750 hours compute
- 100 GB bandwidth

**Paid Tier (Starter):**
- $7/mo per service
- No sleep
- Faster performance

### Next Steps

1. Push code to GitHub
2. Connect to Render
3. Deploy via Blueprint (render.yaml)
4. Test at your Render URL
5. Share URL for demo video

Your app will be live in ~5 minutes! 🚀
