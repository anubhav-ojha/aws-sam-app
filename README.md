# AWS SAM Application

This project is an AWS Serverless Application Model (SAM) application that utilizes AWS Lambda, S3, API Gateway, and Step Functions. Below are the details of the project structure and how to set it up.

## Project Structure

```
aws-sam-app
├── src
│   ├── lambda_functions
│   │   ├── jsonToexcel
│   │   │   └── app.py
│   │   └── function2
│   │       └── app.py
│   └── step_functions
│       └── state_machine.asl.json
├── events
│   └── event.json
├── template.yaml
├── README.md
└── requirements.txt
```

## Setup Instructions

1. **Install AWS SAM CLI**: Follow the instructions on the [AWS SAM CLI installation guide](https://docs.aws.amazon.com/serverless-application-model/latest/userguide/install-sam-cli.html).

2. **Clone the Repository**: Clone this repository to your local machine.

3. **Install Dependencies**: Navigate to the project directory and install the required Python dependencies listed in `requirements.txt`:
   ```
   pip install -r requirements.txt
   ```

4. **Build the Application**: Use the SAM CLI to build the application:
   ```
   sam build
   ```

5. **Test Locally**: You can test the Lambda functions locally using the sample event data provided in `events/event.json`:
   ```
   sam local invoke jsonToexcel --event events/event.json
   sam local invoke Function2 --event events/event.json
   ```

6. **Deploy the Application**: To deploy the application to AWS, use the following command:
   ```
   sam deploy --guided
   ```

## Usage Examples

- **jsonToexcel**: This Lambda function processes incoming events. You can invoke it with the sample event data provided.
- **Function2**: Similar to jsonToexcel, this function also processes events and can be tested in the same manner.
- **Step Functions**: The state machine defined in `src/step_functions/state_machine.asl.json` orchestrates the workflow between the Lambda functions.

## Additional Information

For more details on AWS SAM and serverless applications, refer to the [AWS SAM documentation](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/what-is-sam.html).