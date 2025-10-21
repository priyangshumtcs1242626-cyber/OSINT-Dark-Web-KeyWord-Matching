# 🔧 MinIO Setup Guide - Quick Fix

## Current Situation:

✅ **MinIO IS RUNNING** on `http://localhost:9001`  
❌ **Buckets DON'T EXIST** yet  
❌ **Credentials MISMATCH** between .env and MinIO  

---

## EASIEST SOLUTION (5 minutes):

### Create Buckets Manually in Browser

**Step 1:** MinIO Console is already open in your browser
- URL: `http://localhost:9001/browser`

**Step 2:** Login
- Username: `minioadmin`
- Password: `minioadmin`

**Step 3:** Create First Bucket
1. Click the **"+ Create Bucket"** button (top right)
2. Bucket Name: `darkweb-screenshots`
3. Click **"Create Bucket"**

**Step 4:** Create Second Bucket
1. Click **"+ Create Bucket"** again
2. Bucket Name: `darkweb-html`
3. Click **"Create Bucket"**

**Step 5:** Update .env file
Replace the storage credentials in `.env`:
```env
STORAGE_ACCESS_KEY="minioadmin"
STORAGE_SECRET_KEY="minioadmin"
```

**Step 6:** Restart Crawler Worker
```powershell
# In crawler worker terminal:
Ctrl+C
celery -A backend.crawler.tasks worker --loglevel=info --pool=solo --concurrency=5
```

**Step 7:** Test
```powershell
python scripts/test_direct_crawl.py
python scripts/view_screenshots.py
```

---

## ALTERNATIVE - Let Me Update .env

If you want, I can update your `.env` file to use MinIO's default credentials:

**Change from:**
```env
STORAGE_ACCESS_KEY="minio_Xk9v2Lq7GfH1"
STORAGE_SECRET_KEY="s3cr3tM1n10K3y_9xR2tYv7wQpZ6bN4cV"
```

**Change to:**
```env
STORAGE_ACCESS_KEY="minioadmin"
STORAGE_SECRET_KEY="minioadmin"
```

Then run the bucket creation script:
```powershell
python scripts/setup_minio.py
```

---

## Why This Happened:

Your `.env` file has custom MinIO credentials (`minio_Xk9v2Lq7GfH1`) but MinIO is using the default credentials (`minioadmin`).

When your system tries to save screenshots:
1. ✅ Connects to MinIO (port 9000)
2. ❌ Authentication fails (wrong credentials)
3. ❌ Can't create/access buckets
4. ✅ Falls back to local filesystem (my recent fix)

---

## What Will Happen After Fix:

✅ Screenshots save to MinIO (object storage)  
✅ HTML archives save to MinIO  
✅ No more "InvalidAccessKeyId" errors  
✅ Proper cloud-like storage for evidence  

---

## Quick Decision Matrix:

| Option | Time | Skill Needed | Recommended |
|--------|------|--------------|-------------|
| **A: Manual in Browser** | 2 min | None | ✅ **YES** |
| **B: Update .env** | 1 min | Basic | ✅ Yes |

**Both work! Choose whichever you prefer.**

---

## After Setup:

Your system will use **TWO storage methods**:

1. **MinIO (Primary):** Cloud-like object storage
   - Screenshots → `darkweb-screenshots` bucket
   - HTML → `darkweb-html` bucket

2. **Local Filesystem (Backup):** My recent fix
   - If MinIO fails, saves to `screenshots/` folder
   - You already have this working!

---

**The local filesystem fallback I added means your system ALREADY WORKS even without MinIO! But MinIO provides better organization and scalability for your MTech project.**
