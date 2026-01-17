# GitHub Repository Setup Guide

Your code is ready to push! Follow these steps:

## Option 1: Create Repo via GitHub Website (Recommended)

1. **Go to GitHub**: https://github.com/new
2. **Create a new repository**:
   - Repository name: `sports-events-fetcher` (or any name you prefer)
   - Description: "Fetch historical and scheduled sports events in the US from Ticketmaster and TheSportsDB APIs"
   - Set to **Public** or **Private** (your choice)
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
3. **Click "Create repository"**

4. **Then run these commands** (replace `YOUR_USERNAME` with your GitHub username):

```bash
cd /Users/ayushdubey/Desktop/events

# Add the remote repository
git remote add origin https://github.com/YOUR_USERNAME/sports-events-fetcher.git

# Push to GitHub
git push -u origin main
```

## Option 2: Using SSH (if you have SSH keys set up)

```bash
cd /Users/ayushdubey/Desktop/events

# Add the remote repository (replace YOUR_USERNAME)
git remote add origin git@github.com:YOUR_USERNAME/sports-events-fetcher.git

# Push to GitHub
git push -u origin main
```

## After Pushing

Your repository will be available at:
`https://github.com/YOUR_USERNAME/sports-events-fetcher`

---

**Note**: You'll be prompted for your GitHub username and password (or use a personal access token if you have 2FA enabled).
