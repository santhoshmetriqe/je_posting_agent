import os
import json
import boto3
from botocore.exceptions import ClientError

def get_secret(secret_name: str = None):
    """Retrieve database credentials from AWS Secrets Manager"""
    secret_name = secret_name or os.getenv('DB_SECRET_NAME')
    region_name = os.getenv('AWS_REGION', 'ap-south-1')
    
    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name,
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
    )
    
    try:
        response = client.get_secret_value(SecretId=secret_name)
        return json.loads(response['SecretString'])
    except ClientError as e:
        raise e