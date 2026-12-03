"""Builds tools/fonts.css: STK Bureau trial OTFs + Material Symbols Rounded static subsets, base64-embedded.
Icons keep their ligatures (write the icon name in the HTML); only the glyphs below are kept."""
import base64, io, os
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer

FONTS = os.path.expanduser('~/Library/Fonts')
HERE = os.path.dirname(__file__)
ICONS = """view_apps group trending_up tune description menu_book inbox home login code patient_list assignment
clinical_notes fax verified task table_chart target account_balance_wallet manage_accounts insert_chart attach_money
shield dock_to_right arrow_forward_ios help call location_on edit keyboard_arrow_down expand_more add delete
cloud_upload close arrow_back_ios_new calendar_today check_box_outline_blank info keyboard_arrow_right
radio_button_checked radio_button_unchecked schedule""".split()

def b64(data): return base64.b64encode(data).decode()

def material(axes):
    f = TTFont(os.path.join(FONTS, 'MaterialSymbolsRounded-VariableFont_FILL,GRAD,opsz,wght.ttf'))
    go = set(f.getGlyphOrder())
    cmap = f.getBestCmap()
    rev = {g: chr(c) for c, g in cmap.items()}
    lig = {}
    for lk in f['GSUB'].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if st.__class__.__name__ != 'LigatureSubst': continue
            for first, ligs in st.ligatures.items():
                for L in ligs:
                    name = ''.join(rev.get(g, '?') for g in [first] + L.Component)
                    lig.setdefault(name, L.LigGlyph)
    res = {i: lig.get(i, i) for i in ICONS}
    print({k: v for k, v in res.items() if k != v})
    letters = [cmap[c] for c in map(ord, 'abcdefghijklmnopqrstuvwxyz_') if c in cmap]
    G = list(res.values())
    keep = letters + [g for i in G for g in (i, i + '.fill') if g in go]
    missing = [i for i in G if i not in go]
    assert not missing, missing
    opts = subset.Options(); opts.layout_closure = False; opts.layout_features = ['*']; opts.notdef_outline = True
    opts.name_IDs = ['*']; opts.glyph_names = True
    s = subset.Subsetter(opts); s.populate(glyphs=keep); s.subset(f)
    st = instancer.instantiateVariableFont(f, axes)
    # drop the unused fill/outline twin left after instancing
    opts2 = subset.Options(); opts2.layout_closure = False; opts2.layout_features = ['*']; opts2.glyph_names = True; opts2.name_IDs=['*']
    s2 = subset.Subsetter(opts2); s2.populate(glyphs=letters + G + ([i + '.fill' for i in G if i + '.fill' in st.getGlyphOrder()] if axes['FILL'] else [])); s2.subset(st)
    out = io.BytesIO(); st.flavor = 'woff2'; st.save(out); return out.getvalue()

css = []
# Figma falls back to Noto Sans (v2 metrics: / 0.372em, & 0.732em) for the characters the STK trial fonts lack.
# / & · % + come from the Noto Sans v2 subset made for roger-main; the two dashes (same widths in every version) from Noto Sans 1.04.
def woff2(font):
    buf = io.BytesIO(); font.flavor = 'woff2'; font.save(buf); return buf.getvalue()
v2 = instancer.instantiateVariableFont(TTFont(os.path.join(HERE, '..', '..', 'roger-main', 'fonts', 'NotoSans-fallback.ttf')), {'wght': 400, 'wdth': 100})
dash = TTFont(os.path.expanduser('~/Library/Application Support/Wondershare Filmora9/Fonts/NotoSans-Regular.ttf'))
o = subset.Options(); o.name_IDs = ['*']; o.notdef_outline = True
ss = subset.Subsetter(o); ss.populate(text='–—'); ss.subset(dash)
for font, rng in [(v2, 'U+0025,U+0026,U+002B,U+002F,U+00B7'), (dash, 'U+2013,U+2014')]:
    data = woff2(font); print('Noto fallback', rng, len(data), 'bytes')
    css.append(f"@font-face{{font-family:'Noto Fallback';font-weight:100 900;font-style:normal;font-display:block;unicode-range:{rng};"
               f"src:url(data:font/woff2;base64,{b64(data)}) format('woff2');}}")
# STK Bureau trial fonts from the project's "fonts - trials" folder (OK for non-production demo builds)
TRIALS = os.path.join(HERE, '..', 'fonts - trials')
for fam, file, w in [('STK Bureau Sans', 'Bureau Sans/otf/STKBureauSans-Regular-Trial.otf', 400),
                     ('STK Bureau Sans', 'Bureau Sans/otf/STKBureauSans-Medium-Trial.otf', 500),
                     ('STK Bureau Serif', 'Bureau Serif/otf/STKBureauSerif-Regular-Trial.otf', 400)]:
    data = open(os.path.join(TRIALS, file), 'rb').read()
    css.append(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;font-display:block;src:url(data:font/otf;base64,{b64(data)}) format('opentype');}}")
for fam, w, axes in [('MSR', 300, {'FILL': 0, 'GRAD': 0, 'opsz': 24, 'wght': 300}),
                     ('MSR', 400, {'FILL': 0, 'GRAD': 0, 'opsz': 24, 'wght': 400}),
                     ('MSR Fill', 300, {'FILL': 1, 'GRAD': 0, 'opsz': 24, 'wght': 300})]:
    data = material(axes)
    print(fam, w, len(data), 'bytes')
    css.append(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;font-display:block;src:url(data:font/woff2;base64,{b64(data)}) format('woff2');}}")
open(os.path.join(HERE, 'fonts.css'), 'w').write('\n'.join(css) + '\n')
print('fonts.css', os.path.getsize(os.path.join(HERE, 'fonts.css')), 'bytes')
