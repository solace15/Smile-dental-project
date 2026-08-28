# Smile Dental — Django

A single Django application with three deliberately separated experiences: the public Smile Dental website, patient accounts, clinic access, and administration. The interfaces do not present role-selection screens or cross-links.

## Brand
- Product name: **Smile Dental**
- Smile mark: white
- “Smile”: white
- “Dental”: green
- Administrator name: **Paul Kermu**
- No yellow smile mark.

## Separate entry points
- Public website: `http://127.0.0.1:8000/`
- Patient access: `http://127.0.0.1:8000/account/sign-in/`
- Patient account: `http://127.0.0.1:8000/account/`
- Kampala clinic: `http://127.0.0.1:8000/clinic/kampala/`
- Entebbe clinic: `http://127.0.0.1:8000/clinic/entebbe/`
- Jinja clinic: `http://127.0.0.1:8000/clinic/jinja/`
- Mbarara clinic: `http://127.0.0.1:8000/clinic/mbarara/`
- Administration sign-in: `http://127.0.0.1:8000/manage/login/`
- Administration: `http://127.0.0.1:8000/manage/`

## Windows / VS Code
1. Extract the ZIP.
2. Open the extracted folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Run `setup_windows.bat`.
5. Enter your own administrator and clinic passwords when prompted.
6. Run `run_windows.bat`.
7. Open `http://127.0.0.1:8000/`.

## Development credentials
If you press Enter at the password prompts during setup, the development defaults are:
- Administrator: **Paul Kermu** / `SmileAdmin2026!`
- Clinic access: `SmileClinic2026!`
- Demo patient: `mariam.n@sample.ug` / `PatientDemo2026!`

Change development passwords before any real deployment.
