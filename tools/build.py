"""Builds ../index.html from template.html + fonts.css (run build_fonts.py first if fonts.css is missing)."""
import html, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

NAV1 = [('Overview', 'view_apps'), ('Users', 'group'), ('Usage', 'trending_up'), ('Customizations', 'tune'),
        ('Forms', 'description'), ('Resources', 'menu_book')]
NAV2 = [('Hotbox', 'inbox'), ('Dashboards', 'home'), ('Intake', 'login'), ('Medical Coding', 'code'),
        ('Patients', 'patient_list'), ('Orders', 'assignment'), ('OASIS', 'clinical_notes'), ('Fax Inbox', 'fax'),
        ('NOA', 'verified'), ('CAHPS', 'table_chart'), ('Worksheet Goals', 'target'), ('Payroll', 'account_balance_wallet'),
        ('User Manager', 'manage_accounts'), ('Reports', 'insert_chart'), ('Billing', 'attach_money'), ('Admin', 'shield')]
PANEL = [('Tasks', '3'), ('Documents', '11'), ('Medications', '6'), ('Allergies', ''), ('Wounds', ''), ('Vitals', ''),
         ('Goals', ''), ('Insurance', ''), ('Auths', ''), ('Events', ''), ('Patient Info', ''), ('Admission', '')]
ACTIVE_NAV, ACTIVE_PANEL = 'Patients', 'Medications'

# name, dose, schedule, class, letter tag, start, discontinue (None = add button)
ROWS = [
    ('Tylenol 325 mg tablet', '2 tablets', 'Every 6 hours as needed for pain', 'Analgesic or antipyretic, non-opioid', 'N', '10/10/2026', '10/10/2026'),
    ('Lisinopril 10 mg tablet', '1 tablet by mouth', 'Once daily', 'ACE inhibitor, blood pressure', 'L', '-', None),
    ('Cyanocobalamin (vit B-12) 1,000 mcg tablet', '1 tablet', 'In the morning', 'Vitamins – B-12, cyanocobalamin and derivatives', 'C', '10/10/2026', None),
    ('Metformin 500 mg tablet', '1 tablet by mouth', 'Twice daily with meals', 'Antidiabetic, biguanide', 'L', '10/10/2026', None),
    ('Atorvastatin 20 mg tablet', '1 tablet by mouth', 'Once daily at bedtime', 'Lipid-lowering agent, statin', 'N', '-', None),
]
LETTER = {'N': 'green', 'C': 'violet', 'L': 'grey'}
e = html.escape


def nav(items):
    out = []
    for label, icon in items:
        on = label == ACTIVE_NAV
        cur = ' aria-current="page"' if on else ''
        out.append(f'<a href="#" class="item{" on" if on else ""}" title="{e(label)}"{cur}>'
                   f'<span class="ib ib-20x10"><span class="i">{icon}</span></span><span class="s14">{e(label)}</span></a>')
    return ''.join(out)


def panel():
    out = []
    for label, count in PANEL:
        on = label == ACTIVE_PANEL
        n = f'<span class="s14 n">{count}</span>' if count else ''
        out.append(f'<button class="pitem{" on" if on else ""}" data-name="{e(label)}"{" aria-current" if on else ""}>'
                   f'<span class="s14">{e(label)}</span>{n}</button>')
    return ''.join(out)


def date_cell(v):
    if v is None:
        return '<button class="ibtn b28 ghost" aria-label="Add date"><span class="i">add</span></button>'
    cls = 'c3' if v == '-' else 'c1'
    return f'<span class="cell"><span class="s14 {cls}">{e(v)}</span></span>'


def rows():
    out = []
    for name, dose, sched, klass, letter, start, disc in ROWS:
        out.append(
            '<div class="tr" role="row">'
            f'<div class="c c-med"><div class="med"><span class="s14 c1">{e(name)}</span>'
            f'<span class="sub"><span class="s13 c2">{e(dose)}</span><span class="s13 c3">·</span><span class="s13 c2">{e(sched)}</span></span>'
            f'<span class="s13 c2">{e(klass)}</span></div></div>'
            f'<div class="c c-status"><span class="tag green"><span class="dot"></span><span class="s13">Active</span></span>'
            f'<span class="lt {LETTER[letter]}"><span class="s12">{letter}</span></span></div>'
            f'<div class="c c-date">{date_cell(start)}</div>'
            f'<div class="c c-date">{date_cell(disc)}</div>'
            '<div class="c c-admin"><span class="cell"><span class="ib ib-10x10"><span class="i r i16 c2">add</span></span>'
            '<span class="s14 c1">Add administration record</span></span></div>'
            '<div class="c c-act"><button class="ibtn b28 ghost" aria-label="Edit"><span class="i">edit</span></button>'
            '<button class="ibtn b28 ghost" aria-label="Delete"><span class="i">delete</span></button></div>'
            '</div>')
    return '\n'.join(out)


import base64, urllib.parse
def favicon():
    # Figma 2136:190801 "Favicon": vector first (sharp at any size), then 32 / 512 transparent PNGs
    svg = open(os.path.join(HERE, 'favicon.svg')).read().strip()
    png = lambda n: base64.b64encode(open(os.path.join(HERE, f'favicon-{n}.png'), 'rb').read()).decode()
    return (f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,{urllib.parse.quote(svg)}">\n'
            f'<link rel="icon" type="image/png" sizes="32x32" href="data:image/png;base64,{png(32)}">\n'
            f'<link rel="icon" type="image/png" sizes="512x512" href="data:image/png;base64,{png(512)}">\n'
            f'<link rel="apple-touch-icon" href="data:image/png;base64,{png(512)}">')


tpl = open(os.path.join(HERE, 'template.html')).read()
fonts = open(os.path.join(HERE, 'fonts.css')).read()
out = (tpl.replace('{{FONTS}}', fonts).replace('{{NAV1}}', nav(NAV1)).replace('{{NAV2}}', nav(NAV2))
       .replace('{{PANEL}}', panel()).replace('{{FAVICON}}', favicon()).replace('{{ROWS}}', rows()))
assert '{{' not in out
open(os.path.join(ROOT, 'index.html'), 'w').write(out)
print('index.html', len(out), 'bytes')
