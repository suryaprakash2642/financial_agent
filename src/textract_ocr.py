import boto3
import time

textract = boto3.client("textract")

def start_job(bucket, key):
    res = textract.start_document_analysis(
        DocumentLocation={"S3Object": {"Bucket": bucket, "Name": key}},
        FeatureTypes=["TABLES", "FORMS"]
    )
    return res["JobId"]

def fetch_results(job_id):
    blocks = []
    token = None

    while True:
        args = {"JobId": job_id}
        if token:
            args["NextToken"] = token

        res = textract.get_document_analysis(**args)
        blocks.extend(res["Blocks"])

        token = res.get("NextToken")
        if not token:
            break

    return blocks
