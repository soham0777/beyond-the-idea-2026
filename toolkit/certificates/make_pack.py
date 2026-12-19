"""Puts everything the sender needs into one file: the certificates, the email and the list of who gets what.
python make_pack.py people.csv pdfs email-header.jpg      -> send_pack.zip

people.csv has no header and four columns:
  row in the responses sheet, name exactly as it is in that sheet, full name on the certificate, feedback given (yes or empty)
Each certificate in pdfs/ is named after its row, for example 12.pdf"""
import csv, json, sys, zipfile
from pathlib import Path

people = []
for row, in_sheet, name, feedback in csv.reader(open(sys.argv[1], encoding="utf-8-sig")):
    people.append(dict(row=int(row), sheetName=in_sheet, name=name, first=name.split()[0], file=f"{int(row)}.pdf", feedback=bool(feedback)))
assert people and len({p["row"] for p in people}) == len(people), "two people have the same row"

with zipfile.ZipFile("send_pack.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("students.json", json.dumps(people, ensure_ascii=False))
    z.write(Path(__file__).with_name("certificate_email.html"), "email.html")
    z.write(sys.argv[3], "email-header.jpg")
    for p in people:
        z.write(Path(sys.argv[2]) / p["file"], p["file"])          # stops here if a certificate is missing
assert Path("send_pack.zip").stat().st_size < 45e6, "too big for Apps Script: split it and list every part in PACKS"
print(len(people), "people packed")
