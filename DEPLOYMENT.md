# 🚀 Deployment Guide

Complete guide to deploy the Employee Assessment Dashboard to Streamlit Cloud.

## 📋 Prerequisites Checklist

Before starting, ensure you have:

- [ ] **GitHub Account**: Create one at https://github.com if needed
- [ ] **GitHub CLI**: Installed and authenticated
- [ ] **Supabase Project**: Set up with database tables
- [ ] **Streamlit Cloud Account**: Create at https://share.streamlit.io

---

## 📝 Step-by-Step Deployment

### Phase 1: Prepare Supabase Database

#### 1.1 Access Your Supabase Project

Go to: https://supabase.com/dashboard

You should have a project like `tehsayaa's Project` (`bxllorfclvmwyelzcuwo`)

#### 1.2 Get Your Credentials

1. In Supabase Dashboard, go to **Project Settings** → **API**
2. Copy these values:
   - **Project URL**: `https://bxllorfclvmwyelzcuwo.supabase.co`
   - **anon/public key**: Your anon key

#### 1.3 Verify Database Table

Ensure the `employee_assessments` table exists with correct schema:

```sql
-- In Supabase SQL Editor, run:
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_name = 'employee_assessments';
```

Expected columns:
- `id`, `cc`, `department`, `project_group`, `year`, `month`
- `target_fpoint`, `actual_fpoint`, `k_performance`
- `created_at`, `updated_at`

#### 1.4 Check Row Level Security (RLS)

```sql
-- Verify RLS policies
SELECT * FROM pg_policies WHERE tablename = 'employee_assessments';
```

You should have policies for:
- SELECT (read access)
- INSERT (upload access)
- UPDATE
- DELETE

If missing, run:

```sql
-- Enable RLS
ALTER TABLE public.employee_assessments ENABLE ROW LEVEL SECURITY;

-- Create policies
CREATE POLICY "Enable read access for all users"
ON public.employee_assessments FOR SELECT USING (true);

CREATE POLICY "Enable insert for all users"
ON public.employee_assessments FOR INSERT WITH CHECK (true);

CREATE POLICY "Enable update for all users"
ON public.employee_assessments FOR UPDATE USING (true);

CREATE POLICY "Enable delete for all users"
ON public.employee_assessments FOR DELETE USING (true);
```

---

### Phase 2: Push Code to GitHub

#### 2.1 Navigate to Your Clean Repository

```bash
cd d:\employee-dashboard-cloud
```

#### 2.2 Create GitHub Repository & Push

**Option A: Using GitHub CLI (Recommended)**

```bash
# Make sure you're authenticated
gh auth status

# Create public repository and push
gh repo create employee-dashboard-cloud --public --source=. --remote=origin --push
```

**Option B: Manual GitHub Creation**

1. Go to https://github.com/new
2. Repository name: `employee-dashboard-cloud`
3. Make it **Public** (required for Streamlit Cloud)
4. Don't initialize with README
5. Click "Create repository"
6. Push your code:

```bash
cd d:\employee-dashboard-cloud
git remote add origin https://github.com/YOUR_USERNAME/employee-dashboard-cloud.git
git branch -M main
git push -u origin main
```

#### 2.3 Verify Deployment

Visit: `https://github.com/tehsayaa/employee-dashboard-cloud`

You should see:
- ✅ `README.md`
- ✅ `streamlit_dashboard/` folder with `app_supabase.py`
- ✅ `requirements.txt`
- ✅ `.env.example`

---

### Phase 3: Deploy to Streamlit Cloud

#### 3.1 Access Streamlit Cloud

Go to: https://share.streamlit.io

#### 3.2 Connect Your GitHub Account

1. Click **"New app"**
2. If prompted, authorize Streamlit to access your GitHub

#### 3.3 Configure Your App

Fill in the deployment form:

| Field | Value |
|-------|-------|
| **Repository** | `employee-dashboard-cloud` |
| **Branch** | `main` |
| **Main file path** | `streamlit_dashboard/app_supabase.py` |

#### 3.4 Configure Secrets (Important!)

Click **"Advanced settings"** and add these secrets:

##### Secret 1: SUPABASE_URL

```
Key: SUPABASE_URL
Value: https://bxllorfclvmwyelzcuwo.supabase.co
```

##### Secret 2: SUPABASE_ANON_KEY

```
Key: SUPABASE_ANON_KEY
Value: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJ4bGxvcmZjbHZtd3llbHpjdXdvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDgzNjI4OTcsImV4cCI6MjA2MzkzODg5N30.QgEOh1wUXQC212fOVu2w88PXckwGpXCMB4V0GNVYG6U
```

##### Secret 3: ADMIN_EMAIL

```
Key: ADMIN_EMAIL
Value: admin@dev.local
```

Or use your preferred admin email.

#### 3.5 Deploy

1. Click **"Deploy"**
2. Wait for the build to complete (usually 1-2 minutes)
3. Streamlit Cloud will install dependencies and start your app

#### 3.6 Access Your Live App

Once deployed, your app will be available at:

```
https://employee-dashboard-cloud.streamlit.app
```

Or a custom URL if you renamed it.

---

## ✅ Post-Deployment Checklist

### Test Your Deployment

1. **Access the App**
   - Visit your Streamlit Cloud URL
   - Should see login screen

2. **Test Authentication**
   - Email should be pre-filled with admin email
   - Click "🚀 Enter Dashboard"

3. **Test Admin Features**
   - Login as admin (use the email from `ADMIN_EMAIL`)
   - Sidebar should show "Admin Panel"
   - Try uploading a sample Excel file

4. **Test Dashboard**
   - Verify data loads correctly
   - Check all tabs (Overview, Leaderboard, Comparison, Details, Criteria Guide)
   - Verify charts render properly

### Common Issues & Solutions

#### Issue 1: "Module not found" error

**Symptom**: Build fails with `ModuleNotFoundError: No module named 'supabase'`

**Solution**:
- Verify `requirements.txt` is in the correct location
- File should be at: `streamlit_dashboard/requirements.txt`
- Check that all dependencies are listed

#### Issue 2: "Missing environment variables"

**Symptom**: App shows "Missing Configuration" error

**Solution**:
- Go to Streamlit Cloud → Your app → Settings
- Verify all 3 secrets are added:
  - `SUPABASE_URL`
  - `SUPABASE_ANON_KEY`
  - `ADMIN_EMAIL`

#### Issue 3: Supabase connection refused

**Symptom**: "Error loading data: APIError" or connection timeout

**Solution**:
- Verify Supabase URL is correct (no trailing slash)
- Check Supabase project is active (not paused)
- Verify anon key is valid
- Check RLS policies allow SELECT

#### Issue 4: Upload fails

**Symptom**: "Upload failed: row-level security policy violation"

**Solution**:
- In Supabase SQL Editor, verify INSERT policy exists
- Run: `SELECT * FROM pg_policies WHERE tablename = 'employee_assessments';`
- If missing, recreate policies (see Phase 1.4)

#### Issue 5: App shows "No data available"

**Symptom**: Warning message instead of dashboard

**Solution**:
- Login as admin
- Upload Excel data using Admin Panel
- Ensure Excel has correct columns: `cc`, `Department of Member`, `Project Group`, `Year`, `Month`, `Sum of Target Fpoint`, `Sum of Actual Fpoint`, `Sum of K Performance(%)`

---

## 🔒 Security Checklist

### For Production Deployment

- [ ] **Change Admin Email**: Use a real admin email, not `admin@dev.local`
- [ ] **Enable OAuth**: Implement proper Google OAuth (currently using demo mode)
- [ ] **Restrict Upload**: Add authentication check before allowing uploads
- [ ] **Use Service Role Key**: For admin operations, consider using service role key (never expose anon key for writes)
- [ ] **Add Rate Limiting**: Prevent abuse of upload functionality
- [ ] **Enable HTTPS**: Streamlit Cloud provides this automatically
- [ ] **Monitor Logs**: Check Streamlit Cloud logs regularly

### Data Privacy

- [ ] **Anonymize Data**: Ensure no sensitive employee PII is exposed
- [ ] **Access Control**: Limit who can view the dashboard
- [ ] **Audit Logs**: Track who uploads data and when
- [ ] **Backup Database**: Regular Supabase backups

---

## 📊 Monitoring & Maintenance

### Streamlit Cloud Features

1. **Logs**: View at `https://share.streamlit.io` → Your app → Logs
2. **Metrics**: Monitor CPU usage, memory, and requests
3. **Deployments**: View deployment history and rollback if needed

### Supabase Features

1. **Database Logs**: Supabase Dashboard → Logs
2. **Performance**: Query performance insights
3. **Backups**: Automated daily backups

### Regular Maintenance Tasks

**Weekly**:
- Check Streamlit Cloud logs for errors
- Verify data uploads are working
- Monitor dashboard usage

**Monthly**:
- Review and optimize database queries
- Update dependencies (`requirements.txt`)
- Test Excel upload with new data

**Quarterly**:
- Review and adjust scoring weights if needed
- Update documentation
- Security audit

---

## 🔄 Updating Your Deployment

### How to Update the App

1. **Make Changes Locally**
   ```bash
   cd d:\employee-dashboard-cloud
   # Edit files...
   ```

2. **Commit Changes**
   ```bash
   git add .
   git commit -m "Update: Description of changes"
   ```

3. **Push to GitHub**
   ```bash
   git push origin main
   ```

4. **Streamlit Cloud Auto-Deploys**
   - Streamlit Cloud detects the push
   - Automatically redeploys your app
   - Usually takes 1-2 minutes

5. **Verify Deployment**
   - Visit your app URL
   - Test the new features

### Rollback if Needed

1. Go to Streamlit Cloud → Your app
2. Click **"Deployments"**
3. Find the previous working version
4. Click **"Rollback"**
5. Or revert Git commit and push

---

## 📞 Support & Resources

### Documentation

- **This Repo**: `README.md` - Complete code documentation
- **Streamlit Docs**: https://docs.streamlit.io
- **Supabase Docs**: https://supabase.com/docs

### Troubleshooting

1. **Check Logs**: Streamlit Cloud logs first
2. **GitHub Issues**: Check if similar issues exist
3. **Community**: Streamlit Community forum

### Emergency Contacts

- **Streamlit Status**: https://status.streamlit.io
- **Supabase Status**: https://status.supabase.com

---

## 🎉 Success Criteria

Your deployment is successful when:

- ✅ App loads at `https://your-app.streamlit.app`
- ✅ Login screen appears with pre-filled email
- ✅ Admin can upload Excel files
- ✅ Dashboard displays data correctly
- ✅ All tabs and charts work
- ✅ No console errors

---

## 📝 Quick Reference Commands

### GitHub Operations

```bash
# Push updates
git add .
git commit -m "Update description"
git push origin main

# Check status
git status

# View logs (after deployment)
gh repo view employee-dashboard-cloud
```

### Streamlit Cloud

```bash
# Open app in browser
start https://employee-dashboard-cloud.streamlit.app

# Or use gh to open
gh repo view employee-dashboard-cloud --web
```

### Local Testing

```bash
# Test locally before pushing
cd d:\employee-dashboard-cloud\streamlit_dashboard
streamlit run app_supabase.py
```

---

## 🎓 Next Steps

After successful deployment:

1. **Share with Team**: Send the app URL to your team
2. **Train Users**: Show how to upload data and view dashboard
3. **Gather Feedback**: Collect user feedback for improvements
4. **Monitor Usage**: Track how often the app is used
5. **Iterate**: Make improvements based on feedback

---

**Last Updated**: December 2025
**Version**: 1.0.0
**Deployment Target**: Streamlit Cloud + Supabase
