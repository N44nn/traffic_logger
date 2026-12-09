# Smart Traffic Violation Logger

A Flask web app for recording traffic violations (challans). It has two sides: **officers** record, search, edit and close violations, and **citizens** sign in to see and pay the challans on their own vehicles. Every challan gets a QR code that opens a public status page on a phone.

## Features

**Officer side**
- Record a violation: vehicle number, type (8 types such as No Helmet or Overspeeding), location, date and fine
- Search and filter the violation history by vehicle, violation type, status and date range, with totals of unpaid fines
- Edit or delete a challan, or mark it as paid
- QR code on each challan that links to its public status page

**Citizen side**
- Sign up with the vehicle numbers you own
- See only the challans for your own vehicles, unpaid first, with the total due
- Pay a challan (simulated payment: no real money moves)
- Public "See Status" page: look up a challan with its number and the matching vehicle number

**Under the hood**
- Role-based access: officer-only and citizen-only pages, enforced on the server
- Passwords stored as salted hashes (Werkzeug)
- Vehicle numbers normalised (for example `tn 09 ab 1234` becomes `TN09AB1234`)
- Automated tests for access control and the main workflows

## Run it

**Windows (VS Code terminal)**

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python app.py

**macOS / Linux**

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python app.py

The browser opens automatically. Sample data is loaded on the first run.

## Demo logins
    Officer  (Officer tab) :  officer / police123
    Citizen  (Citizen tab) :  ravi / ravi123      (vehicles TN09AB1234, TN22EF9090)
    Citizen  (Citizen tab) :  meena / meena123    (vehicle TN10CD5678)

Citizens can also create their own account from the Citizen tab ("Create a citizen account").

## Reset the sample data
Stop the server, delete the `instance` folder, and run `python app.py` again.

## Scanning the QR from a phone
Phone and PC must be on the same Wi-Fi. The QR automatically uses your PC's network address.
If it does not open, allow Python through the firewall when Windows asks.

## Tests

```bash
pip install pytest
python -m pytest
```

The tests use a temporary in-memory database, so they never touch your data. They check that pages need a login, officers can create challans, citizens cannot open officer pages, citizens only see and pay their own vehicles' challans, and the public status lookup needs the right vehicle number.

## Limitations

- Anyone can sign up as a citizen and claim any vehicle number; a real system would verify ownership (for example against vehicle registration records).
- The public status page is reached by challan number, so the numbers are guessable. It shows the vehicle number and violation but no owner details; a real system would still use random IDs.
- Payments are simulated.
- SQLite with demo accounts: fine for a local demo, not for deployment.

## Tech stack

Python · Flask · Flask-SQLAlchemy (SQLite) · Flask-Login · qrcode · Bootstrap 5
