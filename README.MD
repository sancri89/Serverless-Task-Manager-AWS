
# Serverless Task Management Application — AWS

A serverless, authenticated task management app built to practice AWS Solutions Architect concepts: managed identity, API-layer authorization, event-driven decoupling, and least-privilege access control.

## Architecture

```
Users → CloudFront → S3 (static frontend)
Users → Cognito (auth) → API Gateway (JWT authorizer) → Lambda → DynamoDB
                                                            ↓
                                                     SNS → Email notification
```

**Flow:** A user signs up and signs in through Amazon Cognito. The frontend (hosted on S3, served through CloudFront) sends API requests with a Cognito-issued JWT in the Authorization header. API Gateway validates that token *before* invoking Lambda — unauthenticated or expired requests never reach application code. Lambda reads/writes DynamoDB, scoping every query to the authenticated user's own partition, and publishes an SNS notification on task creation.

## Tech stack

- **Amazon Cognito** — user sign-up/sign-in, JWT issuance
- **Amazon API Gateway (HTTP API)** — request routing, JWT authorizer
- **AWS Lambda (Python)** — `createTask` and `listTasks` functions
- **Amazon DynamoDB** — on-demand table, partitioned by user ID
- **Amazon SNS** — decoupled email notification on new task creation
- **Amazon S3 + CloudFront** — static frontend hosting via Origin Access Control
- **AWS IAM** — least-privilege execution role scoped to specific table/topic ARNs

## Key design decisions

- **Lambda never handles passwords. Cognito manages sign-in, and API Gateway validates each token before invoking Lambda.
- **Per-user data isolation via partition key.** Each DynamoDB item is keyed by the user's Cognito `sub`, so one user's tasks are structurally inaccessible to another without any extra access-control logic.
- **Least-privilege IAM.** The Lambda execution role grants only `PutItem`/`GetItem`/`Query`/`DeleteItem` on the specific table ARN and `Publish` on the specific SNS topic ARN — not broad managed policies.
- **Decoupled notifications.** Lambda publishes to SNS without any knowledge of who (or what) is subscribed, which is the core pattern behind loosely-coupled, event-driven architectures.

## Contents

- `createTask.py` / `listTasks.py` — Lambda function code
- `iam-policy.json` — scoped IAM policy for the Lambda execution role
- 'Index.html` — static frontend using Cognito Hosted UI


## What I learned

## Troubleshooting: restoring a broken deployment
The app stopped working, and I traced the failure across four services using the AWS CLI.

| Service | Problem found | Fix |
|---|---|---|
| CloudFront | Distribution was disabled and had no default root object | Enabled it and set the root object to the site's index file |
| S3 | Front-end config was out of date | Uploaded the current config |
| Cognito | OAuth callback URL and grant type did not match the app | Corrected both in the app client |
| Lambda | Environment variables had the wrong names | Renamed them to match the code |

