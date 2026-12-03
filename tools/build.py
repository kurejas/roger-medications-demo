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


# Two builds of the same screen, differing only in the patient-section panel.
PANEL_CSS = {
    # A: dark 2nd level, Figma 2136:186484 (expanded) / 2136:174452 (collapsed)
    'A': """.set{display:flex;height:100%;background:var(--set);border-radius:8px;overflow:hidden}

/* Sub-nav panel A: dark, on the set */
.panel{flex:none;width:168px;height:100%;padding:16px;overflow-y:auto;scrollbar-width:none}
.panel::-webkit-scrollbar{display:none}
.pgroup{display:flex;flex-direction:column;gap:1px}
.pitem{display:flex;align-items:center;gap:3px;height:34px;padding:12px 16px;border-radius:9999px;width:100%;text-align:left;
  color:var(--nav-text);transition:background-color .15s}
.pitem .n{color:var(--nav-icon)}
.pitem:hover{background:var(--nav-hover)}
.pitem.on{background:var(--panel-active)}
.pitem.on .s14{color:#fff;font-weight:500}""",
    # B: white 2nd level, Figma 2136:191538 (expanded) / 2136:187729 (collapsed): active = bg/subtle pill, text/accent, Regular
    'B': """.set{display:flex;height:100%;background:var(--page);border-radius:8px;overflow:hidden}

/* Sub-nav panel B: white, border/default right edge, 0 4 18 shadow */
.panel{flex:none;position:relative;z-index:2;width:148px;height:100%;padding:12px;background:var(--surface);border-right:1px solid var(--border);
  box-shadow:0 4px 18px rgba(34,24,69,.08);overflow-y:auto;scrollbar-width:none}
.panel::-webkit-scrollbar{display:none}
.pgroup{display:flex;flex-direction:column;gap:1px}
.pitem{display:flex;align-items:center;gap:3px;height:34px;padding:12px 16px;border-radius:9999px;width:100%;text-align:left;
  color:var(--t2);transition:background-color .15s}
.pitem .n{color:var(--t1)}
.pitem:hover{background:var(--page)}
.pitem.on,.pitem.on:hover{background:var(--subtle)}
.pitem.on .s14{color:var(--accent)}""",
}

tpl = open(os.path.join(HERE, 'template.html')).read()
fonts = open(os.path.join(HERE, 'fonts.css')).read()
fav = favicon()
for v, css in PANEL_CSS.items():
    out = (tpl.replace('{{FONTS}}', fonts).replace('{{NAV1}}', nav(NAV1)).replace('{{NAV2}}', nav(NAV2))
           .replace('{{PANEL}}', panel()).replace('{{FAVICON}}', fav).replace('{{ROWS}}', rows())
           .replace('{{PANEL_CSS}}', css).replace('{{VARIANT}}', v))
    assert '{{' not in out
    os.makedirs(os.path.join(ROOT, v.lower()), exist_ok=True)
    open(os.path.join(ROOT, v.lower(), 'index.html'), 'w').write(out)
    print(f'{v.lower()}/index.html', len(out), 'bytes')

# Start page: links to A and B (thumbnails from tools/thumbs.cjs)
start = open(os.path.join(HERE, 'start.html')).read().replace('{{FONTS}}', fonts).replace('{{FAVICON}}', fav)
assert '{{' not in start
open(os.path.join(ROOT, 'index.html'), 'w').write(start)
print('index.html', len(start), 'bytes')
