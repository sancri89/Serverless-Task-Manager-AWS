
listTasks
 · PY
import json, os, boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key
 
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])
 
def to_json(value):
    # DynamoDB returns numbers as Decimal, which json.dumps cannot convert
    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)
    raise TypeError(f'Cannot convert {type(value)} to JSON')
 
def lambda_handler(event, context):
    claims = event['requestContext']['authorizer']['jwt']['claims']
    user_id = claims['sub']
 
    response = table.query(
        KeyConditionExpression=Key('userId').eq(user_id)
    )
 
    return {
        'statusCode': 200,
        'headers': {'Content-Type': 'application/json'},
        'body': json.dumps(response.get('Items', []), default=to_json)
    }
 
