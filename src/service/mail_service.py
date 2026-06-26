import boto3
from src.utils.config import settings

ses = boto3.client('ses',
                  aws_access_key_id = settings.AWS_ACCESS_KEY_ID,
                  aws_secret_access_key = settings.AWS_SECRET_ACCESS_KEY,
                  region_name = settings.AWS_DEFAULT_REGION
                  )

def send_email(destination_mail,body,subject):
    response = ses.send_email(
        Destination={
            'ToAddresses': [destination_mail],
        },
        Message={
            'Body': {
                'Text': {
                    'Charset': 'UTF-8',
                    'Data': body,
                },
            },
            'Subject': {
                'Charset': 'UTF-8',
                'Data': subject,
            },
        },
        Source=settings.SOURCE_EMAIL,
    )
    return response