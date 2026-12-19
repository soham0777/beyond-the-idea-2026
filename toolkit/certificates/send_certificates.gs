// Sends each student their own certificate from the Google account that runs it.
// Needs send_pack.zip (from make_pack.py) in this account's Google Drive. Adds one column, "Certificate sent", to the responses sheet.
const PACKS = ['send_pack.zip']; // more than one is fine if the file gets too big to upload
const SHEET = 'Form responses 1';
const MARK = 'Certificate sent';
const ONLY_WITH_FEEDBACK = false; // true = only students who filled in the feedback form
const SENDER = 'Beyond the Idea Workshop, Sanjivani University';
const SUBJECT = '{{FirstName}}, you went Beyond the Idea. Your certificate is here';

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Certificates')
    .addItem('1. Send a test to me', 'sendTest')
    .addItem('2. Send certificates to students', 'sendAll')
    .addToUi();
}

const tidy = s => String(s).trim().replace(/\s+/g, ' ');
const safe = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function load() {
  const pack = {};
  PACKS.forEach(name => {
    const found = DriveApp.getFilesByName(name);
    if (!found.hasNext()) throw new Error(name + ' is not in this Google Drive.');
    const file = found.next();
    if (found.hasNext()) throw new Error('There are two files named ' + name + '. Keep only the newest one.');
    Utilities.unzip(file.getBlob().setContentType('application/zip')).forEach(b => { pack[b.getName()] = b; });
  });

  const sheet = SpreadsheetApp.getActive().getSheetByName(SHEET);
  const rows = sheet.getDataRange().getValues();
  const col = start => {
    const i = rows[0].findIndex(h => String(h).startsWith(start));
    if (i < 0) throw new Error('Column not found: ' + start);
    return i;
  };
  const nameCol = col('1. Full Name'), mailCol = col('2. Personal Email'), teamCol = col('11. Team Name');
  let markCol = rows[0].indexOf(MARK);
  if (markCol < 0) markCol = rows[0].length;

  const people = JSON.parse(pack['students.json'].getDataAsString('UTF-8')).filter(p => p.feedback || !ONLY_WITH_FEEDBACK).map(p => {
    const r = rows[p.row - 1] || [];
    // Stops everything if rows were sorted or deleted, so nobody gets another person's certificate.
    if (tidy(r[nameCol]) !== tidy(p.sheetName)) throw new Error('Row ' + p.row + ' no longer matches the certificate list. Nothing was sent.');
    if (!pack[p.file]) throw new Error('Certificate missing for row ' + p.row + '. Nothing was sent.');
    return { ...p, email: tidy(r[mailCol]), team: tidy(r[teamCol]), mark: String(r[markCol] || '') };
  });
  return { pack, sheet, markCol, people };
}

function mail(to, p, pack) {
  const v = { FirstName: p.first, Name: p.name, Team: p.team };
  const fill = (t, f) => t.replace(/{{(\w+)}}/g, (_, k) => f(v[k]));
  const plain = 'Hi {{FirstName}},\n\nEveryone has ideas. You went beyond yours.\n\nYour certificate of participation for "Beyond the Idea: Turning Innovation into a Viable Business" is attached as a PDF.\n\nWe can\'t wait to see what {{Team}} builds next.\n\nIs your name spelled wrong? Just reply with the correct spelling.\n\nWarm regards,\nOrganising Team, Beyond the Idea\nSanjivani University, Kopargaon';
  MailApp.sendEmail(to, fill(SUBJECT, String), fill(plain, String), {
    name: SENDER,
    htmlBody: fill(pack['email.html'].getDataAsString('UTF-8'), safe),
    inlineImages: { att0: pack['email-header.jpg'].copyBlob().setContentType('image/jpeg') },
    attachments: [pack[p.file].copyBlob().setContentType('application/pdf').setName('Certificate - ' + p.name + '.pdf')],
  });
}

function sendTest() {
  const { pack, people } = load();
  const me = Session.getActiveUser().getEmail();
  mail(me, people[0], pack);
  SpreadsheetApp.getUi().alert('Test sent only to ' + me + '. Students got nothing.');
}

function sendAll() {
  const ui = SpreadsheetApp.getUi();
  const lock = LockService.getDocumentLock();
  if (!lock.tryLock(1000)) return ui.alert('Sending is already running.');
  const { pack, sheet, markCol, people } = load();
  const todo = people.filter(p => !p.mark || p.mark.startsWith('FAILED'));
  const left = MailApp.getRemainingDailyQuota();
  if (!todo.length) return ui.alert('Everyone on the list already has their certificate.');
  if (todo.length > left) return ui.alert('Gmail allows only ' + left + ' more emails today, but ' + todo.length + ' are waiting. Try again tomorrow. Nothing was sent.');
  if (ui.alert('Send ' + todo.length + ' certificates now?', 'Each student gets their own email. This cannot be undone.', ui.ButtonSet.YES_NO) !== ui.Button.YES) return;

  sheet.getRange(1, markCol + 1).setValue(MARK);
  let failed = 0;
  todo.forEach(p => {
    const cell = sheet.getRange(p.row, markCol + 1);
    try {
      mail(p.email, p, pack);
      cell.setValue(new Date());
    } catch (e) {
      failed++;
      cell.setValue('FAILED: ' + e.message);
    }
    SpreadsheetApp.flush(); // saved after every email, so running it again never repeats a student
  });
  ui.alert((todo.length - failed) + ' sent, ' + failed + ' failed.' + (failed ? ' Run it again to retry only the failed ones.' : ''));
}
