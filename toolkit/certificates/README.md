# Certificates in one go

This sent 74 certificates on 18 December 2026, and none failed.

You need a Google Sheet with the attendance answers, and one finished PDF for each person, named after their row in the sheet (`12.pdf`). Make the PDFs in Canva, Word or any tool you like.

1. Write `people.csv`: row, name exactly as in the sheet, full name for the certificate, and `yes` if they gave feedback.
2. Change the words in `certificate_email.html` and make a 600 px wide `email-header.jpg`.
3. `python make_pack.py people.csv pdfs email-header.jpg` makes `send_pack.zip`. Upload it to your Google Drive.
4. In the sheet, open Extensions, then Apps Script. Paste `send_certificates.gs`, and copy the scopes from `appsscript.json` into the project's manifest. Reload the sheet.
5. Choose **Certificates, 1. Send a test to me**. Open the email on your phone and read the name out loud.
6. Choose **Certificates, 2. Send certificates to students**.

What it does for you:

- It stops before the first email if a row was moved, so nobody gets another person's certificate.
- It writes the time next to each person after sending. Run it again and only the failed ones are tried.
- It checks Gmail's daily limit first.

`node test_sender.js` runs the real sender with 76 made-up students and a pretend Gmail. Nothing is sent. Run it after every change.

The column names in the script are from our form: `1. Full Name`, `2. Personal Email`, `11. Team Name`. Change them to yours. Our certificate artwork is not here, so that nobody can print a false one.
