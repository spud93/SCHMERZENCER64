"""SCHMERZENCER64 builder: 64 full step modules, 8 pages of 8, one page visible at a time.
Reads the original .amxd (never modified) and writes a new one.  usage: build_schmerzencer64.py SRC OUT
"""
import sys, json, copy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amxd, maxblob

VERSION = '1.1.0'                      # single source of truth: in the file name, the device description and the git tag v<VERSION>
_args = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = _args[0]
OUT = _args[1] if len(_args) > 1 else f'SCHMERZENCER64_v{VERSION}.amxd'     # Live shows the file name as the device title
STEP_FILE = 'SCHMERZENCER64_step.maxpat'
STEPS, PER = 64, 8
PAGES = STEPS // PER

def load(f): return json.loads(f['data'].rstrip(b'\x00').decode('utf8'))
def dump(obj, nul):
    s = json.dumps(obj, indent='\t', ensure_ascii=False).replace('\n', '\r\n') + '\r\n'
    return s.encode('utf8') + (b'\x00' if nul else b'')
def fnam(name):
    b = name.encode() + b'\x00'
    return b + b'\x00' * (-len(b) % 4)
def page_of(n): return (n - 1) // PER + 1
def slot_of(n): return (n - 1) % PER + 1

dev = amxd.unpack(SRC)
main, bf = load(dev['files'][0]), load(dev['files'][1])

# ============================================================ step module (shared by all 64 steps)
mod = copy.deepcopy(bf)
PARAM_CHILD = {}                  # child id -> (longname, shortname); includes the hidden Visu1 note-name labels
SHORT = {'Direction': 'Direction', 'Move_Range': 'Move Range', 'Random_Notes': 'Random Notes'}
for x in mod['patcher']['boxes']:
    b = x['box']; v = b.get('saved_attribute_attributes', {}).get('valueof', {}); name = v.get('parameter_longname', '')
    if b.get('parameter_enable') == 1:     # Visu1 must stay parameters: their note-name display is a parameter unit style
        PARAM_CHILD[b['id']] = (name, 'Visu1' if name.startswith('Visu1') else SHORT.get(name, 'Note'))
assert len(PARAM_CHILD) == 17, PARAM_CHILD

# ============================================================ main patcher
mp = main['patcher']
byid = {x['box']['id']: x['box'] for x in mp['boxes']}
nxt = [max(int(i.split('-')[1]) for i in byid) + 1]
def newid():
    i = f'obj-{nxt[0]}'; nxt[0] += 1; return i
front = []                                     # new boxes go to the FRONT: the dark panels are last in the list
placed = {}                                    # template id -> clones that must stack directly behind it
def add(box, after=None):
    (placed.setdefault(after, []) if after else front).append({'box': box}); return box['id']
def line(s, so, d, di): mp['lines'].append({'patchline': {'source': [s, so], 'destination': [d, di]}})
def newobj(text, x, y, ins=1, outs=1, w=80.0):
    return add(dict(id=newid(), maxclass='newobj', text=text, numinlets=ins, numoutlets=outs,
                    outlettype=[''] * outs, patching_rect=[x, y, w, 22.0]))
def msg(text, x, y):
    return add(dict(id=newid(), maxclass='message', text=text, numinlets=2, numoutlets=1, outlettype=[''],
                    patching_rect=[x, y, 120.0, 22.0]))

COUNTER, SWING, OBJ82, TB_I, STARS60 = 'obj-18', 'obj-2', 'obj-82', 'obj-69', 'obj-26'
MOD_SLOT = {1: 'obj-143', 2: 'obj-20', 3: 'obj-21', 4: 'obj-34', 5: 'obj-22', 6: 'obj-23', 7: 'obj-24', 8: 'obj-25'}
REP_SLOT = {1: 'obj-76', 2: 'obj-44', 3: 'obj-45', 4: 'obj-49', 5: 'obj-52', 6: 'obj-54', 7: 'obj-57', 8: 'obj-59'}
PLUS_SLOT = {1: 'obj-11', 2: 'obj-14', 3: 'obj-17', 4: 'obj-42', 5: 'obj-40', 6: 'obj-39', 7: 'obj-81', 8: 'obj-79'}
P_SLOT = {1: 'obj-41', 2: 'obj-43', 3: 'obj-47', 4: 'obj-50', 5: 'obj-53', 6: 'obj-56', 7: 'obj-58', 8: 'obj-60'}
for s, i in MOD_SLOT.items(): assert byid[i]['args'] == [s] and byid[i]['name'] == 'BF_SEQ.maxpat'
for s, i in REP_SLOT.items(): assert byid[i]['varname'].startswith('Repeat')

# p N bodies must be identical apart from the step number in one message box
def pbody(box):
    c = copy.deepcopy(box['patcher'])
    for x in c['boxes']:
        if x['box']['id'] == 'obj-14': assert x['box']['text'] == box['text'].split()[1]; x['box']['text'] = '#'
    return json.dumps(c, sort_keys=True)
assert len({pbody(byid[i]) for i in P_SLOT.values()}) == 1, 'p N subpatchers differ by more than the step number'

mp['parameters'].setdefault('parameter_overrides', {})
pm, po = mp['parameters'], mp['parameters']['parameter_overrides']
def set_param(key, longname, short):
    pm[key] = [longname, short, 0]
    po.setdefault(key, {})['parameter_longname'] = longname

PAGE_OBJS = {k: [] for k in range(1, PAGES + 1)}       # varnames to show/hide per page

def name_module_params(mid, n):
    for cid, (longname, short) in PARAM_CHILD.items():
        set_param(f'{mid}::{cid}', f'S{n:02d}_{longname}', short)

for s, i in MOD_SLOT.items():
    byid[i]['name'] = STEP_FILE; byid[i]['varname'] = f'step_{s}'
    name_module_params(i, s); PAGE_OBJS[1].append(f'step_{s}')
    PAGE_OBJS[1].append(byid[REP_SLOT[s]]['varname'])

# ---- steps 9..64: module + repeat numbox + `+ 1` + `p N`
for n in range(PER + 1, STEPS + 1):
    s, pg = slot_of(n), page_of(n)
    col, row = (n - 9) % 14, (n - 9) // 14
    m = copy.deepcopy(byid[MOD_SLOT[s]]); m['id'] = newid(); m['args'] = [n]; m['varname'] = f'step_{n}'; m['hidden'] = 1
    m['patching_rect'] = [1400.0 + col * 70, 40.0 + row * 160, 59.0, 141.0]
    add(m, MOD_SLOT[s]); name_module_params(m['id'], n)
    line(COUNTER, 0, m['id'], 0); line(m['id'], 0, TB_I, 0)

    r = copy.deepcopy(byid[REP_SLOT[s]]); r['id'] = newid(); r['varname'] = f'Repeat_{n}'; r['hidden'] = 1
    v = r['saved_attribute_attributes']['valueof']; v['parameter_longname'] = f'Repeat_{n}'
    r['patching_rect'] = [1400.0 + col * 70, 1100.0 + row * 40, 49.0, 16.0]
    add(r, REP_SLOT[s]); pm[r['id']] = [f'Repeat_{n}', v.get('parameter_shortname', 'Repeat'), 0]
    pl = newobj('+ 1', 1400.0 + col * 70, 1140.0 + row * 80, 2, 1, 30.0)
    p = copy.deepcopy(byid[P_SLOT[8]]); p['id'] = newid(); p['text'] = f'p {n}'
    for x in p['patcher']['boxes']:
        if x['box']['id'] == 'obj-14': x['box']['text'] = str(n)
    p['patching_rect'] = [1400.0 + col * 70, 1170.0 + row * 80, 40.0, 20.0]
    add(p)
    line(r['id'], 0, pl, 0); line(pl, 0, p['id'], 0)
    line(COUNTER, 0, p['id'], 2); line(SWING, 0, p['id'], 1)
    line(p['id'], 0, COUNTER, 2); line(p['id'], 0, OBJ82, 1)
    PAGE_OBJS[pg] += [f'step_{n}', f'Repeat_{n}']

# ---- gate grids and velocity sliders: one of each per page
grid1, vel1 = byid['obj-7'], byid['obj-72']
pseq = [x['box'] for x in vel1['patcher']['boxes'] if x['box']['id'] == 'obj-21'][0]['patcher']
sel8 = [x['box'] for x in pseq['boxes'] if x['box']['id'] == 'obj-18'][0]
assert sel8['text'] == 'sel 1 2 3 4 5 6 7 8' and sel8['numoutlets'] == 9
pseq['boxes'].append({'box': dict(id='obj-30', maxclass='message', text='0 0 0 0 0 0 0 0', numinlets=2, numoutlets=1,
                                  outlettype=[''], patching_rect=[400.0, 250.0, 120.0, 22.0])})
pseq['lines'] += [{'patchline': {'source': ['obj-18', 8], 'destination': ['obj-30', 0]}},
                  {'patchline': {'source': ['obj-30', 0], 'destination': ['obj-20', 0]}}]      # no match -> all-off list
assert grid1['varname'] == 'Gate' and vel1['maxclass'] == 'bpatcher'
vel1['varname'] = 'vel_1'; PAGE_OBJS[1] += ['Gate', 'vel_1']
set_param('obj-72::obj-65', 'Velocity_1', 'multislider')
grids, vels = {1: 'obj-7'}, {1: 'obj-72'}
for k in range(2, PAGES + 1):
    g = copy.deepcopy(grid1); g['id'] = newid(); g['varname'] = f'Gate_{k}'; g['hidden'] = 1
    g['saved_attribute_attributes']['valueof'].update(parameter_longname=f'Gate_{k}', parameter_shortname=f'Gate_{k}')
    g['patching_rect'] = [85.0, 640.0 + k * 30, 482.0, 22.0]
    grids[k] = add(g, 'obj-7'); pm[g['id']] = [f'Gate_{k}', f'Gate_{k}', 0]
    v = copy.deepcopy(vel1); v['id'] = newid(); v['varname'] = f'vel_{k}'; v['hidden'] = 1
    v['patching_rect'] = [240.0, 900.0 + k * 140, 120.0, 102.0]
    vels[k] = add(v, 'obj-72'); set_param(f'{v["id"]}::obj-65', f'Velocity_{k}', 'multislider')
    PAGE_OBJS[k] += [f'Gate_{k}', f'vel_{k}']
    line(grids[k], 0, STARS60, 0); line(vels[k], 0, STARS60, 1)
    line('obj-32', 0, vels[k], 0); line('obj-9', 0, vels[k], 0)     # velocity view on/off reaches every page

# ---- route the step counter to the right page's gate / velocity
mp['lines'] = [l for l in mp['lines'] if (l['patchline']['source'][0], l['patchline']['destination'][0]) not in
               {(COUNTER, 'obj-7'), (COUNTER, 'obj-72')}]
fan = newobj('t i i i', 640.0, 200.0, 1, 3, 60.0)
pexp = newobj('expr (($i1 - 1) / 8) + 1', 640.0, 230.0, 1, 1, 150.0)
wrap_g = newobj('expr (($i1 - 1) % 8) + 1', 800.0, 230.0, 1, 1, 150.0)
wrap_v = newobj('expr (($i1 - 1) % 8) + 1', 960.0, 230.0, 1, 1, 150.0)
gate_g = newobj(f'gate {PAGES} 1', 800.0, 270.0, 2, PAGES, 90.0)
gate_v = newobj(f'gate {PAGES} 1', 960.0, 270.0, 2, PAGES, 90.0)
line(COUNTER, 0, fan, 0)
line(fan, 2, pexp, 0); line(pexp, 0, gate_g, 0); line(pexp, 0, gate_v, 0)     # page first (right outlet fires first)
line(fan, 1, wrap_g, 0); line(wrap_g, 0, gate_g, 1)                            # then gate, as in the original
line(fan, 0, wrap_v, 0); line(wrap_v, 0, gate_v, 1)                            # then velocity
for k in range(1, PAGES + 1):
    line(gate_g, k - 1, grids[k], 0); line(gate_v, k - 1, vels[k], 1)

# ---- page selector + now-playing readout (replaces the credit text, same corner, in front of the panels)
credit = byid['obj-67']
mp['boxes'] = [x for x in mp['boxes'] if x['box']['id'] != 'obj-67']
lab = copy.deepcopy(credit); lab.update(id=newid(), text='Page :', presentation_rect=[10.19, 0.0, 52.6, 18.0],
                                       patching_rect=[640.0, 330.0, 60.0, 20.0]); [lab.pop(k, None) for k in ('textjustification', 'linecount', 'presentation_linecount')]
add(lab)
pg = copy.deepcopy(byid['obj-35']); pg.update(id=newid(), varname='Page_Select', patching_rect=[700.0, 330.0, 44.0, 15.0],
                                              presentation_rect=[69.27, 1.5, 44.0, 15.0])
pg['saved_attribute_attributes']['valueof'].update(parameter_initial=[1.0], parameter_mmax=float(PAGES),
                                                  parameter_longname='Page', parameter_shortname='Page')
add(pg); pm[pg['id']] = ['Page', 'Page', 0]
play = copy.deepcopy(lab); play.update(id=newid(), text='Play :', presentation_rect=[10.19, 14.0, 44.0, 18.0],
                                       patching_rect=[640.0, 420.0, 60.0, 20.0], ignoreclick=1)
add(play)
def play_box(name, x, w, mmax):         # display-only, hidden from Live (invisible=2), same widget as the Page box
    t = copy.deepcopy(byid['obj-35'])
    v = t['saved_attribute_attributes']['valueof']
    v.update(parameter_longname=name, parameter_shortname=name, parameter_mmax=float(mmax), parameter_invisible=2)
    for k in ('parameter_initial', 'parameter_initial_enable'): v.pop(k, None)
    t.update(id=newid(), varname=name, ignoreclick=1, lcdbgcolor=[0.0, 0.0, 0.0, 0.0], patching_rect=[640.0 + x, 450.0, w, 15.0],
             presentation_rect=[x, 16.0, w, 15.0])
    add(t); pm[t['id']] = [name, name, 0]
    return t['id']
play_page = play_box('Play_Page', 52.0, 26.0, PAGES)
play_step = play_box('Play_Step', 81.27, 32.0, STEPS)     # right edge 113.27 = the Page box's right edge
hl = copy.deepcopy(byid['obj-63']); hl.update(id=newid(), varname='Follow_fill', border=0, rounded=4.0, presentation_rect=[13.0, 16.5, 100.0, 13.0],
                                             patching_rect=[640.0, 500.0, 100.0, 20.0])
add(hl)                                               # fill is the panel colour while Follow is off, cyan while on
rp = newobj('expr (($i1 - 1) / 8) + 1', 640.0, 390.0, 1, 1, 150.0)
line(COUNTER, 0, play_step, 0); line(COUNTER, 0, rp, 0); line(rp, 0, play_page, 0)

# when the playing page changes, un-light the old page's last step: `set 0` displays step 0 and never outputs
chg = newobj('change', 640.0, 300.0, 1, 3, 50.0)
clr = msg('set 0', 700.0, 300.0)
line(pexp, 0, chg, 0); line(chg, 0, clr, 0)
for k in range(1, PAGES + 1): line(clr, 0, grids[k], 0)
clr_v = msg('0', 760.0, 300.0)                       # step 0 matches no step: velocity overlay goes dark, nothing is output
line(chg, 0, clr_v, 0)
for k in range(1, PAGES + 1): line(clr_v, 0, vels[k], 1)

# ---- page change: hide everything, then show the chosen page
tp = newobj('thispatcher', 900.0, 420.0, 1, 2, 70.0)
hide_all = msg(', '.join(f'script hide {v}' for k in PAGE_OBJS for v in PAGE_OBJS[k]), 700.0, 360.0)
shows = [msg(', '.join(f'script show {v}' for v in PAGE_OBJS[k]), 700.0 + k * 20, 450.0 + k * 24) for k in range(1, PAGES + 1)]
tf = newobj('t i b', 700.0, 330.0, 1, 2, 40.0)
sel = newobj('sel ' + ' '.join(str(k) for k in range(1, PAGES + 1)), 760.0, 400.0, 1, PAGES + 1, 120.0)
line(pg['id'], 0, tf, 0); line(tf, 1, hide_all, 0); line(hide_all, 0, tp, 0); line(tf, 0, sel, 0)
for k in range(1, PAGES + 1): line(sel, k - 1, shows[k - 1], 0); line(shows[k - 1], 0, tp, 0)
dl = newobj('deferlow', 800.0, 300.0, 1, 1, 60.0)
line('obj-139', 0, dl, 0); line(dl, 0, pg['id'], 0)                             # re-apply the page once the device is loaded

merged = []
for x in mp['boxes']:
    merged.append(x); merged += placed.pop(x['box']['id'], [])
assert not placed, placed.keys()
mp['boxes'] = front + merged
byid = {x['box']['id']: x['box'] for x in mp['boxes']}

# ---- make room for a big back / forward button on each side of the sequencer
SHIFT = 26.0
for x in mp['boxes']:
    bx = x['box']
    if bx.get('presentation') and 'presentation_rect' in bx:
        r = bx['presentation_rect']
        if r[0] >= 600: r[0] += 2 * SHIFT          # user-scale panel (only visible in the wide view)
        elif r[0] >= 128: r[0] += SHIFT            # everything in the sequencer area
for bid, w in (('obj-135', '625'), ('obj-3', '840')):
    assert byid[bid]['text'] == w; byid[bid]['text'] = str(int(w) + 2 * int(SHIFT))      # device widths (normal / wide view)

nav = []
def nadd(box): nav.append({'box': box}); return box['id']
def nobj(text, x, y, ins=1, outs=1):
    return nadd(dict(id=newid(), maxclass='newobj', text=text, numinlets=ins, numoutlets=outs, outlettype=[''] * outs,
                     patching_rect=[x, y, 80.0, 22.0]))
def navbtn(label, x, active):
    t = copy.deepcopy(byid['obj-65'])               # the square Velocity toggle's look, minus the Live parameter
    for k in ('varname', 'saved_attribute_attributes'): t.pop(k, None)
    t.update(id=newid(), text=label, texton=label, parameter_enable=0, fontsize=26.0, active=active, mode=1,
             presentation_rect=[x, 0.0, 24.0, 168.0], patching_rect=[1100.0 + x, 700.0, 40.0, 25.0])
    return nadd(t)
back, fwd = navbtn('<', 129.0, 0), navbtn('>', 649.0, 1)
for btn, op, active_expr, y in ((back, '- 1', 'expr $i1 > 1', 760.0), (fwd, '+ 1', 'expr $i1 < 8', 860.0)):
    reg = nobj('f', 1160.0, y, 2, 1); step = nobj(op, 1200.0, y, 2, 1)
    clip = nobj(f'clip 1 {PAGES}', 1250.0, y, 3, 1); ex = nobj(active_expr, 1100.0, y + 30); pre = nobj('prepend active', 1200.0, y + 30)
    gt = nobj('> 0', 1100.0, y, 2, 1); sl = nobj('sel 1', 1130.0, y, 2, 2)
    rst = nadd(dict(id=newid(), maxclass='message', text='set 0', numinlets=2, numoutlets=1, outlettype=[''],
                    patching_rect=[1100.0, y - 30, 50.0, 22.0]))
    line(btn, 0, gt, 0); line(gt, 0, sl, 0)               # toggle click -> 1; ignore the 0s
    line(sl, 0, reg, 0); line(sl, 0, rst, 0); line(rst, 0, btn, 0)   # step the page, then flip the toggle back off (no output)
    line(reg, 0, step, 0); line(step, 0, clip, 0); line(clip, 0, pg['id'], 0)
    line(pg['id'], 0, reg, 1)                                   # the register holds the current page
    line(pg['id'], 0, ex, 0); line(ex, 0, pre, 0); line(pre, 0, btn, 0)     # grey out at the first / last page
# ---- Follow: click the Play row to make the Page box follow the playing page; state is a saved Live parameter
ub = nadd(dict(id=newid(), maxclass='ubutton', numinlets=1, numoutlets=4, outlettype=['bang', 'bang', '', 'int'], toggle=1,
               hltcolor=[0.0, 0.0, 0.0, 0.0], presentation=1,
               presentation_rect=[7.0, 14.0, 104.0, 18.0], patching_rect=[1400.0, 700.0, 110.0, 18.0]))
fol = copy.deepcopy(byid['obj-65'])                  # known-good live.text toggle JSON, kept OUT of the presentation as the state holder
for k in ('presentation', 'presentation_rect'): fol.pop(k, None)
fol.update(id=newid(), varname='Follow', text='', texton='', patching_rect=[1400.0, 740.0, 60.0, 20.0])
fv = fol['saved_attribute_attributes']['valueof']; fv.update(parameter_longname='Follow', parameter_shortname='Follow')
fol_id = nadd(fol); pm[fol_id] = ['Follow', 'Follow', 0]
def nmsg(text, x, y):
    return nadd(dict(id=newid(), maxclass='message', text=text, numinlets=2, numoutlets=1, outlettype=[''], patching_rect=[x, y, 40.0, 22.0]))
m_on, m_off = nmsg('1', 1400.0, 780.0), nmsg('0', 1450.0, 780.0)
chg_f, set_f = nobj('change', 1400.0, 810.0), nobj('prepend set', 1500.0, 810.0)
line(ub, 1, m_on, 0); line(ub, 0, m_off, 0)          # toggle on -> 2nd outlet bang, toggle off -> left outlet bang
line(m_on, 0, chg_f, 0); line(m_off, 0, chg_f, 0); line(chg_f, 0, fol_id, 0)
line(fol_id, 0, set_f, 0); line(set_f, 0, ub, 0)     # keep the highlight in step with the saved state (change() stops any echo)
gate_f = nobj('gate 1 0', 1400.0, 880.0, 2, 1); reg_p = nobj('i 1', 1500.0, 850.0, 2, 1)
tt = nobj('t i i', 1400.0, 840.0, 1, 2); sel_f = nobj('sel 1', 1500.0, 820.0, 1, 2)
line(fol_id, 0, tt, 0); line(tt, 1, gate_f, 0)       # right outlet first: open/close the gate ...
line(tt, 0, sel_f, 0); line(sel_f, 0, reg_p, 0)      # ... then, if turned on, jump straight to the page playing now
line(pexp, 0, reg_p, 1); line(reg_p, 0, gate_f, 1)   # remember the playing page
line(chg, 0, gate_f, 1); line(gate_f, 0, pg['id'], 0)   # whenever the playing page changes, pass it to the Page box while following
gt2, sel2 = nobj('> 0', 1600.0, 760.0, 2, 1), nobj('sel 0 1', 1640.0, 760.0, 1, 3)
line(fol_id, 0, gt2, 0); line(gt2, 0, sel2, 0)
CY, DK = '0.231 0.761 0.863 1.', '0.082 0.082 0.082 1.'
for out, bg, fg in ((0, DK, CY), (1, CY, DK)):            # off: dark fill / cyan text   on: cyan fill / dark text
    for k, (text, dst) in enumerate(((f'bgcolor {bg}', hl['id']), (f'textcolor {fg}', play['id']),
                                     (f'lcdcolor {fg}', play_page), (f'lcdcolor {fg}', play_step))):
        mid = nmsg(text, 1600.0 + out * 180, 800.0 + k * 30)
        line(sel2, out, mid, 0); line(mid, 0, dst, 0)
mp['boxes'] = nav + mp['boxes']
byid = {x['box']['id']: x['box'] for x in mp['boxes']}

# counter range and Step_Number max
byid[COUNTER]['text'] = f'counter 1 {STEPS}'
byid['obj-35']['saved_attribute_attributes']['valueof']['parameter_mmax'] = float(STEPS)
mp['dependency_cache'] = [dict(name=STEP_FILE, bootpath='~/Documents/Max 8', type='JSON', implicit=1)]
# shown in Live's Info View for the device
mp['description'] = f'SCHMERZENCER64 {VERSION}: a 64-step, 8-page version of Pr8ba by Maxime Dangles.'
mp['digest'] = f'SCHMERZENCER64 {VERSION}: 64-step paged sequencer'

# ============================================================ lint
def lint(p, where):
    errs, ids = [], {}
    for x in p['boxes']:
        b = x['box']
        if b['id'] in ids: errs.append(f'{where}: duplicate id {b["id"]}')
        ids[b['id']] = b
    for l in p['lines']:
        pl = l['patchline']; (s, so), (d, di) = pl['source'], pl['destination']
        if s not in ids or d not in ids: errs.append(f'{where}: dangling line {s}->{d}'); continue
        if so >= ids[s]['numoutlets']: errs.append(f'{where}: {s} ({ids[s].get("text") or ids[s]["maxclass"]}) has no outlet {so}')
        if di >= ids[d]['numinlets']: errs.append(f'{where}: {d} ({ids[d].get("text") or ids[d]["maxclass"]}) has no inlet {di}')
    for x in p['boxes']:
        b = x['box']
        if isinstance(b.get('patcher'), dict): errs += lint(b['patcher'], f'{where}/{b.get("text") or b["id"]}')
    return errs

errs = lint(mp, 'main') + lint(mod['patcher'], 'module')
plist = {k: v for k, v in pm.items() if isinstance(v, list)}
modchild = {x['box']['id'] for x in mod['patcher']['boxes']}
velchild = {x['box']['id'] for x in byid['obj-72']['patcher']['boxes']}
for k in plist:
    a, _, c = k.partition('::')
    if a not in byid: errs.append(f'parameter {k}: no box {a}')
    elif c and not (c in modchild or c in velchild or isinstance(byid[a].get('patcher'), dict)): errs.append(f'parameter {k}: no child')
want = [b['id'] for b in byid.values() if b.get('parameter_enable') == 1]
want += [f'{b["id"]}::{c}' for b in byid.values() if b.get('name') == STEP_FILE for c in PARAM_CHILD]
want += [f'{b["id"]}::obj-65' for b in byid.values() if b.get('varname', '').startswith('vel_')]
errs += [f'parameter-enabled object missing from parameters map: {w}' for w in want if w not in plist]
names = {}
for k, v in plist.items(): names.setdefault(v[0], []).append(k)
errs += [f'duplicate parameter name {n}: {ks}' for n, ks in names.items() if len(ks) > 1]
varn = [b.get('varname') for b in byid.values() if b.get('varname')]
errs += [f'duplicate varname {v}' for v in {v for v in varn if varn.count(v) > 1}]
allv = [v for k in PAGE_OBJS for v in PAGE_OBJS[k]]
errs += [f'page object has no box: {v}' for v in allv if v not in varn]
assert len(allv) == STEPS * 2 + PAGES * 2 and len(set(allv)) == len(allv), len(allv)
if errs:
    print('\n'.join(errs[:40])); sys.exit(f'LINT FAILED ({len(errs)})')
print(f'lint ok: main boxes {len(mp["boxes"])} lines {len(mp["lines"])} | parameters {len(plist)} | page objects {len(allv)}')

# ============================================================ colour scheme
# palettes: Gothic (#2B0002 #161617 #000000 #670007 #3D393B), Jumping the Gun (#820000 #FF0000 #000000 #404040 #FFFFFF),
# and a dark-red one (#D91111 #A60D0D #590B0B #260C0C #F2F2F2). Roles below; retune here.
def rgb(h): return [round(int(h[i:i + 2], 16) / 255, 3) for i in (1, 3, 5)]
RED, RED_HOT, RED_MID, RED_DEEP, INK, WHITE = map(rgb, ('#D91111', '#FF0000', '#A60D0D', '#260C0C', '#161617', '#F2F2F2'))
ORANGE, CYAN, CYAN2, DARK, DARK2 = (0.953, 0.592, 0.153), (0.231, 0.761, 0.863), (0.122, 0.8, 0.969), (0.082, 0.082, 0.082), (0.153, 0.153, 0.153)
def near(c, ref): return all(abs(x - y) <= 0.012 for x, y in zip(c[:3], ref))
def isrgba(v): return isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v)
COLOUR_KEYS = {'bgcolor', 'bordercolor', 'lcdcolor', 'lcdbgcolor', 'textcolor', 'linecolor', 'slidercolor', 'bgstepcolor',
               'bgstepcolor2', 'stepcolor', 'activebgcolor', 'activebgoncolor', 'bgoncolor', 'textoncolor', 'activetextcolor',
               'fgcolor', 'hkeycolor', 'selectioncolor', 'bordercolor2'}
def remap(c, key, box, fname):
    if near(c, ORANGE):
        new = RED_MID if key == 'linecolor' else (RED_HOT if (fname == 'module' and key == 'lcdcolor') else RED)   # unselected note text is hot red
    elif near(c, CYAN) or near(c, CYAN2):
        new = RED_MID if key in ('bordercolor', 'linecolor') else WHITE
    elif near(c, DARK):
        if fname == 'module' and key == 'lcdcolor': new = WHITE                         # text on the selected-note bar
        elif key == 'bgcolor' and (box.get('id') == 'obj-63' or box.get('varname') == 'Follow_fill'): new = RED_DEEP   # left panel
        else: new = INK
    elif near(c, DARK2): new = INK
    else: return c
    return new + [c[3]]
def fmt(c): return f'{c[0]:.3f} {c[1]:.3f} {c[2]:.3f} 1.'
TEXTS = {   # colour messages: module = note highlight (p color), main = Follow row
    'module': {'lcdcolor 0.953 0.592 0.153 1.': 'lcdcolor ' + fmt(RED_HOT), 'lcdbgcolor 0.953 0.592 0.153 1.': 'lcdbgcolor ' + fmt(RED),
               'lcdcolor 0.082 0.082 0.082 1.': 'lcdcolor ' + fmt(WHITE), 'lcdbgcolor 0.082 0.082 0.082 1.': 'lcdbgcolor ' + fmt(INK)},
    'main': {'bgcolor 0.082 0.082 0.082 1.': 'bgcolor ' + fmt(RED_DEEP), 'textcolor 0.231 0.761 0.863 1.': 'textcolor ' + fmt(WHITE),
             'lcdcolor 0.231 0.761 0.863 1.': 'lcdcolor ' + fmt(WHITE), 'bgcolor 0.231 0.761 0.863 1.': 'bgcolor ' + fmt(WHITE),
             'textcolor 0.082 0.082 0.082 1.': 'textcolor ' + fmt(RED_DEEP), 'lcdcolor 0.082 0.082 0.082 1.': 'lcdcolor ' + fmt(RED_DEEP)}}
def boxes_of(patcher):
    for x in patcher['boxes']:
        yield x['box']
        if isinstance(x['box'].get('patcher'), dict): yield from boxes_of(x['box']['patcher'])
def recolour(patcher, fname):
    n = 0
    for b in boxes_of(patcher):
        for k in COLOUR_KEYS & b.keys():
            if isrgba(b[k]):
                new = remap(b[k], k, b, fname)
                if new != b[k]: b[k] = new; n += 1
        if b['maxclass'] == 'message' and b.get('text') in TEXTS[fname]: b['text'] = TEXTS[fname][b['text']]; n += 1
        # these controls take their colours from Live's theme (the track colour): set them explicitly
        if b['maxclass'] == 'live.numbox' and b.get('appearance') == 4 and 'lcdcolor' not in b: b['lcdcolor'] = WHITE + [1.0]; n += 1
        if b['maxclass'] == 'live.text' and b.get('appearance') == 2:
            b.update(lcdcolor=WHITE + [1.0], lcdbgcolor=INK + [1.0], bordercolor=RED_MID + [1.0]); n += 1
    return n
if '--classic' not in sys.argv:                        # --classic keeps the original orange / cyan look
    n_main, n_mod = recolour(mp, 'main'), recolour(mod['patcher'], 'module')
    print(f'recoloured: {n_main} settings in main, {n_mod} in the step module')

# ============================================================ logo behind the sequencer
LOGO_PNG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'schmerzpunkt_mark.png')   # opacity is baked into the PNG
def open_backgrounds(patcher):
    """Unselected note rows paint an opaque dark box over whatever is behind them; make them see-through
    (the selected-note bar stays opaque) so the logo shows through."""
    import re
    n = 0
    for b in boxes_of(patcher):
        if b['maxclass'] == 'live.numbox' and b.get('saved_attribute_attributes', {}).get('valueof', {}).get('parameter_longname', '').startswith('Note_'):
            c = b.get('lcdbgcolor')
            if c and c[3] == 1.0 and max(c[:3]) < 0.2: c[3] = 0.0; n += 1
        m = re.fullmatch(r'lcdbgcolor ([\d.]+) ([\d.]+) ([\d.]+) 1\.', b.get('text', '')) if b['maxclass'] == 'message' else None
        if m and max(float(g) for g in m.groups()) < 0.2: b['text'] = f'lcdbgcolor {m[1]} {m[2]} {m[3]} 0.'; n += 1
    return n
if '--no-logo' not in sys.argv:
    print('see-through note backgrounds:', open_backgrounds(mod['patcher']))
    png = open(LOGO_PNG, 'rb').read()
    panel = byid['obj-37']['presentation_rect']                      # the sequencer's background panel (already shifted)
    ph = 150.0; pw = ph * 647 / 1026                                 # the mark's aspect ratio
    logo_box = dict(id=newid(), maxclass='fpic', numinlets=1, numoutlets=1, outlettype=['jit_matrix'], embed=1, autofit=1,
                    forceaspect=1, ignoreclick=1, pic='schmerzpunkt_mark.png', data=[len(png), 'png', maxblob.encode(png)],
                    patching_rect=[1400.0, 1400.0, pw, ph], presentation=1,
                    presentation_rect=[round(panel[0] + (panel[2] - pw) / 2, 2), round(panel[1] + (panel[3] - ph) / 2, 2), round(pw, 2), ph])
    i = [x['box']['id'] for x in mp['boxes']].index('obj-37')
    mp['boxes'].insert(i, {'box': logo_box})                          # directly in front of the panel, behind everything else
    print('logo placed at', logo_box['presentation_rect'], f'({len(png)} bytes PNG)')

    # ---- spin on its vertical axis. The mark is left-right symmetric, so a turn about that axis is exactly a width
    # squash: width = |cos(angle)| x full width, centred, same height. Runs only while Live's transport plays (the
    # original's own is_playing observer, zl.change obj-121); stopping snaps it back to face-on.
    if '--no-spin' not in sys.argv:
        FRAMES = 200                                              # 200 frames x 50 ms = 10 s per full turn
        x0, y0, w0, h0 = logo_box['presentation_rect']
        logo_box.update(varname='logo_mark', forceaspect=0)       # allow the picture to squash
        def sobj(text, ins=1, outs=1, kind='newobj'):
            b = dict(id=newid(), maxclass=kind, text=text, numinlets=ins, numoutlets=outs, outlettype=[''] * outs,
                     patching_rect=[1500.0, 1450.0 + 30 * len(mp['boxes']) % 700, 120.0, 22.0])
            mp['boxes'].append({'box': b}); return b['id']
        qm, f, inc, md = sobj('qmetro 50', 2), sobj('f', 2), sobj('+ 1', 2), sobj(f'% {FRAMES}', 2)
        ex = sobj(f'expr max(abs(cos($f1 * 6.283185 / {FRAMES}.)), 0.03) * {w0}')
        tf, exx, pk = sobj('t f f', 1, 2), sobj(f'expr {x0 + w0 / 2:.3f} - $f1 / 2.'), sobj('pack f f', 2)
        sel0 = sobj('sel 0', 1, 2)
        send = f'script sendbox logo_mark presentation_rect'
        msg = sobj(f'{send} $1 {y0} $2 {h0}', 2, 1, 'message'); rest = sobj(f'{send} {x0} {y0} {w0} {h0}', 2, 1, 'message')
        zero = sobj('0', 2, 1, 'message')
        PLAYING = 'obj-121'
        assert byid[PLAYING]['text'] == 'zl.change'
        line(PLAYING, 0, qm, 0); line(PLAYING, 0, sel0, 0)        # playing -> run the clock; stopped -> reset
        line(sel0, 0, rest, 0); line(sel0, 0, zero, 0); line(zero, 0, f, 1); line(rest, 0, tp, 0)
        line(qm, 0, f, 0); line(f, 0, inc, 0); line(inc, 0, md, 0); line(md, 0, f, 1)      # frame counter 0..FRAMES-1
        line(f, 0, ex, 0); line(ex, 0, tf, 0)
        line(tf, 1, pk, 1); line(tf, 0, exx, 0); line(exx, 0, pk, 0)                      # width first, then x = centre - width/2
        line(pk, 0, msg, 0); line(msg, 0, tp, 0)
    errs = lint(mp, 'main')
    assert not errs, errs

# ============================================================ a colour per page
# Page 1 is the original red. Pages 2-8 come from the "Pornography - The Cure" palette: its four colours plus a blend
# between each neighbouring pair, in a gradient from the red round to brick.
CURE = {n: rgb(h) for n, h in (('terracotta', '#D9593D'), ('sand', '#E5BF8E'), ('rose', '#C55F77'), ('brick', '#A63838'))}   # (#0D0D0D is the dark)
def blend(x, y): return [round((u + v) / 2, 3) for u, v in zip(CURE[x], CURE[y])]
PAGE_COLOURS = [('red', RED, RED_HOT), ('terracotta', CURE['terracotta'], None), ('peach', blend('terracotta', 'sand'), None),
                ('sand', CURE['sand'], None), ('blush', blend('sand', 'rose'), None), ('rose', CURE['rose'], None),
                ('wine', blend('rose', 'brick'), None), ('brick', CURE['brick'], None)]     # name, accent (bars, borders), hot (note text)
def lum(c):
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])
def contrast(a, b): hi, lo = sorted((lum(a), lum(b)), reverse=True); return (hi + 0.05) / (lo + 0.05)
def hot_of(a):
    """The accent lightened towards white just enough to read as note text on the dark (at least 4.7:1)."""
    for i in range(21):
        c = [round(x + (y - x) * i * 0.05, 3) for x, y in zip(a, WHITE)]
        if contrast(c, INK) >= 4.7: return c
    return WHITE
PAL = {}
for k, (pname, a, hot) in enumerate(PAGE_COLOURS, 1):
    PAL[k] = dict(name=pname, accent=a, hot=hot or hot_of(a), mid=[round(v * 0.76, 3) for v in a],          # mid: dividers
                  bar_text=WHITE if contrast(a, WHITE) * 1.25 >= contrast(a, INK) else INK)                  # text on the selected-note bar
PAL[1]['mid'] = RED_MID
assert PAL[1]['accent'] == RED and PAL[1]['hot'] == RED_HOT                          # page 1 is the original red, unchanged
def retarget(patcher, pal, fname):
    """Move everything coloured with the page-1 accent / hot / mid reds (and the selected-note text) onto another page's colours."""
    n = 0
    pairs = ((RED, pal['accent']), (RED_HOT, pal['hot']), (RED_MID, pal['mid']))
    texts = {'lcdbgcolor ' + fmt(RED): 'lcdbgcolor ' + fmt(pal['accent']), 'lcdcolor ' + fmt(RED_HOT): 'lcdcolor ' + fmt(pal['hot']),
             'lcdcolor ' + fmt(WHITE): 'lcdcolor ' + fmt(pal['bar_text'])}
    for b in boxes_of(patcher):
        for k in COLOUR_KEYS & b.keys():
            v = b[k]
            if isrgba(v):
                for ref, new in pairs:
                    if near(v, ref): b[k] = list(new) + [v[3]]; n += 1; break
        if fname == 'module':
            if b.get('id') == 'obj-252' and isrgba(b.get('lcdcolor')) and near(b['lcdcolor'], WHITE):
                b['lcdcolor'] = list(pal['bar_text']) + [b['lcdcolor'][3]]; n += 1
            if b['maxclass'] == 'message' and b.get('text') in texts: b['text'] = texts[b['text']]; n += 1
    return n
page_colours = '--classic' not in sys.argv and '--no-page-colours' not in sys.argv
STEP_FILES = {k: (f'SCHMERZENCER64_step_p{k}.maxpat' if page_colours else STEP_FILE) for k in range(1, PAGES + 1)}
mods = {1: mod}
if page_colours:
    n_mod = n_grid = 0
    for k in range(2, PAGES + 1):
        mods[k] = copy.deepcopy(mod); n_mod += retarget(mods[k]['patcher'], PAL[k], 'module')    # a step-module file per page
        for bid in (grids[k], vels[k]):                                                          # gate row and velocity sliders
            n_grid += retarget({'boxes': [{'box': byid[bid]}]}, PAL[k], 'main')
    lab['textcolor'] = RED_HOT + [1.0]; pg['lcdcolor'] = RED_HOT + [1.0]       # start on page 1's colour, as the first page message sets it
    # shared things change colour with the page: sequencer border, dividers, and the Page label + number (top left)
    divs = [b['id'] for b in byid.values() if b['maxclass'] == 'live.line' and b.get('presentation') and b['presentation_rect'][0] >= 128]
    assert len(divs) == 10, divs
    def pmsg(text, x, y):
        b = dict(id=newid(), maxclass='message', text=text, numinlets=2, numoutlets=1, outlettype=[''], patching_rect=[x, y, 150.0, 22.0])
        mp['boxes'].append({'box': b}); return b['id']
    for k in range(1, PAGES + 1):
        pal = PAL[k]; y = 1500.0 + 30 * k
        m_border, m_line = pmsg('bordercolor ' + fmt(pal['accent']), 1700.0, y), pmsg('linecolor ' + fmt(pal['mid']), 1860.0, y)
        m_text, m_num = pmsg('textcolor ' + fmt(pal['hot']), 2020.0, y), pmsg('lcdcolor ' + fmt(pal['hot']), 2180.0, y)
        for m in (m_border, m_line, m_text, m_num): line(sel, k - 1, m, 0)                       # same trigger as showing the page
        line(m_border, 0, 'obj-37', 0)
        for d in divs: line(m_line, 0, d, 0)
        line(m_text, 0, lab['id'], 0); line(m_num, 0, pg['id'], 0)
    print(f'page colours: {n_mod} settings in the step modules, {n_grid} in gate rows / velocity sliders;',
          ', '.join(f"{k}={PAL[k]['name']}" for k in PAL))
    for b in mp['boxes']:
        if b['box'].get('name') == STEP_FILE: b['box']['name'] = STEP_FILES[page_of(int(b['box']['varname'].split('_')[1]))]
    mp['dependency_cache'] = [dict(name=f, bootpath='~/Documents/Max 8', type='JSON', implicit=1) for f in STEP_FILES.values()]
    errs = lint(mp, 'main'); assert not errs, errs

# ============================================================ pack
base = os.path.splitext(os.path.basename(OUT))[0]
files = [dict(dev['files'][0], fnam=fnam(base + '.amxd'), data=dump(main, True))]
for k in (range(1, PAGES + 1) if page_colours else (1,)):
    files.append(dict(dev['files'][1], fnam=fnam(STEP_FILES[k]), data=dump(mods[k], False)))
blob = amxd.pack(dict(dev, files=files))
open(OUT, 'wb').write(blob)
chk = amxd.unpack(OUT)
assert amxd.pack(chk) == blob
print(f'SCHMERZENCER64 {VERSION}: wrote', OUT, len(blob), 'bytes;', [f['fnam'].rstrip(b'\0').decode() for f in chk['files']])
