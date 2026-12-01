"""Make a plotting-only copy with one legible reference per component."""
import pcbnew as pcb
from build_pcb import BOARD_FILE,ROOT,MM,xy

b=pcb.LoadBoard(str(BOARD_FILE))
for fp in b.GetFootprints():
    ref=fp.GetReference()
    # Fabrication values and metadata must not compete with assembly references.
    for field in fp.GetFields():
        field.SetVisible(False)
    # Keep connector references clear of the plated hole at pin 1.
    label_position=fp.GetPosition()+xy(0,-2) if ref in ['J2','J3'] else fp.GetPosition()
    if ref=='D5':label_position=fp.GetPosition()+xy(0,.9)
    if ref=='L2':label_position=fp.GetPosition()+xy(0,-.8)
    # Suppress labels that collide with the reference in the plotting-only copy.
    for pd in fp.Pads():
        if ref.startswith(('R','L','C')) or (ref,pd.GetNumber()) == ('U1','33'):
            pd.SetNumber('')
    size=.20 if ref in ['C2','C3','L1'] else .32
    if ref.startswith(('U','J','SW')) or ref=='AE1':size=.7
    fp.Reference().SetVisible(False)
    found=False
    for g in fp.GraphicalItems():
        if isinstance(g,pcb.PCB_SHAPE) and g.GetLayer() in [pcb.F_Fab,pcb.B_Fab]:
            g.SetWidth(MM(.025))
        if isinstance(g,pcb.PCB_TEXT) and 'REFERENCE' in g.GetText():
            g.SetText(ref);g.SetPosition(label_position);g.SetTextSize(xy(size,size));g.SetTextThickness(MM(.035))
            angle=fp.GetOrientationDegrees()%180 if ref.startswith(('R','L','C')) else 0
            g.SetTextAngle(pcb.EDA_ANGLE(angle,pcb.DEGREES_T));g.SetLayer(pcb.B_Fab if fp.GetLayer()==pcb.B_Cu else pcb.F_Fab)
            g.SetMirrored(fp.GetLayer()==pcb.B_Cu);found=True
    if not found:
        text=fp.Reference();text.SetVisible(True);text.SetPosition(label_position);text.SetTextSize(xy(size,size));text.SetTextThickness(MM(.06))
        text.SetTextAngle(pcb.EDA_ANGLE(0,pcb.DEGREES_T))
        text.SetLayer(pcb.B_Fab if fp.GetLayer()==pcb.B_Cu else pcb.F_Fab)
pcb.SaveBoard(str(ROOT/'tmp/inspection/assembly-view.kicad_pcb'),b)
