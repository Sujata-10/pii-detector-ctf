# PII Detector & Redactor Script
import re, csv, json, sys

def mask_phone(phone):
    return phone[:2] + "XXXXXX" + phone[-2:]

def mask_aadhar(aadhar):
    return aadhar[:4] + " XXXX XXXX " + aadhar[-4:]

def mask_passport(passport):
    return passport[0] + "XXXXXXX"

def mask_email(email):
    parts = email.split("@")
    return parts[0][:2] + "XXX@" + parts[1] if len(parts)>1 else email

def detect_and_redact(record):
    pii_found = False
    data = json.loads(record['Data_json'])
    
    if 'phone' in data and re.fullmatch(r"\d{10}", str(data['phone'])):
        pii_found = True
        data['phone'] = mask_phone(data['phone'])
        
    if 'aadhar' in data and re.fullmatch(r"\d{12}", str(data['aadhar'])):
        pii_found = True
        data['aadhar'] = mask_aadhar(data['aadhar'])
        
    if 'passport' in data and re.fullmatch(r"[A-Z]\d{7}", str(data['passport'])):
        pii_found = True
        data['passport'] = mask_passport(data['passport'])
        
    if 'email' in data and '@' in str(data['email']):
        pii_found = True
        data['email'] = mask_email(data['email'])
        
    return json.dumps(data), pii_found

def main():
    infile = sys.argv[1]
    outfile = "redacted_output_candidate_full_name.csv"
    
    with open(infile, newline='', encoding='utf-8') as csvfile,          open(outfile, 'w', newline='', encoding='utf-8') as outcsv:
        
        reader = csv.DictReader(csvfile)
        fieldnames = ['record_id','redacted_data_json','is_pii']
        writer = csv.DictWriter(outcsv, fieldnames=fieldnames)
        writer.writeheader()
        
        for row in reader:
            redacted_json, pii_flag = detect_and_redact(row)
            writer.writerow({
                'record_id': row['record_id'],
                'redacted_data_json': redacted_json,
                'is_pii': pii_flag
            })

if __name__ == "__main__":
    main()
