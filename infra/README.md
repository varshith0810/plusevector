# PulseVector AWS deployment

## Service mapping

| Existing capability | AWS target |
|---|---|
| Emergent universal LLM key / OpenAI | Amazon Bedrock |
| Emergent managed email / Resend proxy | Amazon SES |
| MongoDB runtime | Amazon DocumentDB |
| Motor async driver | PyMongo Async |
| Emergent cron | Amazon EventBridge Scheduler -> Lambda |
| Application secrets | AWS Secrets Manager (inject into runtime) |
| Frontend | Amazon S3 + CloudFront |
| API runtime | ECS/Fargate or App Runner |

## Bedrock

The application uses the Bedrock Runtime Converse API for trend enrichment.
The default model is amazon.nova-micro-v1:0. Give the runtime role permission
to call the selected model, for example bedrock:Converse.

The AWS Region is configurable with AWS_REGION. Mumbai (ap-south-1) is the
default in the example environment.

## DocumentDB

DocumentDB is used because PulseVector already has a document-oriented data
model and its query patterns are MongoDB-compatible. Set:

- DOCDB_URI
- DB_NAME
- DOCDB_CA_FILE

Use the TLS/replica-set connection options supplied by the DocumentDB console,
including retryWrites=false. Keep the cluster in private subnets and allow
the application runtime to reach it.

Download the AWS global CA bundle from the documented truststore endpoint and
set DOCDB_CA_FILE to the local file path.

## SES

Set EMAIL_FROM to a verified SES email address or domain. The application
sends one recipient per SES request.

For a new SES account still in the sandbox, recipient addresses also need to be
verified; request production access before sending to arbitrary subscribers.

## EventBridge Scheduler

In production set ENABLE_INTERNAL_SCHEDULER=false and RUN_BOOTSTRAP=false.

Deploy backend/lambda_scheduler.py as a Lambda function with the same
environment variables and package dependencies.

Create three EventBridge Scheduler schedules targeting that Lambda:

- every 10 minutes with { job: pipeline }
- every day at 09:00 Asia/Kolkata with { job: digest, cadence: daily }
- every Monday at 09:00 Asia/Kolkata with { job: digest, cadence: weekly }

Give the Scheduler execution role lambda:InvokeFunction on that Lambda.
Configure retries and, for production, a dead-letter SQS queue.

## IAM

Keep permissions least-privilege. The runtime role generally needs:

- bedrock:Converse for the selected model
- ses:SendEmail for digest delivery
- CloudWatch Logs permissions for application/Lambda logs

DocumentDB authentication remains database-level; do not commit the URI or
passwords to Git.

## Application runtime

The existing FastAPI service can run in ECS/Fargate, App Runner, or another
long-running container platform. The React/Vite build can be hosted as static
assets in S3 behind CloudFront.

## Local run

For local development, MongoDB is still supported as a compatibility fallback.
Use .env.example and your normal AWS credential chain for Bedrock/SES.