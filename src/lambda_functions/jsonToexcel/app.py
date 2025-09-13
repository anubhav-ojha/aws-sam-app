import os
import json
import io
import uuid
from datetime import datetime
import boto3
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

s3 = boto3.client("s3")

# Configure these via Lambda environment variables or hardcode
DEST_BUCKET = os.environ.get("DEST_BUCKET")            # if None, will use source bucket in event (if provided)
DEST_FOLDER = os.environ.get("DEST_FOLDER", "excel/")  # folder (prefix) inside bucket to put generated files
FILENAME_PREFIX = os.environ.get("FILENAME_PREFIX", "exported_data_")

def _normalize_value(v):
    """Convert None-ish to 'NA' (per your earlier requirements) and ensure primitive types."""
    if v is None:
        return "NA"
    # For nested dict/list, convert to JSON string
    if isinstance(v, (dict, list)):
        try:
            return json.dumps(v, ensure_ascii=False)
        except Exception:
            return str(v)
    return v

def json_list_to_xlsx_bytes(data_list, columns=None, max_col_width=50):
    """
    Convert list of dicts to an XLSX in-memory and return bytes.
    - data_list: list of dict-like items
    - columns: optional explicit column order (list). If None, derive union of keys in insertion order.
    """
    if not isinstance(data_list, list):
        raise ValueError("data_list must be a list")

    # Derive columns if not provided
    if not columns:
        seen = []
        for row in data_list:
            if not isinstance(row, dict):
                continue
            for k in row.keys():
                if k not in seen:
                    seen.append(k)
        columns = seen

    wb = Workbook(write_only=False)
    ws = wb.active
    ws.title = "Export"

    # write header
    ws.append(columns)

    # write rows
    for row in data_list:
        row_values = []
        for c in columns:
            v = row.get(c) if isinstance(row, dict) else None
            row_values.append(_normalize_value(v))
        ws.append(row_values)

    # Optional: auto-adjust simple column widths (basic)
    for i, col in enumerate(columns, start=1):
        maxlen = len(str(col))
        for cell in ws[get_column_letter(i)]:
            try:
                l = len(str(cell.value)) if cell.value is not None else 0
            except Exception:
                l = 0
            if l > maxlen:
                maxlen = l
        width = min(maxlen + 2, max_col_width)
        ws.column_dimensions[get_column_letter(i)].width = width

    # Save to bytes
    bio = io.BytesIO()
    wb.save(bio)
    bio.seek(0)
    return bio

def lambda_handler(event, context):
    """
    Expects event: { "data": [ {..}, {..} , ... ], optionally "source_bucket": "bucket-name" }
    Returns: dict with S3 key and bucket
    """
    # fetch data list
    data_list = event.get("data")
    if data_list is None:
        # support event where body is JSON string (API gateway)
        if isinstance(event.get("body"), str):
            try:
                bodyobj = json.loads(event["body"])
                data_list = bodyobj.get("data")
            except Exception:
                data_list = None

    if not data_list:
        return {
            "statusCode": 400,
            "body": json.dumps({"message": "No 'data' array found in event payload"})
        }

    # Optionally allow event to pass target bucket
    source_bucket = event.get("source_bucket")
    bucket = DEST_BUCKET or source_bucket
    if not bucket:
        return {
            "statusCode": 400,
            "body": json.dumps({"message": "No destination bucket configured. Set DEST_BUCKET env var or include 'source_bucket' in event."})
        }

    # Optional: if event contains explicit columns order
    columns = event.get("columns")  # list or None

    # Generate filename with timestamp + uuid
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    unique = uuid.uuid4().hex[:8]
    filename = f"{FILENAME_PREFIX}{ts}_{unique}.xlsx"

    # S3 key (folder + filename)
    dest_prefix = DEST_FOLDER.strip("/")
    if dest_prefix:
        s3_key = f"{dest_prefix}/{filename}"
    else:
        s3_key = filename

    try:
        # convert to xlsx bytes
        xlsx_bio = json_list_to_xlsx_bytes(data_list, columns=columns)

        # upload to s3
        s3.upload_fileobj(
            Fileobj=xlsx_bio,
            Bucket=bucket,
            Key=s3_key,
            ExtraArgs={"ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}
        )

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Excel created and uploaded",
                "bucket": bucket,
                "key": s3_key
            })
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"message": "Failed to create/upload Excel", "error": str(e)})
        }
