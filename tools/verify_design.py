"""Independent schematic/PCB parity, RF-layer, fabrication, and USB length audit."""
import argparse,csv,heapq,json,math,hashlib,itertools,collections
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as pcb
from build_pcb import OUTPUT,BOARD_FILE,MM,xy,point,POWER_NETS
from verify_schematic_wiring import audit as audit_wiring
from silkscreen_text import glyph_metrics, legend_text, visible_text
from kicad_sexpr import read,child,children,prop

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--board",type=Path,default=BOARD_FILE)
parser.add_argument("--output-dir",type=Path,default=OUTPUT)
args=parser.parse_args()
BOARD_FILE=args.board.resolve();OUTPUT=args.output_dir.resolve()
PROJECT_FILE=BOARD_FILE.with_suffix(".kicad_pro")
project=json.loads(PROJECT_FILE.read_text(encoding='utf-8'))
b=pcb.LoadBoard(str(BOARD_FILE))
outline=[g for g in b.GetDrawings() if g.GetLayer()==pcb.Edge_Cuts]
outline_points=[point(p) for g in outline for p in [g.GetStart(),g.GetEnd()]]
dimensions=[round(max(p[i] for p in outline_points)-min(p[i] for p in outline_points),6) for i in [0,1]]
antenna_zone=next(z for z in b.Zones() if z.GetZoneName()=='ANTENNA_NO_COPPER')
antenna_box=antenna_zone.GetBoundingBox()
antenna_clearance=[pcb.ToMM(antenna_box.GetWidth()),pcb.ToMM(antenna_box.GetHeight())]
fps={f.GetReference():f for f in b.GetFootprints()}
xml=ET.parse(OUTPUT/'netlist.xml').getroot()
expected={(n.attrib['ref'],n.attrib['pin']):net.attrib['name']
          for net in xml.findall('./nets/net') for n in net.findall('node')}
checks=[]
def check(label,ok,detail=None):
    checks.append(dict(check=label,passed=bool(ok),detail=detail))

mismatch=[]
for ref,f in fps.items():
    for pd in f.Pads():
        if not pd.GetNumber() or not pd.IsOnCopperLayer():continue
        key=(ref,pd.GetNumber())
        if key not in expected or expected[key]!=pd.GetNetname():
            mismatch.append([*key,expected.get(key),pd.GetNetname()])
check('Every PCB copper pad matches the schematic netlist',not mismatch,mismatch)
components={c.attrib['ref']:c for c in xml.findall('./components/comp')}
check('Schematic and PCB component references match',set(fps)==set(components))
fp_mismatch=[]
for ref,c in components.items():
    if fps[ref].GetFPID().GetUniStringLibId()!=c.findtext('footprint'):
        fp_mismatch.append([ref,c.findtext('footprint'),fps[ref].GetFPID().GetUniStringLibId()])
check('Assigned footprint IDs match',not fp_mismatch,fp_mismatch)
removed_flash={'U3','R1','R2','R3','R4','R5','R17','C6','C7'}
official_id='espressif-kicad-addon:ESP32-C6FH4'
schematic=read(BOARD_FILE.with_suffix('.kicad_sch'))
u1_symbol=next(s for s in children(schematic,'symbol') if prop(s,'Reference')=='U1')
cached_symbol=next((s[:] for s in children(child(schematic,'lib_symbols'),'symbol')
                    if s[1]==official_id),None)
reference_symbol=next(s for s in children(read(BOARD_FILE.parent/'libs/Espressif-ESP32-C6FH4-reference.kicad_sym'),'symbol')
                      if s[1]=='ESP32-C6FH4')
if cached_symbol is not None:cached_symbol[1]='ESP32-C6FH4'
official_symbol_ok=(child(u1_symbol,'lib_id')[1]==official_id
                    and cached_symbol==reference_symbol
                    and components['U1'].find('libsource').get('lib')=='espressif-kicad-addon'
                    and components['U1'].find('libsource').get('part')=='ESP32-C6FH4')
fh4_pin_nets={str(n):net for n,net in enumerate([
    'RF_CHIP','V3A','V3A','CHIP_EN','+3V3','GPIO0','GPIO1','GPIO2','GPIO3','GPIO4','GPIO5',
    'GPIO6','GPIO7','GPIO8','GPIO9_BOOT','USB_D-','USB_D+','GPIO14','GPIO15','+3V3',
    'U0TXD_MCU','U0RXD','GPIO18','GPIO19','GPIO20','GPIO21','GPIO22','GPIO23','+3V3',
    'XTAL_N','XTAL_P','+3V3','GND'],1)}
check('ESP32-C6FH4 uses QFN32 with integrated 4 MB flash and no external flash circuit',
      fps['U1'].GetValue()=='ESP32-C6FH4'
      and official_symbol_ok
      and fps['U1'].GetFPID().GetUniStringLibId()=='Pico:QFN32_ESP32_C6FH4'
      and {p.GetNumber() for p in fps['U1'].Pads() if p.GetNumber()}=={str(n) for n in range(1,34)}
      and expected.get(('U1','33'))=='GND'
      and all(expected.get(('U1',n))==net for n,net in fh4_pin_nets.items())
      and removed_flash.isdisjoint(set(fps)|set(components))
      and all(not (n.startswith('SPI_') or n=='VDD_SPI') for n in expected.values())
      and all(not (t.GetNetname().startswith('SPI_') or t.GetNetname()=='VDD_SPI') for t in b.GetTracks()),
      {'symbol':official_id,'unmodified_official_symbol':official_symbol_ok})
check('QFN32 header alternatives use GPIO8 and GPIO14; GPIO10/11 are absent',
      expected.get(('J2','8'))==expected.get(('U1','14'))=='GPIO8'
      and expected.get(('J2','9'))==expected.get(('U1','15'))=='GPIO9_BOOT'
      and expected.get(('J2','10'))==expected.get(('U1','18'))=='GPIO14'
      and not {'GPIO10','GPIO11'}.intersection(expected.values()))
check('GPIO8 drives WS2812B directly via R15=499R (U5/C26/R19 removed) and +3V3 drives red power LED D7 via R20=1k',
      'D6' not in fps and 'D6' not in components
      and all(r not in fps and r not in components for r in ('U5', 'C26', 'R19'))
      and 'LED_DATA_5V' not in expected.values() and 'GPIO21_LED' not in expected.values()
      and components.get('R9') is not None and components['R9'].findtext('value')=='3.3k'
      and components.get('R15') is not None and components['R15'].findtext('value')=='499R'
      and expected.get(('R9','1'))=='+3V3'
      and expected.get(('R15','1'))==expected.get(('U1','14'))==expected.get(('R9','2'))==expected.get(('J2','8'))=='GPIO8'
      and all(expected.get(pin)=='+5V' for pin in [('D2','4'),('C25','1')])
      and expected.get(('R15','2'))==expected.get(('D2','3'))=='LED_DIN'
      and 'D7' in fps and 'R20' in fps and not fps['D7'].IsDNP() and not fps['R20'].IsDNP()
      and fps['D7'].GetFPID().GetUniStringLibId()=='LED_SMD:LED_0603_1608Metric'
      and fps['D7'].GetValue()=='LED_RED'
      and components.get('R20') is not None and components['R20'].findtext('value')=='1k'
      and expected.get(('R20','1'))=='+3V3'
      and expected.get(('R20','2'))==expected.get(('D7','2'))=='PWR_LED_A'
      and expected.get(('D7','1'))=='GND',
      {'R15_in':expected.get(('R15','1')),'R15_out':expected.get(('R15','2')),
       'D7_pins':{p:expected.get(('D7',p)) for p in ('1','2')},
       'R20_pins':{p:expected.get(('R20',p)) for p in ('1','2')}})
check('USB supply bypasses the removed fuse through the SOD-323 blocking diode',
      fps['D5'].GetFPID().GetUniStringLibId()=='Diode_SMD:D_SOD-323'
      and fps['D5'].GetValue() in ('BAT760-7', '1N5819WS')
      and expected.get(('D5','1'))=='+5V'
      and expected.get(('D5','2'))==expected.get(('J1','A4'))=='VBUS_USB'
      and 'F1' not in fps and 'F1' not in components
      and 'VBUS_FUSED' not in expected.values())
pegs=[pad for pad in fps['J1'].Pads() if pad.GetAttribute()==pcb.PAD_ATTRIB_NPTH]
usb_lands=[pad for pad in fps['J1'].Pads() if pad.GetNumber() in ('A1','B12','A12','B1')]
usb_hole_gaps={pad.GetNumber():min((pcb.ToMM(pad.GetEffectiveShape(pcb.F_Cu).Distance(peg.GetPosition())
                                            -peg.GetDrillSize().x//2) for peg in pegs),default=0)
               for pad in usb_lands}
check('USB locating holes retain the 0.65 mm drill and clear the four fixed ground contact numbers',
      len(pegs)==2 and all(pad.GetDrillSize()==xy(.65,.65) for pad in pegs)
      and set(usb_hole_gaps)=={'A1','B12','A12','B1'} and min(usb_hole_gaps.values())>=.22
      and project['board']['design_settings']['rules']['min_hole_clearance']>=.20,usb_hole_gaps)
field_mismatch=[]
for ref,c in components.items():
    if ref not in fps:continue
    expected_fields={n.attrib['name']:n.text or '' for n in c.findall('./fields/field')
                     if n.attrib['name']!='Footprint'}
    expected_fields['Value']=c.findtext('value') or ''
    actual_fields={field.GetName():field.GetText() for field in fps[ref].GetFields()}
    for name,value in expected_fields.items():
        if actual_fields.get(name)!=value:
            field_mismatch.append([ref,name,value,actual_fields.get(name)])
check('PCB values and schematic instance fields match the netlist',not field_mismatch,field_mismatch)
# RF matching R/C parts are the only 0201 exceptions.
power_passives={ref for ref,fp in fps.items() if ref.startswith(('R','C'))
                and any(pd.GetNetname() in POWER_NETS for pd in fp.Pads())}|{'C21','R10','R11'}
rf_passives={'C2','C3'}
rc_passives={ref for ref in fps if ref.startswith(('R','C'))}
passive_footprints={ref:(('Capacitor_SMD:C_' if ref.startswith('C') else 'Resistor_SMD:R_')+
                            ('0201_0603Metric' if ref in rf_passives else '0402_1005Metric')) for ref in rc_passives}
power_passive_footprints={ref:passive_footprints[ref] for ref in power_passives}
package_errors=[[ref,fps[ref].GetFPID().GetUniStringLibId(),expected_fp]
                for ref,expected_fp in sorted(passive_footprints.items())
                if fps[ref].GetFPID().GetUniStringLibId()!=expected_fp]
check('Both RF capacitors remain 0201; all 26 non-RF resistors/capacitors are 0402',
      len(rc_passives)==28 and rf_passives<=rc_passives and not package_errors,package_errors)
analog_caps={'C11':('100nF','V3A'),'C14':('1uF','+3V3'),'C15':('10nF','+3V3')}
check('QFN32 analog decoupling and local reservoir capacitors match the selected values and rails',
      all(fps[r].GetValue()==value and expected.get((r,'1'))==rail and expected.get((r,'2'))=='GND'
          for r,(value,rail) in analog_caps.items())
      and all(fps[r].GetValue()=='10uF' and expected.get((r,'1'))=='V3A' for r in ('C19','C20')),
      analog_caps)
# The WROOM module diagram uses R4 = 0R at XTAL_P; its local reference is R18.
crystal_series=components.get('R18')
check('XTAL_P uses a populated 0R resistor matching the WROOM module reference',
      'L4' not in fps and 'R18' in fps and not fps['R18'].IsDNP()
      and crystal_series is not None and crystal_series.findtext('value')=='0R'
      and crystal_series.find('libsource') is not None
      and crystal_series.find('libsource').get('part')=='Device__R_Small'
      and expected.get(('R18','1'))==expected.get(('U1','31'))=='XTAL_P'
      and expected.get(('R18','2'))==expected.get(('Y1','1'))==expected.get(('C4','1'))=='XTAL_LOAD_P')
wiring_audit=audit_wiring(BOARD_FILE.parent)
check('MCU peripherals connect by visible wires without relying on labels',wiring_audit['all_passed'],wiring_audit)
spec={c['ref']:c for c in json.loads((BOARD_FILE.parent/'design-spec.json').read_text())}
path_errors=[[ref,f.GetPath().AsString(),spec[ref]['path']] for ref,f in fps.items() if f.GetPath().AsString()!=spec[ref]['path']]
check('PCB symbol paths match the reorganized schematic sheets',not path_errors,path_errors)

RF_50_NETS={'RF_CHIP','ANT_FEED'}
widths_by_net=collections.defaultdict(collections.Counter)
signal_width_errors=[];power_width_errors=[];class_errors=[]
for track in b.GetTracks():
    if isinstance(track,pcb.PCB_VIA):continue
    name=track.GetNetname();width=round(pcb.ToMM(track.GetWidth()),6)
    widths_by_net[name][width]+=1
    if name=='GND':continue
    if name in POWER_NETS:
        if not (0.20 - 0.000001 <= width <= 0.40 + 0.000001):
            power_width_errors.append(
                dict(net=name,width_mm=width,position_mm=point(track.GetStart()),uuid=track.m_Uuid.AsString()))
    elif name in RF_50_NETS:
        if not math.isclose(width, 0.30, abs_tol=.000001):
            signal_width_errors.append(
                dict(net=name,width_mm=width,position_mm=point(track.GetStart()),uuid=track.m_Uuid.AsString()))
    elif not math.isclose(width, 0.15, abs_tol=.000001):
        signal_width_errors.append(
            dict(net=name,width_mm=width,position_mm=point(track.GetStart()),uuid=track.m_Uuid.AsString()))
    expected_class='Power' if name in POWER_NETS else 'Default'
    if track.GetNetClassName()!=expected_class:class_errors.append([name,track.GetNetClassName(),expected_class])
check('Every signal track is 0.15 mm and RF 50-ohm tracks are 0.30 mm',not signal_width_errors,signal_width_errors)
check('Every non-GND power track and arc is 0.20–0.40 mm',not power_width_errors,power_width_errors)
check('Actual signal and power net-class assignments match the width policy',not class_errors,class_errors)
netclasses={c['name']:c for c in project['net_settings']['classes']}
check('Routing defaults use 0.15 mm signals and 0.20 mm power',
      netclasses.get('Default',{}).get('track_width')==.15
      and netclasses.get('Default',{}).get('diff_pair_width')==.15
      and netclasses.get('Power',{}).get('track_width')==.2)
width_policy=dict(signal_mm=.15,power_mm=.2,power_nets=sorted(POWER_NETS),ground='Existing widths retained; excluded from the exact-width rules',
                  widths_by_net={name:{str(width):count for width,count in sorted(counts.items())}
                                 for name,counts in sorted(widths_by_net.items())})
check('No signal routing on L2 GND',not any(not isinstance(t,pcb.PCB_VIA) and t.GetLayer()==pcb.In1_Cu and t.GetNetname()!='GND' for t in b.GetTracks()))
critical=['RF_CHIP','RF_MID','RF_50','ANT_FEED','XTAL_P','XTAL_N','XTAL_LOAD_P']
check('RF and crystal nets stay on front copper without vias',all(not isinstance(t,pcb.PCB_VIA) and t.GetLayer()==pcb.F_Cu for t in b.GetTracks() if t.GetNetname() in critical))
vias=[t for t in b.GetTracks() if isinstance(t,pcb.PCB_VIA)]
epad_outline=fps['U1'].FindPadByNumber('33').GetEffectivePolygon(pcb.F_Cu)
epad=[v for v in vias if v.GetNetname()=='GND'
      and epad_outline.Contains(v.GetPosition())
      and not epad_outline.CollideEdge(v.GetPosition(),None,v.GetWidth(pcb.F_Cu)//2-1)]
check('At least nine ground vias under the MCU EPAD',len(epad)>=9,len(epad))
check('Antenna open termination is not grounded',all(pd.GetNetname()!='GND' for pd in fps['AE1'].Pads() if pd.GetNumber()=='2'))
endpads=[p for p in fps['AE1'].Pads() if p.GetNumber()=='2']
endboxes=[p.GetBoundingBox() for p in endpads]
seen={0}
while True:
    connected=seen|{j for i in seen for j in range(len(endboxes))
                   if min(endboxes[i].GetRight(),endboxes[j].GetRight())>max(endboxes[i].GetLeft(),endboxes[j].GetLeft())
                   and min(endboxes[i].GetBottom(),endboxes[j].GetBottom())>max(endboxes[i].GetTop(),endboxes[j].GetTop())}
    if connected==seen:break
    seen=connected
check('Open-end rectangular copper pieces overlap into one continuous shape',
      all(p.GetShape()==pcb.PAD_SHAPE_RECT and math.isclose(p.GetOrientationDegrees()%90,0,abs_tol=.001) for p in endpads)
      and len(seen)==len(endpads))
endplate=max(endpads,key=lambda p:p.GetSize().x*p.GetSize().y)
platebox=endplate.GetBoundingBox()
end_copper=dict(plate_size_board_axes_mm=[pcb.ToMM(platebox.GetWidth()),pcb.ToMM(platebox.GetHeight())],
                plate_area_mm2=round(pcb.ToMM(endplate.GetSize().x)*pcb.ToMM(endplate.GetSize().y),6),
                RF_status='Geometric starting point; not tuned or proven RF-equivalent to the reference')
check('PCB outline is 18 x 28 mm',dimensions==[18,28],dimensions)
check('USB TVS is on the back; both buttons are on the front',
      fps['D4'].GetLayer()==pcb.B_Cu and
      all(fps[r].GetLayer()==pcb.F_Cu for r in ['SW1','SW2']))
header_geometry={}
for ref in ['J2','J3']:
    pp=sorted((pd for pd in fps[ref].Pads() if pd.GetNumber()),key=lambda pd:int(pd.GetNumber()))
    header_geometry[ref]=dict(side=pcb.LayerName(fps[ref].GetLayer()),
        numbered_pad_positions_mm=[point(pd.GetPosition()) for pd in pp])
# All four copper flashes follow the same land pattern. Pin 12 marks the ground end.
header_end_errors = []
for ref, first_net in [('J2', 'GPIO1'), ('J3', 'GPIO0')]:
    for number in range(1, 13):
        pad = fps[ref].FindPadByNumber(str(number))
        expected_shape = pcb.PAD_SHAPE_RECT if number == 12 else pcb.PAD_SHAPE_CIRCLE
        expected_net = {1: first_net, 12: 'GND'}.get(number)
        if (pad is None or pad.GetAttribute() != pcb.PAD_ATTRIB_PTH
                or (expected_net is not None and pad.GetNetname() != expected_net)
                or any(not pad.IsOnLayer(layer) or pad.GetShape(layer) != expected_shape
                       for layer in (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu))):
            header_end_errors.append(f'{ref}.{number}')
check('Header pins 1 through 11 use round lands and ground pin 12 uses a square land on all four layers',
      not header_end_errors, header_end_errors)
check('Headers are mounted on the back with pin 1 toward the antenna and 2 mm pitch',
      all(fps[ref].GetLayer()==pcb.B_Cu and len(d['numbered_pad_positions_mm'])==12
          and all(math.isclose(c[0],a[0],abs_tol=.001) and math.isclose(c[1]-a[1],2,abs_tol=.001)
                  for a,c in zip(d['numbered_pad_positions_mm'],d['numbered_pad_positions_mm'][1:]))
          for ref,d in header_geometry.items()),header_geometry)
back_text=[item for item in b.GetDrawings() if isinstance(item,pcb.PCB_TEXT)
           and item.GetLayer()==pcb.B_SilkS and item.GetParentGroup() is None]
header_ink=[(text,text.GetEffectiveShape(pcb.B_SilkS).BBox()) for text in back_text]
short_names={'GND':'G','+3V3':'3V3','+5V':'5V','U0TXD':'TX','U0RXD':'RX','GPIO9_BOOT':'9'}
pin_label_errors=[]
expected_legends={pcb.F_SilkS:collections.Counter(['RST','BOOT']),
                  pcb.B_SilkS:collections.Counter(['USB','C6 PICO','REV B'])}
for ref,direction in [('J2',1),('J3',-1)]:
    for pad in fps[ref].Pads():
        if not pad.GetNumber():continue
        at=pad.GetPosition()
        net=pad.GetNetname()
        expected_text=short_names.get(net,net.removeprefix('GPIO'))
        expected_legends[pcb.B_SilkS][expected_text]+=1
        row=[text for text,ink in header_ink
             if 0 < direction*(ink.GetCenter().x-at.x) < MM(3.5)
             and abs(ink.GetCenter().y-at.y)<=MM(.01)]
        if (len(row)!=1 or legend_text(row[0])!=expected_text or not row[0].IsMirrored()
                or row[0].GetTextAngle().AsDegrees()%360!=0):
            pin_label_errors.append(dict(pin=f'{ref}.{pad.GetNumber()}',net=net,
                                         expected=expected_text,found=[t.GetText() for t in row]))
check('Back header legends match their pad nets and are centered on all 24 pin rows',
      not pin_label_errors,pin_label_errors)
printed_text=visible_text(b)
actual_legends={layer:collections.Counter(legend_text(t) for t in printed_text if t.GetLayer()==layer)
                for layer in expected_legends}
check('Printed text is limited to controls, header pins, USB, board name and revision',
      actual_legends==expected_legends,
      {pcb.LayerName(layer):dict(counts) for layer,counts in actual_legends.items()})
print_errors=[]
for item in printed_text:
    try:
        ink_height,ink_stroke,gaps=glyph_metrics(b,item)
    except ValueError as error:
        print_errors.append(dict(label=item.GetText(),reason=str(error)))
        continue
    if ink_height<MM(1)-1 or ink_stroke<MM(.15) or any(gap<MM(.15)-1 for gap in gaps):
        print_errors.append(dict(label=item.GetText(),layer=item.GetLayerName(),
                                 height_mm=ink_height/1e6,stroke_mm=ink_stroke/1e6,
                                 minimum_character_spacing_mm=min(gaps)/1e6 if gaps else None))
check('Visible silkscreen text has 1 mm plotted height, 0.15 mm strokes and 0.15 mm inter-character clearance',
      not print_errors,print_errors)
header_column_spacing=point(fps['J3'].GetPosition())[0]-point(fps['J2'].GetPosition())[0]
check('Header column center spacing is 15.5 mm',math.isclose(header_column_spacing,15.5,abs_tol=.001),header_column_spacing)
header_edge_clearances={}
for ref in ['J2','J3']:
    x=point(fps[ref].GetPosition())[0]
    center_gap=min(x-min(p[0] for p in outline_points),max(p[0] for p in outline_points)-x)
    # The library's nominal plastic body is 2.00 mm wide; copper pads are 1.35 mm.
    copper_gap=min(center_gap-pcb.ToMM(pd.GetSize().x)/2 for pd in fps[ref].Pads())
    header_edge_clearances[ref]=dict(center_to_side_mm=round(center_gap,6),
        nominal_body_to_side_mm=round(center_gap-1,6),copper_to_side_mm=round(copper_gap,6))
check('Header nominal bodies and copper pads clear both side edges by 0.25 and 0.575 mm',
      all(d['nominal_body_to_side_mm']>=.25 and d['copper_to_side_mm']>=.575
          for d in header_edge_clearances.values()),header_edge_clearances)
check('Only the reference 2.2 pF / 3 nH / 2.4 pF RF matching network remains',
      fps['C3'].GetValue()=='2.2pF' and fps['L1'].GetValue()=='3.0nH' and fps['C2'].GetValue()=='2.4pF'
      and fps['L1'].GetFPID().GetUniStringLibId()=='Inductor_SMD:L_0201_0603Metric'
      and {'C16','C17','C18','L3','R6','D1'}.isdisjoint(set(fps)|set(components))
      and expected.get(('U1','1'))==expected.get(('C3','1'))==expected.get(('L1','1'))=='RF_CHIP'
      and expected.get(('L1','2'))==expected.get(('C2','1'))==expected.get(('AE1','1'))=='ANT_FEED'
      and expected.get(('C3','2'))==expected.get(('C2','2'))=='GND')
usb_vias={name:[v for v in vias if v.GetNetname()==name] for name in ['USB_D+','USB_D-']}
check('Each USB data net has two matched front/back transitions',all(len(v)==2 for v in usb_vias.values()),{n:len(v) for n,v in usb_vias.items()})
check('USB routing uses only the two outer layers',all(isinstance(t,pcb.PCB_VIA) or t.GetLayer() in [pcb.F_Cu,pcb.B_Cu] for t in b.GetTracks() if t.GetNetname().startswith('USB_')))
check('Antenna is mounted horizontally',math.isclose(fps['AE1'].GetOrientationDegrees()%180,90,abs_tol=.001))
check('Prototype antenna clearance is 18 x 3.8 mm on all copper layers',
      antenna_clearance==[18,3.8] and antenna_zone.GetDoNotAllowZoneFills()
      and all(antenna_zone.IsOnLayer(layer) for layer in [pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.B_Cu]),antenna_clearance)
check('No vias in the antenna clearance',not any(antenna_zone.Outline().Contains(v.GetPosition()) for v in vias))

# Nominal package-body edges, excluding the courtyard and silkscreen stroke.
def body_box(fp,size):
    a=math.radians(fp.GetOrientationDegrees());c=abs(math.cos(a));s=abs(math.sin(a))
    hx=(size[0]*c+size[1]*s)/2;hy=(size[0]*s+size[1]*c)/2;x,y=point(fp.GetPosition())
    return [x-hx,y-hy,x+hx,y+hy]

def box_gap(a,c):
    return math.hypot(max(0,a[0]-c[2],c[0]-a[2]),max(0,a[1]-c[3],c[1]-a[3]))

def bounds(item):
    r=item.GetBoundingBox()
    return [pcb.ToMM(v) for v in [r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom()]]

logo_groups={g.GetName():g for g in b.Groups()}
logo_layers={'LOGO_GEMINI':pcb.F_SilkS,'LOGO_KZL':pcb.F_SilkS}
logo_items={name:list(logo_groups[name].GetItems()) if name in logo_groups else [] for name in logo_layers}
silkscreen_logos={}
for name,items in logo_items.items():
    if items:
        boxes=[bounds(item) for item in items]
        actual_layers=sorted({item.GetLayerName() for item in items})
        silkscreen_logos[name]=dict(layer=', '.join(actual_layers),shapes=len(items),
            bounds_mm=[min(bb[0] for bb in boxes),min(bb[1] for bb in boxes),
                       max(bb[2] for bb in boxes),max(bb[3] for bb in boxes)])
antenna_land_end=max(bounds(pad)[2] for pad in fps['AE1'].Pads())
check('Gemini and Ultraman are separate native front legends to the right of every antenna land',
      set(silkscreen_logos)==set(logo_layers) and all(
          isinstance(item,pcb.PCB_SHAPE) and item.GetLayer()==layer
          for name,layer in logo_layers.items() for item in logo_items[name])
      and all(d['bounds_mm'][0]>antenna_land_end for d in silkscreen_logos.values()),silkscreen_logos)
silk_clearance_mm=project['board']['design_settings']['rules']['min_silk_clearance']
silk_clearance=MM(silk_clearance_mm)
logo_conflicts=sum(gemini_item.GetEffectiveShape().Collide(personal_item.GetEffectiveShape(),silk_clearance)
                   for gemini_item in logo_items['LOGO_GEMINI'] for personal_item in logo_items['LOGO_KZL']
                   if gemini_item.GetLayer()==personal_item.GetLayer())
check('Gemini and personal logo graphics meet silkscreen clearance on shared layers',
      all(logo_items.values()) and logo_conflicts==0,
      dict(minimum_mm=silk_clearance_mm,conflicting_shape_pairs=logo_conflicts))
check('The replaced antenna text labels are absent',not any(
      isinstance(g,pcb.PCB_TEXT) and g.GetLayer()==pcb.F_SilkS and g.GetText() in ['2.4 GHz','NO COPPER']
      for g in b.GetDrawings()))
board_box=[min(q[0] for q in outline_points),min(q[1] for q in outline_points),
           max(q[0] for q in outline_points),max(q[1] for q in outline_points)]
check('Both logos keep at least 0.25 mm from the board edge',len(silkscreen_logos)==2 and all(
      min(d['bounds_mm'][0]-board_box[0],d['bounds_mm'][1]-board_box[1],
          board_box[2]-d['bounds_mm'][2],board_box[3]-d['bounds_mm'][3])>=.25
      for d in silkscreen_logos.values()))

ant_body=body_box(fps['AE1'],(2,5.2));xtal_body=body_box(fps['Y1'],(2,1.6))
body_gap=box_gap(ant_body,xtal_body)
clock_pin_gap=min(box_gap(bounds(pd),xtal_body) for pd in fps['U1'].Pads() if pd.GetNumber() in ['30','31'])
check('Antenna-to-crystal body gap meets the 8.5 mm project target',body_gap>=8.5,round(body_gap,6))
check('Crystal body clears MCU clock-pin land edges by at least 2.4 mm',clock_pin_gap>=2.4,round(clock_pin_gap,6))
check('Crystal and load capacitors are on the front beside the MCU',
      all(fps[r].GetLayer()==pcb.F_Cu for r in ['Y1','C4','C5'])
      and abs(point(fps['Y1'].GetPosition())[1]-point(fps['U1'].GetPosition())[1])<=.5)
isolation=next((z for z in b.Zones() if z.GetZoneName()=='XTAL_REFERENCE'),None)
band=bounds(isolation) if isolation else None
band_vias=[v for v in vias if isolation and isolation.Outline().Contains(v.GetPosition())]
check('Crystal underside excludes routing and pads on the back and both inner layers',
      isolation is not None and band==[114.45,115.65,116.85,118.15]
      and isolation.GetDoNotAllowTracks() and isolation.GetDoNotAllowPads()
      and not isolation.GetDoNotAllowZoneFills()
      and not isolation.IsOnLayer(pcb.F_Cu)
      and all(isolation.IsOnLayer(l) for l in [pcb.In1_Cu,pcb.In2_Cu,pcb.B_Cu]),band)
ground_returns={}
for ref,num in [('Y1','2'),('Y1','4'),('C4','2'),('C5','2')]:
    pd=next(pd for pd in fps[ref].Pads() if pd.GetNumber()==num)
    ground_returns[ref+'.'+num]=round(min(math.dist(point(pd.GetPosition()),point(v.GetPosition())) for v in vias if v.GetNetname()=='GND'),6)
check('Crystal and load-capacitor ground pads have a ground via within 1 mm',all(d<=1 for d in ground_returns.values()),ground_returns)
check('No signal vias enter the crystal reference area',isolation is not None and all(v.GetNetname()=='GND' for v in band_vias))
l2_ground=pcb.SHAPE_POLY_SET()
for z in b.Zones():
    if not z.GetIsRuleArea() and z.GetNetname()=='GND' and z.IsOnLayer(pcb.In1_Cu):
        l2_ground.BooleanAdd(z.GetFilledPolysList(pcb.In1_Cu))

def uncovered_ground_area(box):
    region=pcb.SHAPE_POLY_SET();region.NewOutline()
    for x,y in [(box[0],box[1]),(box[2],box[1]),(box[2],box[3]),(box[0],box[3])]:region.Append(MM(x),MM(y))
    region.BooleanSubtract(l2_ground)
    return region.Area()/1e12

band_uncovered=uncovered_ground_area([band[0]+.15,band[1]+.15,band[2]-.15,band[3]-.15]) if band else None
body_uncovered=uncovered_ground_area(xtal_body)
check('L2 ground fully covers the crystal reference area interior',band_uncovered==0,band_uncovered)
check('L2 ground fully covers the crystal body projection',body_uncovered==0,body_uncovered)
crystal_isolation=dict(antenna_body_bounds_mm=ant_body,crystal_body_bounds_mm=xtal_body,
    body_clearance_mm=round(body_gap,6),clock_pin_land_to_body_mm=round(clock_pin_gap,6),
    reference_area_bounds_mm=band,nearest_ground_via_distances_mm=ground_returns,
    l2_uncovered_reference_mm2=band_uncovered,l2_uncovered_crystal_mm2=body_uncovered,
    clock_copper_total_mm=round(sum(pcb.ToMM(t.GetLength()) for t in b.GetTracks() if t.GetNetname() in ['XTAL_P','XTAL_N','XTAL_LOAD_P'] and not isinstance(t,pcb.PCB_VIA)),6),
    body_clearance_target_mm=8.5,target_note='The 8.5 mm antenna separation target is a project choice, not a manufacturer guarantee')
rules=project['board']['design_settings']['rules']
# Check the copper land separately from exposed solder-mask and paste apertures.
# U1.33 has full 3.6 x 3.6 mm F.Cu/F.Mask exposure with a 3 x 3 thermal via array
# (open on F.Mask inside the EPAD, tented/plugged on B.Mask) and a 3 x 3 paste grid.
vippo = []
mask_violations = []
thermal_ids = {v.m_Uuid.AsString() for v in epad}
thermal_back_gaps = []
mask_openings = []
copper_lands = []
for ref, footprint in fps.items():
    for pad in footprint.Pads():
        if pad.GetAttribute() == pcb.PAD_ATTRIB_SMD and pad.IsOnCopperLayer() and pad.GetNumber():
            copper_lands.append((ref, pad, pad.GetEffectiveShape(footprint.GetLayer())))
        for mask, copper in [(pcb.F_Mask, pcb.F_Cu), (pcb.B_Mask, pcb.B_Cu)]:
            if pad.IsOnLayer(mask):
                margin = pad.GetSolderMaskExpansion(copper)
                mask_openings.append((ref, pad, mask, pad.GetEffectivePolygon(copper if pad.IsOnLayer(copper) else mask), margin))

for via in vias:
    position = via.GetPosition()
    hole_radius = via.GetDrill() // 2
    for ref, pad, shape in copper_lands:
        if shape.Collide(position, hole_radius):
            vippo.append(dict(reference=ref, pad=pad.GetNumber(), net=via.GetNetname(),
                              x_mm=point(position)[0], y_mm=point(position)[1],
                              drill_mm=pcb.ToMM(via.GetDrill()), diameter_mm=pcb.ToMM(via.GetWidth(pcb.F_Cu))))
    thermal = via.m_Uuid.AsString() in thermal_ids
    min_back_gap = math.inf
    for ref, pad, mask, opening, margin in mask_openings:
        if thermal and ref == 'U1' and pad.GetNumber() == '33' and mask == pcb.F_Mask:
            continue
        # Polygon geometry is in nm. A point inside the aperture has no clearance.
        dist = 0 if opening.Contains(position) else math.sqrt(opening.SquaredDistanceToSeg(pcb.SEG(position, position)))
        gap = (dist - hole_radius - margin) / 1e6
        if thermal and mask == pcb.B_Mask:
            min_back_gap = min(min_back_gap, gap)
        if gap < .10 - .000002:
            mask_violations.append(dict(reference=ref, pad=pad.GetNumber(), layer=pcb.LayerName(mask),
                                        via_net=via.GetNetname(), position_mm=point(position), gap_mm=round(gap, 6)))
    if thermal:
        thermal_back_gaps.append(min_back_gap)

check('All non-thermal via holes clear both mask layers (>=0.10 mm) and thermal vias clear B.Mask',
      not mask_violations, mask_violations)
center = point(fps['U1'].GetPosition())
angle = math.radians(fps['U1'].GetOrientationDegrees())
cs, sn = math.cos(angle), math.sin(angle)
pitch = .55
expected_array = [(center[0]+cs*x+sn*y, center[1]-sn*x+cs*y)
                  for x in (-pitch, 0, pitch) for y in (-pitch, 0, pitch)]
actual_array = [point(v.GetPosition()) for v in epad]
array_matches = len(actual_array) == 9 and all(
    any(math.dist(target, actual) < .000002 for actual in actual_array) for target in expected_array)
check('Only the nine U1.33 ground vias intersect SMD copper, on a 0.55 mm grid',
      array_matches and len(vippo) == 9 and all((r['reference'], r['pad'], r['net']) == ('U1', '33', 'GND') for r in vippo),
      actual_array)
settings = b.GetDesignSettings()
non_thermal_tented = all(v.GetFrontTentingMode() == v.GetBackTentingMode() == pcb.TENTING_MODE_TENTED
                         for v in vias if v.m_Uuid.AsString() not in thermal_ids)
thermal_back_tented = all(v.GetBackTentingMode() == pcb.TENTING_MODE_TENTED for v in epad)
filled_capped = [point(v.GetPosition()) for v in vias if v.GetFillingMode() == pcb.FILLING_MODE_FILLED
                 or v.GetCappingMode() == pcb.CAPPING_MODE_CAPPED]
check('Non-thermal vias are double-sided tented and thermal vias are back-tented with no resin/copper caps',
      non_thermal_tented and thermal_back_tented and not filled_capped
      and settings.m_PlugViasBack and not settings.m_FillVias and not settings.m_CapVias)
via_errors = [point(v.GetPosition()) for v in vias if v.GetViaType() != pcb.VIATYPE_THROUGH or v.GetDrill() != MM(.30)
              or any(v.GetWidth(layer) != MM(.40) for layer in (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu))]
check('Every through via and routing class uses 0.30 mm drill and 0.40 mm copper',
      bool(vias) and not via_errors and all(c['via_drill'] == .30 and c['via_diameter'] == .40 for c in netclasses.values()),
      via_errors)
u1_epad_pad = fps['U1'].FindPadByNumber('33')
extra_u1_mask = [pd for pd in fps['U1'].Pads() if not pd.GetNumber() and pd.IsOnLayer(pcb.F_Mask)]
check('U1.33 exposes the full 3.6 x 3.6 mm thermal pad on F.Cu and F.Mask',
      u1_epad_pad is not None and u1_epad_pad.IsOnLayer(pcb.F_Cu) and u1_epad_pad.IsOnLayer(pcb.F_Mask)
      and u1_epad_pad.GetSize() == xy(3.6, 3.6) and not extra_u1_mask
      and len(thermal_back_gaps) == 9 and min(thermal_back_gaps) >= .30,
      dict(size_mm=[pcb.ToMM(u1_epad_pad.GetSizeX()), pcb.ToMM(u1_epad_pad.GetSizeY())],
           extra_mask_pads=len(extra_u1_mask),
           min_thermal_back_mask_gap_mm=round(min(thermal_back_gaps), 6) if thermal_back_gaps else None))
paste_windows = [pd for pd in fps['U1'].Pads() if not pd.GetNumber() and pd.IsOnLayer(pcb.F_Paste)]
paste_shapes = [pd.GetEffectivePolygon(pcb.F_Paste) for pd in paste_windows]
paste_area = sum(shape.Area() for shape in paste_shapes)
paste_fraction = paste_area / epad_outline.Area()
check('U1 has a 3x3 paste grid covering 50–60% of the 3.6 x 3.6 mm thermal pad',
      len(paste_windows) == 9 and .50 <= paste_fraction <= .60
      and all(pd.GetSolderPasteMargin(pcb.F_Cu) == pcb.VECTOR2I(0,0) for pd in paste_windows),
      dict(windows=len(paste_windows), coverage=round(paste_fraction, 5)))
thermal_gaps = thermal_back_gaps
# Keep the existing CSV name and columns for readers that locate holes within SMD copper.
with (OUTPUT/'via-in-pad.csv').open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['reference','pad','net','x_mm','y_mm','drill_mm','diameter_mm'],lineterminator='\n')
    w.writeheader()
    w.writerows(sorted(vippo, key=lambda r: (r['y_mm'], r['x_mm'])))

# Shortest copper path through the series resistors, with explicit layer nodes.
# Vias connect F/B with the nominal board thickness; same-XY traces on separate
# layers do not connect without a via or a plated pad.
graph={}
def key(x,y,net,layer):return (round(x,3),round(y,3),net,layer)
def edge(a,c,w):
    graph.setdefault(a,[]).append((c,w));graph.setdefault(c,[]).append((a,w))
all_usb=['USB_D+','USB_D-']
for net in all_usb+['V3A','RF_CHIP','ANT_FEED']:
    net_vias=[v for v in vias if v.GetNetname()==net]
    for layer in [pcb.F_Cu,pcb.B_Cu]:
        tracks=[t for t in b.GetTracks() if t.GetNetname()==net and not isinstance(t,pcb.PCB_VIA) and t.GetLayer()==layer]
        points={point(t.GetStart()) for t in tracks}|{point(t.GetEnd()) for t in tracks}|{point(v.GetPosition()) for v in net_vias}
        for t in tracks:
            a=point(t.GetStart());c=point(t.GetEnd());dx,dy=c[0]-a[0],c[1]-a[1];length=math.hypot(dx,dy)
            if length<1e-8:continue
            chain=[]
            for pt in points:
                u=((pt[0]-a[0])*dx+(pt[1]-a[1])*dy)/(length*length)
                dist=math.hypot(pt[0]-a[0]-u*dx,pt[1]-a[1]-u*dy)
                if -.0005<=u<=1.0005 and dist<.001:chain.append((u,pt))
            chain.sort()
            for (_,pa),(_,pc) in zip(chain,chain[1:]):edge(key(*pa,net,layer),key(*pc,net,layer),math.dist(pa,pc))
        for ref,f in fps.items():
            for pd in f.Pads():
                if pd.GetNetname()!=net or not pd.GetNumber() or not pd.IsOnLayer(layer):continue
                for pp in points:
                    if pd.GetEffectiveShape(layer).Collide(xy(*pp),MM(.001)):
                        edge((ref,pd.GetNumber()),key(*pp,net,layer),math.dist(point(pd.GetPosition()),pp))
    for v in net_vias:
        q=point(v.GetPosition())
        edge(key(*q,net,pcb.F_Cu),key(*q,net,pcb.B_Cu),pcb.ToMM(b.GetDesignSettings().GetBoardThickness()))
def shortest(a,c):
    serial=itertools.count();q=[(0,next(serial),a)];cost={a:0}
    while q:
        dist,_,n=heapq.heappop(q)
        if n==c:return round(dist,4)
        if dist!=cost[n]:continue
        for nn,w in graph.get(n,[]):
            nd=dist+w
            if nd<cost.get(nn,math.inf):cost[nn]=nd;heapq.heappush(q,(nd,next(serial),nn))
    return None

rf_pins=[('U1','1'),('L1','1'),('L1','2'),('AE1','1')]
rf_points=[point(fps[ref].FindPadByNumber(pin).GetPosition()) for ref,pin in rf_pins]
rf_sections=[shortest(rf_pins[i],rf_pins[i+1]) for i in (0,2)]
rf_shunts=[shortest(('L1','1'),('C3','1')),shortest(('L1','2'),('C2','1'))]
mcu_to_c3=shortest(('U1','1'),('C3','1'))
antenna_landing=shortest(('C2','1'),('AE1','1'))
gnd_vias_list=[v for v in vias if v.GetNetname()=='GND']
c3_gnd_pt=point(fps['C3'].FindPadByNumber('2').GetPosition())
c2_gnd_pt=point(fps['C2'].FindPadByNumber('2').GetPosition())
c3_nearest_via=min(gnd_vias_list,key=lambda v:math.dist(c3_gnd_pt,point(v.GetPosition())))
c2_nearest_via=min(gnd_vias_list,key=lambda v:math.dist(c2_gnd_pt,point(v.GetPosition())))
c3_gnd_dist=round(math.dist(c3_gnd_pt,point(c3_nearest_via.GetPosition())),4)
c2_gnd_dist=round(math.dist(c2_gnd_pt,point(c2_nearest_via.GetPosition())),4)
rf_feed=dict(main_copper_mm=round(sum(rf_sections),4) if None not in rf_sections else None,
             mcu_to_inductor_mm=rf_sections[0],inductor_to_antenna_mm=rf_sections[1],
             mcu_to_C3_mm=mcu_to_c3,inductor_to_C3_mm=rf_shunts[0],
             inductor_to_C2_mm=rf_shunts[1],C2_to_antenna_mm=antenna_landing,
             C3_gnd_via_mm=c3_gnd_dist,C2_gnd_via_mm=c2_gnd_dist,
             distinct_shunt_gnd_vias=c3_nearest_via.m_Uuid!=c2_nearest_via.m_Uuid)
check('Left-hand antenna faces a zero-stub inline Pi-network (U1.1->C3->L1->C2->AE1.1) with dedicated shunt GND vias',
      math.isclose(fps['U1'].GetOrientationDegrees(),-45,abs_tol=.001)
      and math.isclose(fps['AE1'].GetOrientationDegrees(),-90,abs_tol=.001)
      and ant_body[2]<xtal_body[0] and rf_points[3][0]>point(fps['AE1'].GetPosition())[0]
      and body_gap>=5.2 and None not in rf_sections and None not in rf_shunts
      and mcu_to_c3 is not None and antenna_landing is not None
      and math.isclose(rf_sections[0],math.dist(rf_points[0],rf_points[1]),abs_tol=.001)
      and math.isclose(rf_sections[0],mcu_to_c3+rf_shunts[0],abs_tol=.002)
      and math.isclose(rf_sections[1],rf_shunts[1]+antenna_landing,abs_tol=.002)
      and c3_gnd_dist<=0.60 and c2_gnd_dist<=0.60 and c3_nearest_via.m_Uuid!=c2_nearest_via.m_Uuid
      and sum(rf_sections)<=5.05,rf_feed)
usb={side:{'D+_mm':shortest(('U1','17'),('J1',side+'6')),
           'D-_mm':shortest(('U1','16'),('J1',side+'7'))} for side in ['A','B']}
for values in usb.values():
    values['skew_mm']=round(abs(values['D+_mm']-values['D-_mm']),4) if all(v is not None for v in values.values()) else None
usb_direct = all(expected.get(('U1',pin))==net and fps['U1'].FindPadByNumber(pin).GetNetname()==net
                 for pin,net in [('16','USB_D-'),('17','USB_D+')])
usb_removed = {'R12','R13','C27','C28'}.isdisjoint(set(fps)|set(components))
usb_old_nets_absent = all(not name.startswith('USB_MCU_') for name in expected.values()) and all(
    not t.GetNetname().startswith('USB_MCU_') for t in b.GetTracks())
check('Both USB-C orientations connect directly to the MCU without the removed USB R/C parts',
      usb_direct and usb_removed and usb_old_nets_absent
      and all(v is not None for values in usb.values() for v in values.values()),usb)
rf_supply_paths={ref+'.'+pin:shortest(('L2','2'),(ref,pin))
                 for ref,pin in [('U1','2'),('U1','3'),('C11','1'),('C19','1'),('C20','1')]}
rf_supply_filter=dict(side=pcb.LayerName(fps['L2'].GetLayer()),position_mm=point(fps['L2'].GetPosition()),
                      output_paths_mm=rf_supply_paths,
                      output_vias=sum(v.GetNetname()=='V3A' for v in vias),
                      length_method='Copper centerline plus nominal via barrel; excludes component internals')
check('L2 is on the back with continuous filtered supply paths and C11 on the front',
      fps['L2'].GetLayer()==pcb.B_Cu and fps['C11'].GetLayer()==pcb.F_Cu
      and expected.get(('L2','1'))=='+3V3' and expected.get(('L2','2'))=='V3A'
      and all(value is not None for value in rf_supply_paths.values()),rf_supply_filter)
erc=json.loads((OUTPUT/'erc.json').read_text(encoding='utf-8'))
drc=json.loads((OUTPUT/'drc-final.json').read_text(encoding='utf-8'))
erc_count=sum(len(s['violations'])for s in erc['sheets'])
check('KiCad ERC has no errors or warnings',erc_count==0,erc_count)
check('KiCad DRC has no violations',len(drc['violations'])==0,len(drc['violations']))
check('KiCad PCB has no unconnected items',len(drc['unconnected_items'])==0,len(drc['unconnected_items']))
check('KiCad schematic parity report has no mismatches',drc.get('schematic_parity')==[],drc.get('schematic_parity'))
result=dict(checks=checks,all_passed=all(x['passed']for x in checks),footprints=len(fps),
            populated=sum(not f.IsDNP()for f in fps.values()),tracks=sum(not isinstance(t,pcb.PCB_VIA)for t in b.GetTracks()),
            vias=len(vias),via_in_pad_entries=len(vippo),dimensions_mm=dimensions,nominal_thickness_mm=pcb.ToMM(b.GetDesignSettings().GetBoardThickness()),
            antenna_clearance_mm=antenna_clearance,antenna_orientation_degrees=fps['AE1'].GetOrientationDegrees(),
            antenna_end_copper=end_copper,rf_feed=rf_feed,
            crystal_isolation=crystal_isolation,silkscreen_logos=silkscreen_logos,
            component_sides={r:pcb.LayerName(fps[r].GetLayer()) for r in ['U1','L2','D4','SW1','SW2','J2','J3','Y1','C4','C5','D7','R20','R15'] if r in fps},
            rf_supply_filter=rf_supply_filter,
            header_geometry=header_geometry,header_column_spacing_mm=round(header_column_spacing,6),
            header_edge_clearances_mm=header_edge_clearances,
            antenna_center_x_mm=point(fps['AE1'].GetPosition())[0],
            usb_length_method='Copper centerline plus nominal via barrel; excludes device internals and cable',
            copper_layers=4,usb_path_lengths=usb,fabrication_rules=rules,track_width_policy=width_policy,power_passive_references=sorted(power_passives),
            power_passive_footprints=power_passive_footprints,
            resistor_capacitor_footprints=passive_footprints,schematic_wiring=wiring_audit,
            board_sha256=hashlib.sha256(BOARD_FILE.read_bytes()).hexdigest(),
            project_sha256=hashlib.sha256(PROJECT_FILE.read_bytes()).hexdigest(),
            custom_rules_sha256=hashlib.sha256(BOARD_FILE.with_suffix('.kicad_dru').read_bytes()).hexdigest(),
            nonthermal_hole_to_mask_minimum_mm=.1,retained_filled_capped_vias=len(filled_capped),
            tented_thermal_vias=len(epad),thermal_hole_to_mask_minimum_mm=round(min(thermal_gaps),6) if thermal_gaps else None,
            erc_kicad_version=erc.get('kicad_version'),drc_kicad_version=drc.get('kicad_version'),
            limitations=[f'Axial end copper and {antenna_clearance[0]:g} x {antenna_clearance[1]:g} mm antenna clearance deviate from the manufacturer reference. RF performance is unmeasured.',
                         'RF matching values and antenna efficiency require hardware tuning',
                         'Nominal RF/USB impedance requires manufacturer stackup confirmation',
                         'Thermal vias use standard ink under the MCU mask. Solder coverage and thermal performance await hardware tests.'])
(OUTPUT/'qa.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({k:result[k]for k in ['all_passed','footprints','populated','tracks','vias','via_in_pad_entries','usb_path_lengths']},indent=2))
for c in checks:
    if not c['passed']:print('FAILED',c)
if not result['all_passed']:raise SystemExit(1)
