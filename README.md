# LinkedInese Generator

A serverless web application that transforms mundane statements into cringey, buzzword-laden LinkedIn posts. Built with AWS Lambda, DynamoDB, Bedrock, and API Gateway.

## 🎯 What It Does

Input: "I made coffee this morning"

Output: "Today I **leveraged** my morning routine to **optimize** caffeine intake and **pivot** toward maximum productivity. Sometimes the smallest decisions create the biggest **synergy** between rest and hustle. 💡 #GrowthMindset #ProductivityHacks #CoffeeLeadership #HustleCulture #MorningWins"

## 🏗️ Architecture

```
User (Web Browser)
    ↓
AWS Amplify (Static Hosting)
    ↓
API Gateway (HTTPS Endpoint)
    ↓
AWS Lambda (Python 3.13)
    ↓
├─→ DynamoDB (Mundane Statements + Rate Limiting)
├─→ Bedrock Guardrails (Content Filtering)
└─→ Amazon Bedrock Nova Micro (AI Generation)
```

## 📋 Prerequisites

- AWS Account
- AWS CLI installed and configured
- Python 3.x (for data import script)
- Basic knowledge of AWS services

## 🚀 Deployment Guide

### Step 1: Clone This Repository

```bash
git clone https://github.com/YOUR_USERNAME/linkedinese-generator.git
cd linkedinese-generator
```

### Step 2: Prepare Your Data

Create a file called `sample-statements.json` with your mundane statements:

```json
[
  {"Statement": "I made coffee this morning"},
  {"Statement": "I was late to a meeting"},
  {"Statement": "I replied to an email"},
  {"Statement": "I attended a Zoom call"}
]
```

### Step 3: Deploy CloudFormation Stack

**Option A: AWS Console (Recommended for Windows users)**

1. Go to [CloudFormation Console](https://console.aws.amazon.com/cloudformation/)
2. Click **Create stack** → **With new resources**
3. Choose **Upload a template file**
4. Upload `linkedinese-stack.yaml`
5. Click **Next**
6. Stack name: `linkedinese-generator`
7. Parameters:
   - `DailyRateLimit`: `10` (or your preferred limit)
   - `GuardrailName`: `LinkedIneseGuardrail`
8. Click **Next** → **Next**
9. Check: **I acknowledge that AWS CloudFormation might create IAM resources**
10. Click **Submit**
11. Wait 5-10 minutes for stack creation to complete

**Option B: AWS CLI**

**For Linux/Mac:**
```bash
aws cloudformation create-stack \
  --stack-name linkedinese-generator \
  --template-body file://linkedinese-stack.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --region us-east-1
```

**For Windows Command Prompt:**
```cmd
aws cloudformation create-stack --stack-name linkedinese-generator --template-body file://linkedinese-stack.yaml --capabilities CAPABILITY_NAMED_IAM --region us-east-1
```

**For Windows PowerShell:**
```powershell
aws cloudformation create-stack `
  --stack-name linkedinese-generator `
  --template-body file://linkedinese-stack.yaml `
  --capabilities CAPABILITY_NAMED_IAM `
  --region us-east-1
```

### Step 4: Import Sample Data

**For Linux/Mac:**
```bash
python3 import_statements.py sample-statements.json
```

**For Windows:**
```cmd
python import_statements.py sample-statements.json
```

### Step 5: Create Bedrock Guardrail

CloudFormation doesn't fully support Bedrock Guardrails yet, so this must be done manually:

1. Go to [Bedrock Console](https://console.aws.amazon.com/bedrock/) → **Guardrails**
2. Click **Create guardrail**
3. **Name**: `LinkedIneseGuardrail`
4. **Description**: "Content filtering for LinkedInese Generator"

5. **Content filters** (set all to MEDIUM or HIGH):
   - Hate: HIGH
   - Insults: HIGH
   - Sexual: HIGH
   - Violence: MEDIUM
   - Misconduct: MEDIUM
   - Prompt Attack: MEDIUM (input only)

6. **Denied topics** (Optional, example given below):
   
   **Topic: English Profanity**
   - Definition: "English vulgar language, profanity, and obscenities including creative spellings and leetspeak variations"
   - Examples: `b_a_s_t*rd`, `a$$hole`
   - Action: BLOCK (input and output)

7. **Word filters** (optional, suggested): Enable **Profanity** managed word list

8. **Sensitive information filters** (optional, suggested):
   - Name: ANONYMIZE
   - Email: ANONYMIZE
   - Phone: ANONYMIZE
   - Address: ANONYMIZE

9. Click **Create guardrail**
10. Click **Create version** → Version 1
11. **Copy the Guardrail ID** (looks like: `abc123xyz456`)

### Step 6: Update Lambda with Guardrail ID

**⚠️ IMPORTANT: Replace `YOUR_GUARDRAIL_ID` with the ID from Step 5**

**For Linux/Mac:**
```bash
aws lambda update-function-configuration \
  --function-name LinkedInese-Generator \
  --region us-east-1 \
  --environment "Variables={
    DAILY_LIMIT=10,
    STATEMENTS_TABLE=LinkedInese-MundaneStatements,
    RATE_LIMIT_TABLE=LinkedIneseRateLimit,
    GUARDRAIL_ID=YOUR_GUARDRAIL_ID,
    GUARDRAIL_VERSION=1
  }"
```

**For Windows Command Prompt:**
```cmd
aws lambda update-function-configuration --function-name LinkedInese-Generator --region us-east-1 --environment "Variables={DAILY_LIMIT=10,STATEMENTS_TABLE=LinkedInese-MundaneStatements,RATE_LIMIT_TABLE=LinkedIneseRateLimit,GUARDRAIL_ID=YOUR_GUARDRAIL_ID,GUARDRAIL_VERSION=1}"
```

**For Windows PowerShell:**
```powershell
aws lambda update-function-configuration `
  --function-name LinkedInese-Generator `
  --region us-east-1 `
  --environment '{\"DAILY_LIMIT\":\"10\",\"STATEMENTS_TABLE\":\"LinkedInese-MundaneStatements\",\"RATE_LIMIT_TABLE\":\"LinkedIneseRateLimit\",\"GUARDRAIL_ID\":\"YOUR_GUARDRAIL_ID\",\"GUARDRAIL_VERSION\":\"1\"}'
```

### Step 7: Fix IAM Permissions for Guardrails

The Lambda needs permission to use guardrails across all regions:

1. Go to [IAM Console](https://console.aws.amazon.com/iam/) → **Roles**
2. Search for `LinkedInese-Lambda-Role`
3. Click on the role
4. Find the **BedrockAccess** policy and click **Edit**
5. Replace with (⚠️ **Replace `YOUR_ACCOUNT_ID` with your 12-digit AWS account ID**):

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Action": "bedrock:InvokeModel",
            "Resource": "arn:aws:bedrock:*::foundation-model/amazon.nova-micro-v1:0",
            "Effect": "Allow"
        },
        {
            "Action": "bedrock:ApplyGuardrail",
            "Resource": [
                "arn:aws:bedrock:*:YOUR_ACCOUNT_ID:guardrail/*",
                "arn:aws:bedrock:*:YOUR_ACCOUNT_ID:guardrail-profile/*"
            ],
            "Effect": "Allow"
        }
    ]
}
```

6. Click **Save changes**

### Step 8: Get Your API Endpoint

**Option A: AWS Console**
1. Go to [CloudFormation Console](https://console.aws.amazon.com/cloudformation/)
2. Click on stack `linkedinese-generator`
3. Click **Outputs** tab
4. Copy the **ApiEndpoint** value

**Option B: AWS CLI**

**For Linux/Mac/PowerShell:**
```bash
aws cloudformation describe-stacks \
  --stack-name linkedinese-generator \
  --region us-east-1 \
  --query 'Stacks[0].Outputs[?OutputKey==`ApiEndpoint`].OutputValue' \
  --output text
```

**For Windows Command Prompt:**
```cmd
aws cloudformation describe-stacks --stack-name linkedinese-generator --region us-east-1 --query "Stacks[0].Outputs[?OutputKey=='ApiEndpoint'].OutputValue" --output text
```

### Step 9: Update Frontend

1. Open `frontend/index.html`
2. Find line ~320:
   ```javascript
   const API_URL = 'REPLACE_WITH_YOUR_API_ENDPOINT';
   ```
3. **Replace with your API endpoint from Step 8:**
   ```javascript
   const API_URL = 'https://abc123.execute-api.us-east-1.amazonaws.com/funfact';
   ```
4. Save the file

### Step 10: Deploy Frontend to AWS Amplify

1. Go to [Amplify Console](https://console.aws.amazon.com/amplify/)
2. Click **Create new app** → **Deploy without Git provider**
3. App name: `linkedinese-generator`
4. Environment name: `production`
5. Drag and drop your `frontend/index.html` file
6. Click **Save and deploy**
7. Wait for deployment to complete
8. Copy the Amplify URL (looks like: `https://production.xxxxx.amplifyapp.com`)

### Step 11: Test Your Application

Visit your Amplify URL and try:
- Entering a custom statement: "I made coffee"
- Using a random statement from the database
- Testing the guardrails with inappropriate content (should be blocked)

## 🧪 Testing the API Directly

**For Linux/Mac:**
```bash
curl -X POST "YOUR_API_ENDPOINT" \
  -H "Content-Type: application/json" \
  -d '{"statement": "I made coffee this morning"}'
```

**For Windows PowerShell:**
```powershell
Invoke-RestMethod -Method POST -Uri "YOUR_API_ENDPOINT" `
  -ContentType "application/json" `
  -Body '{"statement": "I made coffee this morning"}' | ConvertTo-Json
```

## 📊 What Gets Created

- **DynamoDB Tables:**
  - `LinkedInese-MundaneStatements` - Stores mundane statements
  - `LinkedIneseRateLimit` - Tracks daily usage with auto-expiry (TTL)

- **Lambda Function:**
  - `LinkedInese-Generator` - Python 3.13 runtime
  - Handles rate limiting, guardrail checks, and AI generation

- **API Gateway:**
  - HTTP API with CORS enabled
  - Route: `POST /funfact`

- **IAM Role:**
  - `LinkedInese-Lambda-Role` - With DynamoDB and Bedrock permissions

## 🔒 Security Features

- **Rate Limiting**: Global limit (default: 10 requests/day)
- **Bedrock Guardrails**: Filters profanity, sexual content, personal attacks
- **CORS**: Configured for secure browser access
- **IAM**: Least-privilege permissions

## 🛠️ Customization

### Change Rate Limit

Update the CloudFormation stack parameter or edit Lambda environment variable:

```bash
aws lambda update-function-configuration \
  --function-name LinkedInese-Generator \
  --environment Variables={DAILY_LIMIT=20,...}
```

### Add More Mundane Statements

Add entries to `sample-statements.json` and re-run the import script.

### Modify AI Prompt

Edit the prompt in `linkedinese-stack.yaml` (Lambda function code section) and update the stack.

## 🗑️ Clean Up

To delete all resources:

**For Linux/Mac:**
```bash
aws cloudformation delete-stack \
  --stack-name linkedinese-generator \
  --region us-east-1
```

**For Windows:**
```cmd
aws cloudformation delete-stack --stack-name linkedinese-generator --region us-east-1
```

Don't forget to:
- Delete the Bedrock Guardrail manually in the console
- Delete the Amplify app in the console

## 💰 Cost Estimate

With default settings (10 requests/day):
- Lambda: ~$0.00 (free tier covers it)
- DynamoDB: ~$0.00 (free tier covers it)
- API Gateway: ~$0.00 (first 1M requests free)
- Bedrock Nova Micro: ~$0.01/day
- Amplify Hosting: ~$0.00 (free tier)

**Total: <$0.50/month**

## 🙏 Credits

- Built with AWS serverless services
- AI generation powered by Amazon Bedrock Nova Micro
- Inspired by the phenomenon of LinkedIn corporate speak

## 📞 Support

If you encounter issues:
1. Check CloudWatch Logs for Lambda errors
2. Verify IAM permissions
3. Ensure Bedrock Guardrail is created and ID is correct

---

**This Readme.md is completely generated by Claude ❤️**
