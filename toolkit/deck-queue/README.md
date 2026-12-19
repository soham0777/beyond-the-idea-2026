# The deck queue

20 teams, one laptop, no cable swapping.

1. Make a Google Form with three questions: team leader's name, team name (a dropdown), and a file upload for the deck. Allow PowerPoint and PDF, up to 100 MB.
2. Connect the form to a Google Sheet.
3. Make the slide for the hall screen: `pip install segno pillow`, then `python make_deck_slide.py https://your-form-link "Your event  |  Pitch session"`. Scan it yourself once.
4. Add a new tab to the sheet and paste the formula below into cell A1. Put your own teams in the first line, in stage order.
5. **Send one real answer through the form and check that the tracker shows it.**

```
=LET(
 t, {"Team one";"Team two";"Team three"},
 ts, 'Form responses 1'!A:A, leader, 'Form responses 1'!B:B, tm, 'Form responses 1'!C:C, fl, 'Form responses 1'!D:D,
 c, MAP(t, LAMBDA(n, COUNTIF(tm, n))),
 VSTACK(
  {"#","Team","Status","Team leader","Last upload","Latest deck (click to open)","Uploads"},
  HSTACK(SEQUENCE(ROWS(t)), t,
   MAP(c, LAMBDA(k, IF(k>0, "✅ Received", "❌ Not yet"))),
   MAP(t, LAMBDA(n, XLOOKUP(n, tm, leader, "", 0, -1))),
   MAP(t, LAMBDA(n, IF(COUNTIF(tm, n)=0, "", TEXT(XLOOKUP(n, tm, ts,, 0, -1), "h:mm AM/PM")))),
   MAP(t, LAMBDA(n, XLOOKUP(n, tm, fl, "", 0, -1))),
   c)))
```

**Why whole columns (`A:A`)?** Our first version pointed at `A2:A500`. Google Forms adds a new row for every answer, and that pushed the range to `A3:A501`. So the tracker skipped the first real deck. Whole columns cannot move.

Open every deck on the main laptop before the first team walks on. Keep them all on a pen drive too, in case the internet goes.
