from datetime import datetime

def clean_record(record):

    record_id = (record.get("id") or "").strip()

    if not record_id:
        raise ValueError("Record Must Contain a Valid ID")

    cleaned_record = {
        "id": record["id"].strip(),
        "name": record["name"].strip()
    }

    if "date" in record:
        cleaned_record["date"] = datetime.strptime(
            record["date"].strip(), "%d-%m-%Y"
        ).strftime("%Y-%m-%d")
    
    return cleaned_record