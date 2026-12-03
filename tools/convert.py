"""Figma REST node JSON -> HTML fragments (auto layout as flex, the rest absolute).
Adapted from first-look-flow/v1/tools/convert.py for the Roger demo: STK fonts use the demo's
fallback stacks, Material Symbols use the embedded static MSR subsets (weight picks the face).
Usage: python3 convert.py forms-nodes.json ID[,ID...] > forms-frags.json"""
import json, html, sys

D = json.load(open(sys.argv[1]))
IDX = {}


def index(n, p=None):
    IDX[n['id']] = (n, p)
    for c in n.get('children', []):
        index(c, n)


for v in D['nodes'].values():
    index(v['document'])

R = lambda v: ('%.2f' % v).rstrip('0').rstrip('.')
VECT = {'VECTOR', 'BOOLEAN_OPERATION', 'ELLIPSE', 'LINE', 'STAR', 'REGULAR_POLYGON'}
IMGEXT = {}


def col(c, o=1.0):
    a = c.get('a', 1) * o
    r, g, b = (round(c[k] * 255) for k in 'rgb')
    return '#%02X%02X%02X' % (r, g, b) if a >= 0.999 else 'rgba(%d,%d,%d,%s)' % (r, g, b, R(a))


def vis(ps):
    return [p for p in (ps or []) if p.get('visible', True)]


def comp(fills):
    """Composite stacked SOLID fills (bottom first) into one colour."""
    sol = [p for p in vis(fills) if p['type'] == 'SOLID']
    if not sol:
        return None
    r = g = b = a = 0.0
    for p in sol:
        pa = p['color'].get('a', 1) * p.get('opacity', 1)
        na = pa + a * (1 - pa)
        if na <= 0:
            continue
        r = (p['color']['r'] * pa + r * a * (1 - pa)) / na
        g = (p['color']['g'] * pa + g * a * (1 - pa)) / na
        b = (p['color']['b'] * pa + b * a * (1 - pa)) / na
        a = na
    return col({'r': r, 'g': g, 'b': b, 'a': a})


FILL1 = set()


def bg(n):
    out = []
    for p in reversed(vis(n.get('fills'))):
        o = p.get('opacity', 1)
        t = p['type']
        if t == 'SOLID':
            out.append('linear-gradient(%s,%s)' % (col(p['color'], o), col(p['color'], o)))
        elif t == 'IMAGE':
            mode = {'FILL': 'cover', 'FIT': 'contain', 'CROP': 'cover', 'TILE': 'auto'}.get(p.get('scaleMode'), 'cover')
            out.append('url(img/%s) center/%s no-repeat' % (IMGEXT.get(p['imageRef'], p['imageRef']), mode))
        elif t.startswith('GRADIENT'):
            st = ','.join('%s %s%%' % (col(s['color'], o), R(s['position'] * 100)) for s in p['gradientStops'])
            h = p.get('gradientHandlePositions')
            if t == 'GRADIENT_LINEAR' and h:
                import math
                dx, dy = h[1]['x'] - h[0]['x'], h[1]['y'] - h[0]['y']
                ang = math.degrees(math.atan2(dy * n['size']['y'], dx * n['size']['x'])) + 90
                out.append('linear-gradient(%sdeg,%s)' % (R(ang), st))
            else:
                out.append('radial-gradient(%s)' % st)
    return out


def shadows(n):
    sh = []
    strokes = vis(n.get('strokes'))
    w = n.get('strokeWeight', 0)
    dashed = bool(n.get('strokeDashes'))
    css = []
    if strokes and strokes[0]['type'] == 'SOLID' and not dashed:
        c = comp(strokes) if all(x['type'] == 'SOLID' for x in strokes) else col(strokes[0]['color'], strokes[0].get('opacity', 1))
        isw = n.get('individualStrokeWeights')
        if isw:
            for side, k in (('top', 'top'), ('right', 'right'), ('bottom', 'bottom'), ('left', 'left')):
                if isw.get(k):
                    css.append('border-%s:%spx solid %s' % (side, R(isw[k]), c))
            css.append('box-sizing:border-box')
        elif w:
            al = n.get('strokeAlign', 'INSIDE')
            if al == 'INSIDE':
                sh.append('inset 0 0 0 %spx %s' % (R(w), c))
            elif al == 'OUTSIDE':
                sh.append('0 0 0 %spx %s' % (R(w), c))
            else:
                sh.append('inset 0 0 0 %spx %s' % (R(w / 2), c))
                sh.append('0 0 0 %spx %s' % (R(w / 2), c))
    elif strokes and strokes[0]['type'] == 'SOLID' and dashed:
        c = comp(strokes) if all(x['type'] == 'SOLID' for x in strokes) else col(strokes[0]['color'], strokes[0].get('opacity', 1))
        css.append('border:%spx dashed %s;box-sizing:border-box' % (R(w), c))
    for e in n.get('effects', []):
        if not e.get('visible', True):
            continue
        if e['type'] in ('DROP_SHADOW', 'INNER_SHADOW'):
            sh.append('%s%spx %spx %spx %spx %s' % ('inset ' if e['type'] == 'INNER_SHADOW' else '', R(e['offset']['x']), R(e['offset']['y']), R(e['radius']), R(e.get('spread', 0)), col(e['color'])))
        elif e['type'] == 'LAYER_BLUR':
            css.append('filter:blur(%spx)' % R(e['radius'] / 2))
        elif e['type'] == 'BACKGROUND_BLUR':
            css.append('backdrop-filter:blur(%spx);-webkit-backdrop-filter:blur(%spx)' % (R(e['radius'] / 2), R(e['radius'] / 2)))
    if sh:
        css.append('box-shadow:' + ','.join(sh))
    return css


FAM = {'STK Bureau Sans': 'var(--sans)', 'STK Bureau Serif': 'var(--serif)', 'Material Symbols Rounded': "'MSR'"}


def tstyle(st, base=None):
    s = []
    f = st.get('fontFamily')
    if f and (not base or f != base.get('fontFamily')):
        s.append('font-family:%s' % FAM.get(f, "'%s'" % f))
    if st.get('fontWeight') and (not base or st['fontWeight'] != base.get('fontWeight')):
        s.append('font-weight:%d' % st['fontWeight'])
    if st.get('fontSize') and (not base or st['fontSize'] != base.get('fontSize')):
        s.append('font-size:%spx' % R(st['fontSize']))
    if st.get('italic'):
        s.append('font-style:italic')
    if st.get('textDecoration') == 'UNDERLINE':
        s.append('text-decoration:underline')
    if st.get('textCase') == 'UPPER':
        s.append('text-transform:uppercase')
    if st.get('fontVariantPosition') == 'SUPER':
        s.append('font-size:0.55em;vertical-align:0.62em;line-height:0')
    return s


def text(n, s):
    st = n['style']
    s += tstyle(st)
    s.append('line-height:%spx' % R(st.get('lineHeightPx', st['fontSize'] * 1.2)))
    if st.get('leadingTrim') == 'CAP_HEIGHT':
        s.append('text-box:trim-both cap alphabetic')
    if st.get('letterSpacing'):
        s.append('letter-spacing:%spx' % R(st['letterSpacing']))
    if st.get('fontFamily') == 'Material Symbols Rounded':
        s.append("font-feature-settings:'liga';overflow:hidden;user-select:none")
    # drop shadows on text (e.g. the white play icon over photos)
    tsh = ['%spx %spx %spx %s' % (R(e['offset']['x']), R(e['offset']['y']), R(e['radius']), col(e['color'])) for e in n.get('effects', []) if e.get('visible', True) and e['type'] == 'DROP_SHADOW']
    if tsh:
        s.append('text-shadow:' + ','.join(tsh))
    base_col = comp(n.get('fills'))
    if base_col:
        s.append('color:' + base_col)
    ta = st.get('textAlignHorizontal', 'LEFT')
    if ta != 'LEFT':
        s.append('text-align:' + {'CENTER': 'center', 'RIGHT': 'right', 'JUSTIFIED': 'justify'}[ta])
    if st.get('textTruncation') == 'ENDING':
        ml = st.get('maxLines') or 1
        if ml > 1:  # Figma "truncate after N lines": keep the N lines, ellipsis on the last
            s.append('display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:%d;overflow:clip;overflow-clip-margin:6px' % ml)
        else:
            # clip, but let descenders (y, g, p) show below the cap-trimmed box
            s.append('overflow:clip;overflow-clip-margin:6px;text-overflow:ellipsis;white-space:nowrap')
    va = st.get('textAlignVertical', 'TOP')
    chars = n['characters']
    ov = n.get('characterStyleOverrides') or []
    tab = n.get('styleOverrideTable') or {}
    runs, cur, buf = [], None, ''
    for i, ch in enumerate(chars):
        k = ov[i] if i < len(ov) else 0
        k = str(k)
        if k != cur and buf:
            runs.append((cur, buf))
            buf = ''
        cur = k
        buf += ch
    if buf:
        runs.append((cur, buf))
    # paragraphs: Figma's paragraphSpacing goes between them (a plain <br> would lose it)
    psp = st.get('paragraphSpacing') or 0
    paras = [[]]
    for k, t in runs:
        o = tab.get(k) if k not in ('0', 'None') else None
        ss = []
        if o:
            ss = tstyle(o, st)
            c = comp(o.get('fills')) if o.get('fills') else None
            if c and c != base_col:
                ss.append('color:' + c)
        for j, piece in enumerate(t.split('\n')):
            if j:
                paras.append([])
            if piece:
                e = html.escape(piece)
                paras[-1].append('<span style="%s">%s</span>' % (';'.join(ss), e) if ss else e)
    if len(paras) == 1:
        inner = ''.join(paras[0])
    elif psp:
        inner = ''.join('<span style="display:block%s">%s</span>' % (';margin-top:%spx' % R(psp) if i else '', ''.join(p) or '&#8203;') for i, p in enumerate(paras))
    else:
        inner = '<br>'.join(''.join(p) for p in paras)
    if va != 'TOP' and n.get('style', {}).get('textAutoResize') in (None, 'NONE'):
        s.append('display:flex;flex-direction:column;justify-content:' + {'CENTER': 'center', 'BOTTOM': 'flex-end'}[va])
        inner = '<span>%s</span>' % inner
    return '<div data-id="%s" class="t" style="%s">%s</div>' % (n['id'], ';'.join(s), inner)


def vector(n, s):
    b = n['absoluteBoundingBox']
    w, h = b['width'], b['height']
    if n['type'] == 'ELLIPSE' and not n.get('fillGeometry') and not n.get('strokeGeometry'):
        # REST dump without geometry=paths: a circle is exact as a rounded box (fill + inside stroke)
        st = ['width:%spx;height:%spx;border-radius:50%%;box-sizing:border-box' % (R(w), R(h))]
        f = [p for p in vis(n.get('fills')) if p['type'] == 'SOLID']
        if f:
            st.append('background:' + col(f[-1]['color'], f[-1].get('opacity', 1)))
        k = [p for p in vis(n.get('strokes')) if p['type'] == 'SOLID']
        if k and n.get('strokeWeight'):
            st.append('box-shadow:inset 0 0 0 %spx %s' % (R(n['strokeWeight']), col(k[-1]['color'], k[-1].get('opacity', 1))))
        return '<div data-id="%s" style="%s;%s"></div>' % (n['id'], ';'.join(s), ';'.join(st))
    paths = ''
    for p in vis(n.get('fills')):
        if p['type'] != 'SOLID':
            continue
        for g in n.get('fillGeometry', []):
            paths += '<path d="%s" fill="%s" fill-rule="%s"/>' % (g['path'], col(p['color'], p.get('opacity', 1)), 'evenodd' if g.get('windingRule') == 'EVENODD' else 'nonzero')
    # Figma's REST stroke geometry for INSIDE strokes is the full centred stroke; clip it to the shape
    clip = ''
    if n.get('strokeAlign') == 'INSIDE' and n['type'] == 'ELLIPSE':
        clip = 'c' + n['id'].replace(':', '_').replace(';', '_')
        paths += '<defs><clipPath id="%s"><ellipse cx="%s" cy="%s" rx="%s" ry="%s"/></clipPath></defs>' % (clip, R(w / 2), R(h / 2), R(w / 2), R(h / 2))
    for p in vis(n.get('strokes')):
        if p['type'] != 'SOLID':
            continue
        for g in n.get('strokeGeometry', []):
            paths += '<path d="%s" fill="%s" fill-rule="%s"%s/>' % (g['path'], col(p['color'], p.get('opacity', 1)), 'evenodd' if g.get('windingRule') == 'EVENODD' else 'nonzero', ' clip-path="url(#%s)"' % clip if clip else '')
    return '<svg data-id="%s" style="%s;overflow:visible" width="%s" height="%s" viewBox="0 0 %s %s">%s</svg>' % (n['id'], ';'.join(s), R(w), R(h), R(max(w, .01)), R(max(h, .01)), paths)


def conv(n, parent=None, origin=None):
    if not n.get('visible', True):
        return ''
    b = n['absoluteBoundingBox']
    s = []
    gridkid = parent is not None and parent.get('layoutMode') == 'GRID' and n.get('layoutPositioning') != 'ABSOLUTE'
    flexkid = parent is not None and parent.get('layoutMode') in ('HORIZONTAL', 'VERTICAL') and n.get('layoutPositioning') != 'ABSOLUTE'
    is_t = n['type'] == 'TEXT'
    tar = n.get('style', {}).get('textAutoResize') if is_t else None
    if gridkid:
        s.append('grid-row:%d / span %d;grid-column:%d / span %d;min-width:0' % (n.get('gridRowAnchorIndex', 0) + 1, n.get('gridRowSpan', 1), n.get('gridColumnAnchorIndex', 0) + 1, n.get('gridColumnSpan', 1)))
        if n.get('layoutSizingHorizontal') != 'FILL': s.append('width:%spx' % R(b['width']))
        if n.get('layoutSizingVertical') not in ('FILL', 'HUG'): s.append('height:%spx' % R(b['height']))
    elif parent is not None and not flexkid:
        s.append('position:absolute;left:%spx;top:%spx' % (R(b['x'] - origin[0]), R(b['y'] - origin[1])))
    H, V = n.get('layoutSizingHorizontal'), n.get('layoutSizingVertical')
    if gridkid:
        pass
    elif flexkid:
        prim = parent['layoutMode'] == 'HORIZONTAL'
        if H == 'FILL' and prim and parent.get('layoutWrap') == 'WRAP':
            s.append('flex:1 0 %spx;min-width:0' % R(b['width']))
        elif H == 'FILL':
            s.append('flex:1 1 0;min-width:0' if prim else 'align-self:stretch')
        elif H == 'HUG':
            s.append('flex-shrink:0')
            if is_t:
                s.append('white-space:nowrap')
        else:
            s.append('width:%spx;flex-shrink:0' % R(b['width']))
        if V == 'FILL':
            s.append('flex:1 1 0;min-height:0' if not prim else 'align-self:stretch')
        elif V == 'HUG':
            pass
        else:
            s.append('height:%spx' % R(b['height']))
    else:
        if is_t:
            if tar == 'WIDTH_AND_HEIGHT':
                s.append('white-space:nowrap')
            elif tar == 'HEIGHT':
                s.append('width:%spx' % R(b['width']))
            else:
                s.append('width:%spx;height:%spx' % (R(b['width']), R(b['height'])))
        elif not (n.get('layoutMode') in ('HORIZONTAL', 'VERTICAL') and parent is not None and (H == 'HUG' or V == 'HUG')):
            s.append('width:%spx;height:%spx' % (R(b['width']), R(b['height'])))
        else:
            if H != 'HUG':
                s.append('width:%spx' % R(b['width']))
            if V != 'HUG':
                s.append('height:%spx' % R(b['height']))
    for k, css in (('minWidth', 'min-width'), ('maxWidth', 'max-width'), ('minHeight', 'min-height'), ('maxHeight', 'max-height')):
        if n.get(k):
            s.append('%s:%spx' % (css, R(n[k])))
    if n.get('opacity', 1) < 0.999:
        s.append('opacity:%s' % R(n['opacity']))
    if is_t:
        return text(n, s)
    if n['type'] in VECT:
        return vector(n, s)
    lm = n.get('layoutMode')
    if lm == 'GRID':
        s.append('display:grid;grid-template-columns:%s;grid-auto-rows:auto;row-gap:%spx;column-gap:%spx;box-sizing:border-box' % (n.get('gridColumnsSizing', 'repeat(%d,minmax(0,1fr))' % n.get('gridColumnCount', 1)), R(n.get('gridRowGap', 0)), R(n.get('gridColumnGap', 0))))
        pads = [n.get(k, 0) for k in ('paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft')]
        if any(pads):
            s.append('padding:' + ' '.join(R(x) + 'px' for x in pads))
    if lm in ('HORIZONTAL', 'VERTICAL'):
        s.append('display:flex;flex-direction:%s' % ('row' if lm == 'HORIZONTAL' else 'column'))
        if n.get('layoutWrap') == 'WRAP':
            s.append('flex-wrap:wrap;row-gap:%spx;column-gap:%spx' % (R(n.get('counterAxisSpacing', 0)), R(n.get('itemSpacing', 0))))
        elif n.get('itemSpacing', 0) < 0:
            # CSS gap can't be negative: overlap the kids with a negative margin instead (avatar stacks)
            s.append('--ng%s:%spx' % ('x' if lm == 'HORIZONTAL' else 'y', R(n['itemSpacing'])))
        elif n.get('itemSpacing') and n.get('primaryAxisAlignItems') != 'SPACE_BETWEEN':
            s.append('gap:%spx' % R(n['itemSpacing']))
        pa = {'CENTER': 'center', 'MAX': 'flex-end', 'SPACE_BETWEEN': 'space-between'}.get(n.get('primaryAxisAlignItems'))
        if pa:
            s.append('justify-content:' + pa)
        s.append('align-items:' + {'CENTER': 'center', 'MAX': 'flex-end', 'BASELINE': 'baseline'}.get(n.get('counterAxisAlignItems'), 'flex-start'))
        pads = [n.get(k, 0) for k in ('paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft')]
        if any(pads):
            s.append('padding:' + ' '.join(R(x) + 'px' for x in pads))
        s.append('box-sizing:border-box')
    if parent is None or not flexkid or n['type'] != 'GROUP':
        if 'position:absolute' not in ';'.join(s):
            s.append('position:relative')
    if n['type'] != 'GROUP':
        bgs = bg(n)
        if bgs:
            s.append('background:' + ','.join(bgs))
        s += shadows(n)
        if n.get('rectangleCornerRadii'):
            s.append('border-radius:' + ' '.join(R(x) + 'px' for x in n['rectangleCornerRadii']))
        elif n.get('cornerRadius'):
            s.append('border-radius:%spx' % R(n['cornerRadius']))
        if n.get('clipsContent'):
            s.append('overflow:hidden')
    kids = ''.join(conv(c, n, (b['x'], b['y'])) for c in n.get('children', []))
    return '<div data-id="%s" style="%s">%s</div>' % (n['id'], ';'.join(s), kids)


out = {i: conv(IDX[i][0]) for i in sys.argv[2].split(',')}
json.dump(out, sys.stdout)
