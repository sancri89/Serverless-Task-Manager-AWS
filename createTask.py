# Serveless-Task-Manager-AWS
Serverless AWS task app with Cognito, API Gateway, Lambda, DynamoDB, and SNS

import json, os, time, uuid, boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])
sns = boto3.client('sns')

def lambda_handler(event, context):
    claims = event['requestContext']['authorizer']['jwt']['claims']
    user_id = claims['sub']
    body = json.loads(event.get('body') or '{}')
    title = body.get('title', '').strip()

    if not title:
        return {'statusCode': 400, 'body': json.dumps({'error': 'title is required'})}

    task_id = str(uuid.uuid4())
    item = {
        'userId': user_id,
        'taskId': task_id,
        'title': title,
        'createdAt': int(time.time()),
        'done': False,
    }
    table.put_item(Item=item)

    topic_arn = os.environ.get('TOPIC_ARN')
    if topic_arn:
        sns.publish(
            TopicArn=topic_arn,
            Subject='New task created',
            Message=f"User {claims.get('email', user_id)} created a task: {title}"
        )

    return {
        'statusCode': 201,
        'headers': {'Content-Type': 'application/json'},
        'body': json.dumps(item)
    }
