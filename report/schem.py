"""Draws the five schematics of the report (Figures 2-1, 2-2, 3-1, 3-2, 3-3) into report/figures/."""
import os, matplotlib; matplotlib.use('Agg')
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures'))   # write into report/figures/
import schemdraw, schemdraw.elements as elm
from schemdraw import flow
schemdraw.config(fontsize=10, font='DejaVu Sans')
U=3
# ---- chain
with schemdraw.Drawing(file='sch_chain.png', dpi=200, show=False) as d:
    xs=[0,5.6,11.2,17.6]; labs=['PC foobar2000\nWASAPI exclusive','VRDS-701\nDAC (0 / +6 dB)','HA-507\nLow / Mid / High','Load\n300 Ω / 33 Ω\nHD 800 S / MDR-MV1']
    bx=[d.add(flow.Box(w=3.8,h=2.2).at((x,0)).anchor('W').label(l)) for x,l in zip(xs,labs)]
    for a,b,t in zip(bx[:-1],bx[1:],['USB','XLR','6.35 mm SE']):
        d.add(elm.Arrow().at(a.E).to(b.W).label(t,loc='top',ofst=0.15))
    m=d.add(flow.Box(w=5.6,h=2.0).at((19.5,-3.3)).anchor('center').label('DHO924S oscilloscope\n(CH1/CH2, ×1/×10)\nDT4282 multimeter (ACV, Ω)'))
    d.add(elm.Arrow().at(bx[3].S).to(m.N))
    a=d.add(flow.Box(w=4.6,h=1.6).at((13.1,-3.3)).anchor('center').label('Oscilloscope AWG\n(Exp. 5, 6, 10, S1, S2)'))
    d.add(elm.Arrow().at(a.N).to(bx[2].S))
    p=d.add(flow.Box(w=7.8,h=1.6).at((19.5,-6.4)).anchor('center').label('PC: Python + pyvisa (USB / SCPI)\nacquisition, sine fit, FFT, CSV'))
    d.add(elm.Arrow().at(m.S).to(p.N))
# ---- divider
with schemdraw.Drawing(file='sch_div.png', dpi=200, show=False) as d:
    s=d.add(elm.SourceSin().at((0,0)).up(U).label('AWG\n2.8 Vpp',loc='left'))
    d.add(elm.Line().at(s.end).right(1.5)); n1=d.add(elm.Dot().label('V$_1$ → CH1',loc='top'))
    d.add(elm.Resistor().right(3.5).label('R$_s$ = 993.83 Ω (measured)',loc='top',ofst=0.4))
    n2=d.add(elm.Dot().label('V$_2$ → CH2',loc='top'))
    d.add(elm.Line().right(1.5))
    z=d.add(elm.Resistor().down(U).label('Z (headphone driver,\nvia splitter)',loc='bottom'))
    d.add(elm.Line().to(s.start)); d.add(elm.Ground().at((3,0)))
    d.add(elm.Label().at((3.2,-1.6)).label('H = V$_2$/V$_1$ (complex, sine fit), Z = R$_s$·H/(1 − H); 20 Hz–40 kHz, 800 points'))
# ---- four-wire
with schemdraw.Drawing(file='sch_4w.png', dpi=200, show=False) as d:
    s=d.add(elm.SourceSin().at((0,0)).up(U).label('V$_o$',loc='left'))
    d.add(elm.Resistor().at(s.end).right(3).label('Z$_{hot}$ ≈ 3.2 Ω',loc='top'))
    d.add(elm.Line().right(0.5)); j=d.add(elm.Dot())
    d.add(elm.Resistor().right(3).label('r$_{hot}$ 0.138 / 0.171 Ω',loc='top'))
    t=d.add(elm.Dot())
    d.add(elm.Resistor().down(U).label('R$_L$\n32.865 Ω (L)\n32.694 Ω (R)',loc='bottom'))
    b=d.add(elm.Dot())
    d.add(elm.Resistor().left(3).label('r$_g$ 0.044 Ω',loc='bottom'))
    d.add(elm.Line().left(0.5))
    d.add(elm.Resistor().left(3).label('Z$_{g,int}$ ≈ 0.18 Ω',loc='bottom'))
    d.add(elm.Line().to(s.start))
    d.add(elm.Line().at(t.center).right(2)); d.add(elm.Dot(open=True).label('DMM V+',loc='right'))
    d.add(elm.Line().at(b.center).right(2)); d.add(elm.Dot(open=True).label('DMM COM',loc='right'))
    d.add(elm.Label().at((5,-1.6)).label('Z$_{out}$ = R$_L$(V$_{open}$/V$_L$ − 1) − r$_{hot}$ − r$_g$; V$_{open}$ and V$_L$ on the same range'))
    d.add(elm.Label().at((1.8,4.3)).label('inside HA-507').color('gray'))
# ---- active ground / crosstalk
with schemdraw.Drawing(file='sch_ag.png', dpi=200, show=False) as d:
    sL=d.add(elm.SourceSin().at((0,0)).up(U)); d.add(elm.Label().at((-1.6,1.5)).label('V$_L$ (driven)'))
    d.add(elm.Resistor().at(sL.end).right(3).label('Z$_{hot,L}$',loc='top'))
    tL=d.add(elm.Dot().label('Tip (L)',loc='top'))
    d.add(elm.Resistor().down(U).label('Z$_{L,drv}$\nL driver\nor load',loc='bottom'))
    sl=d.add(elm.Dot())
    d.add(elm.Line().right(4)); sr=d.add(elm.Dot())
    d.add(elm.Resistor().up(U).label('Z$_{L,R}$\nR driver\nor load',loc='bottom'))
    tR=d.add(elm.Dot().label('Ring (R)',loc='top'))
    d.add(elm.Resistor().right(3).label('Z$_{hot,R}$',loc='top'))
    sR=d.add(elm.SourceV().down(U).label('V$_R$ = 0\n(digital silence)',loc='bottom').reverse())
    m=sl; d.add(elm.Label().at((sl.center[0]+2.0,sl.center[1]-0.4)).label('Sleeve (shared by L and R)'))
    d.add(elm.Resistor().at(m.center).down(2.2).label('Z$_g$ = R$_g$ + jωL$_g$\n0.229 Ω + 5.7 µH',loc='bottom'))
    gnd=d.add(elm.Ground())
    d.add(elm.Line().at(sL.start).toy(gnd.start).linestyle('--')); d.add(elm.Line().tox(gnd.start).linestyle('--'))
    d.add(elm.Line().at(sR.end).toy(gnd.start).linestyle('--')); d.add(elm.Line().tox(gnd.start).linestyle('--'))
    d.add(elm.Label().at((5,-4.3)).label('V$_g$ = (I$_L$ + I$_R$) Z$_g$; L only: V$_x$ ≈ −I$_L$Z$_g$, crosstalk X ≈ 20 log$_{10}$|Z$_g$ / Z$_{L,drv}$|'))
# ---- ground loop
with schemdraw.Drawing(file='sch_gl.png', dpi=200, show=False) as d:
    xs=[0,6.5,13]; labs=['PC\nf$_r$ = 160 Hz','VRDS-701','HA-507']
    bx=[d.add(flow.Box(w=3.2,h=1.4).at((x,0)).anchor('W').label(l)) for x,l in zip(xs,labs)]
    d.add(elm.Line().at(bx[0].E).to(bx[1].W).label('USB (ground / shield)',loc='top'))
    d.add(elm.Line().at(bx[1].E).to(bx[2].W).label('XLR (pin 1 / shield)',loc='top'))
    d.add(elm.Line().at(bx[2].E).right(1.2)); d.add(elm.Resistor().down(1.4).label('Load',loc='bottom'))
    gs=[]
    for b in bx:
        d.add(elm.Line().at(b.S).down(1.2)); gs.append(d.add(elm.Ground()))
    d.add(elm.Line().at((bx[0].S[0],-2.4)).to((bx[2].S[0],-2.4)).color('gray').label('Protective earth (PE)',loc='bottom'))
    d.add(elm.Arrow().at((1.9,1.6)).to((14.6,1.6)).color('red').label('i$_{gl}$ (harmonics k·f$_r$)',loc='top'))
    d.add(elm.Label().at((8.2,-3.8)).label('Loop current across shared impedance Z$_c$ gives v$_n$ = Z$_c$·i$_{gl}$; unplugging USB or changing refresh rate removes or shifts it').color('red'))
print('ok')
