# Deployment Guide

This guide walks you through deploying the Canadian Pay Calculator to Render and setting up UptimeRobot to keep it awake.

## Prerequisites

Before deploying, ensure you have:
- A GitHub account
- Your code pushed to a GitHub repository
- A Render account (free tier available)

## Step 1: Prepare Your Repository

Your repository should have these files:

```
income-calculator/
├── app.py                 # Flask application
├── tax_calculator.py      # Tax calculation engine
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # HTML template
├── static/
│   ├── style.css          # Styles
│   └── app.js             # JavaScript
└── README.md              # Documentation
```

### Create requirements.txt

If you haven't already, create a `requirements.txt` file:

```
Flask>=3.1.2
gunicorn>=21.2.0
```

Commit this file:

```bash
git add requirements.txt
git commit -m "Add requirements.txt for deployment"
git push origin main
```

## Step 2: Deploy to Render

### 2.1 Sign Up for Render

1. Go to [render.com](https://render.com)
2. Click **"Get Started for Free"**
3. Sign up with your GitHub account (recommended for easy integration)

### 2.2 Create a New Web Service

1. In the Render Dashboard, click **"New +"** button (top right)
2. Select **"Web Service"**
3. Connect your GitHub repository:
   - Find `income-calculator` in the list
   - Click **"Connect"**
   - Authorize Render if prompted

### 2.3 Configure Your Service

Fill in the following details:

| Field | Value |
|-------|-------|
| **Name** | `income-calculator` (or your preferred name) |
| **Language** | `Python 3` |
| **Branch** | `main` (or your default branch) |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app` |
| **Plan** | `Free` |

### 2.4 Deploy

1. Click **"Create Web Service"**
2. Wait for the build to complete (2-5 minutes)
3. Your app will be live at: `https://income-calculator.onrender.com`

### 2.5 Verify Deployment

- Visit your Render URL
- Test the calculator by entering a pay amount
- Check the "Logs" tab in Render dashboard if you see any errors

## Step 3: Set Up UptimeRobot (Prevent Spin-Down)

Render's free tier spins down your server after **15 minutes of inactivity**. The next request takes 30-60 seconds to wake up. UptimeRobot pings your site every few minutes to keep it awake.

### 3.1 Sign Up for UptimeRobot

1. Go to [uptimerobot.com](https://uptimerobot.com)
2. Click **"Sign Up Free"**
3. Create an account with email/password or Google/GitHub

### 3.2 Add a New Monitor

1. In the UptimeRobot dashboard, click **"Add New Monitor"**
2. Configure the monitor:

| Setting | Value |
|---------|-------|
| **Monitor Type** | `HTTP(s)` |
| **Friendly Name** | `Income Calculator` |
| **URL** | `https://income-calculator.onrender.com` (your Render URL) |
| **Monitoring Interval** | `5 minutes` (free tier minimum) |

3. Click **"Create Monitor"**

### 3.3 Verify It's Working

- Wait 5-10 minutes
- Check the monitor status in UptimeRobot (should show "Up")
- Your Render app will now stay awake 24/7

## Step 4: Optional - Set Up Notifications

UptimeRobot can notify you if your site goes down:

1. In UptimeRobot, go to **"Alert Contacts"**
2. Add your preferred notification method:
   - Email (default)
   - Slack
   - Discord
   - SMS (paid)
3. Link the alert contact to your monitor

## Troubleshooting

### Build Fails

**Problem:** Render shows build error

**Solution:**
- Check the "Logs" tab for specific error messages
- Ensure `requirements.txt` is in the root directory
- Verify all dependencies are correctly listed
- Make sure your app runs locally: `uv run python app.py`

### App Won't Start

**Problem:** Deploy succeeds but site shows error

**Solution:**
- Check that `app.py` defines `app = Flask(__name__)`
- Verify the start command is exactly: `gunicorn app:app`
- Check logs for Python errors

### Cold Start Still Happening

**Problem:** Site still slow after UptimeRobot setup

**Solution:**
- Verify the URL in UptimeRobot matches your Render URL exactly
- Ensure monitoring interval is set to 5 minutes (not longer)
- Check that the monitor shows "Up" status
- Wait 10-15 minutes for the first few pings to complete

### Custom Domain (Optional)

To use your own domain:

1. In Render dashboard, go to your service **"Settings"**
2. Click **"Custom Domains"**
3. Add your domain
4. Follow DNS configuration instructions
5. Update UptimeRobot with the new domain

## Updating Your App

After making changes:

```bash
git add .
git commit -m "Your changes"
git push origin main
```

Render automatically redeploys on every push to the main branch!

## Cost Summary

| Service | Cost | Limits |
|---------|------|--------|
| **Render** | Free | 750 hours/month, spins down after 15 min inactivity |
| **UptimeRobot** | Free | 50 monitors, 5-minute interval minimum |
| **GitHub** | Free | Unlimited public repos |

**Total: $0/month** for a continuously running calculator!

## Next Steps

- Share your calculator URL with others
- Add the URL to your resume or portfolio
- Consider adding Google Analytics to track usage
- For production use with high traffic, upgrade to Render's paid tier ($7/month) for always-on service

## Resources

- [Render Flask Documentation](https://render.com/docs/deploy-flask)
- [UptimeRobot Help Center](https://uptimerobot.com/help/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)

---

**Questions?** Check the Render logs or UptimeRobot dashboard for detailed status information.
