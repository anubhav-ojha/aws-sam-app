def lambda_handler(event, context):
    # Process the incoming event
    return {
        'statusCode': 200,
        'body': 'Function 2 executed successfully!'
    }