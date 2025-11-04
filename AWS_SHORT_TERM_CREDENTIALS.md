# Using AWS Short-Term Credentials

If you're using AWS short-term (temporary) credentials, follow this guide.

## 🔑 What Are Short-Term Credentials?

Short-term AWS credentials include:
- `AWS_ACCESS_KEY_ID` (starts with `ASIA...`)
- `AWS_SECRET_ACCESS_KEY`
- `AWS_SESSION_TOKEN` ← **This is the key addition!**

These credentials expire after a set time (usually 1-12 hours).

## ✅ Updated Configuration

### Step 1: Get Your Short-Term Credentials

You can get these from:

**Option A: AWS Console**
1. Go to AWS Console → Your username (top right) → Security credentials
2. Create temporary credentials or use AWS CloudShell
3. Copy the three values

**Option B: AWS CLI**
```bash
aws sts get-session-token
```

**Option C: AWS SSO/IAM Identity Center**
```bash
aws sso login
# Credentials are automatically configured
```

**Option D: AWS Academy/Learner Lab**
1. Click "AWS Details" in your lab
2. Copy the credentials shown (includes session token)

### Step 2: Configure .env File

Edit `/packages/backend/.env`:

```bash
# AWS Bedrock Configuration (Short-term credentials)
AWS_REGION=us-east-1

# Your temporary credentials (notice access key starts with ASIA)
AWS_ACCESS_KEY_ID=ASIA...                # ← From AWS
AWS_SECRET_ACCESS_KEY=...                # ← From AWS
AWS_SESSION_TOKEN=IQoJb3JpZ2luX2VjE...  # ← THIS IS REQUIRED for short-term creds!

# OpenAI (stays the same)
OPENAI_API_KEY=sk-...

# Rest of config (no changes needed)
BEDROCK_MODEL_ID=amazon.nova-micro-v1:0
CHROMA_PERSIST_DIRECTORY=./data/chroma_db
CHROMA_COLLECTION_PREFIX=custservice_
SESSION_STORAGE_PATH=./data/sessions
LOG_DIRECTORY=./logs
```

### Step 3: That's It!

The code now supports `AWS_SESSION_TOKEN` automatically. Just run as normal:

```bash
# Verify environment
python setup_environment.py

# Run data ingestion
python scripts/ingest_data.py

# Start backend
uvicorn src.api.main:app --reload
```

## 🔄 When Credentials Expire

Short-term credentials expire (typically after 1-12 hours). When they do:

### Symptoms:
- API returns authentication errors
- Logs show "ExpiredToken" or "InvalidToken" errors
- Backend fails to start with AWS credential errors

### Solution:
1. Get fresh credentials (same method as before)
2. Update `.env` file with new values
3. Restart the backend

```bash
# Stop the server (Ctrl+C)

# Update .env with fresh credentials
nano packages/backend/.env

# Restart
uvicorn src.api.main:app --reload
```

## 🤖 Automatic Credential Refresh (Optional)

If you're using AWS SSO or have AWS CLI configured, you can use boto3's automatic credential refresh:

### Option 1: Use AWS CLI Configured Profile

**Instead of** putting credentials in `.env`, just configure AWS CLI:

```bash
aws configure sso  # or aws configure
```

**Then remove** the credentials from `.env`:
```bash
# Just set the region, let boto3 use AWS CLI credentials
AWS_REGION=us-east-1
# AWS_ACCESS_KEY_ID=  ← Comment out or remove
# AWS_SECRET_ACCESS_KEY=  ← Comment out or remove
# AWS_SESSION_TOKEN=  ← Comment out or remove
```

The code will automatically use your AWS CLI credentials!

### Option 2: Use Environment Variables

Export credentials in your shell before running:

```bash
export AWS_ACCESS_KEY_ID=ASIA...
export AWS_SECRET_ACCESS_KEY=...
export AWS_SESSION_TOKEN=...

# Then run
uvicorn src.api.main:app --reload
```

## 📝 Example: AWS Academy Learner Lab

If you're using AWS Academy:

1. **Start your lab** and wait for it to be ready
2. **Click "AWS Details"** button
3. **Copy the credentials** shown (looks like this):

```
[default]
aws_access_key_id=ASIA...
aws_secret_access_key=...
aws_session_token=IQoJb3JpZ2luX2VjE...
```

4. **Paste into `.env`**:

```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=ASIA...
AWS_SECRET_ACCESS_KEY=...
AWS_SESSION_TOKEN=IQoJb3JpZ2luX2VjE...
```

5. **Run the system normally**

⚠️ **Remember**: Your lab session expires! You'll need to refresh credentials when:
- Lab timer runs out
- You start a new lab session
- You see authentication errors

## ✅ Verification

Test that your short-term credentials work:

```bash
cd packages/backend

# This will test AWS Bedrock connection
python setup_environment.py
```

You should see:
```
✓ AWS credentials configured (region: us-east-1)
✓ AWS Bedrock client initialized successfully
```

## 🐛 Troubleshooting

### "InvalidClientTokenId"
→ Your credentials are wrong. Double-check you copied all three values correctly.

### "ExpiredToken" or "TokenRefreshRequired"
→ Your credentials expired. Get fresh ones and update `.env`.

### "Access denied to model"
→ Your AWS account doesn't have access to Bedrock. Check:
1. Bedrock is available in your region (use us-east-1)
2. Your IAM role/user has Bedrock permissions
3. You've enabled model access in AWS Console → Bedrock → Model access

### Still not working?
Check the specific error in logs and verify:
- All three credential values are in `.env`
- No extra spaces or quotes around values
- Session token is complete (it's very long, ~800+ characters)

## 📚 Additional Resources

- AWS Docs: [Temporary Security Credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html)
- Boto3 Docs: [Credentials](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/credentials.html)

---

**Bottom Line**: The system now fully supports AWS short-term credentials. Just add `AWS_SESSION_TOKEN` to your `.env` file and you're good to go! 🚀

