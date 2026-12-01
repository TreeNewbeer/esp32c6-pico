"""Generate dimension-only VRML fallbacks for two unavailable library models."""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'libs/preview_models'

def number(value):return f'{value/2.54:.7f}'
def box(center,size,color):
    pos=' '.join(number(v) for v in center)
    dims=' '.join(number(v) for v in size)
    rgb=' '.join(str(v) for v in color)
    return f'Transform {{ translation {pos} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {rgb} }} }} geometry Box {{ size {dims} }} }} ] }}\n'

def main():
    OUT.mkdir(exist_ok=True)
    metal=(.67,.69,.72)
    qfn=['#VRML V2.0 utf8\n# ESP32-C6FH4 nominal 5 x 5 x 0.85 mm envelope. Preview only.\n',
         '# Source: https://documentation.espressif.com/esp32-c6_datasheet_en.pdf figure 7-2.\n',
         box((0,0,.45),(5,5,.80),(.075,.075,.080)),
         box((0,0,.025),(3.7,3.7,.05),metal)]
    for n in range(8):
        offset=1.75-.5*n
        qfn.extend([box((-2.3,offset,.075),(.4,.25,.15),metal),
                    box((2.3,offset,.075),(.4,.25,.15),metal),
                    box((offset,-2.3,.075),(.25,.4,.15),metal),
                    box((offset,2.3,.075),(.25,.4,.15),metal)])
    qfn.append(box((-2.05,1.75,.851),(.18,.18,.002),(.55,.55,.55)))
    (OUT/'ESP32-C6FH4-preview.wrl').write_text(''.join(qfn),encoding='utf-8',newline='\n')

    led=['#VRML V2.0 utf8\n# WS2812B-2020 nominal 2.2 x 2.0 x 0.84 mm terminal envelope. Preview only.\n',
         '# Source: https://cdn-shop.adafruit.com/product-files/4684/4684_WS2812B-2020_V1.3_EN.pdf page 2.\n',
         '# Die positions and colors are schematic, not manufacturing or photometric data.\n',
         box((0,0,.14),(2.2,2,.28),(.88,.88,.84)),
         box((0,0,.56),(1.45,1.9,.56),(.96,.94,.82))]
    for x in [-.75,.75]:
        for y in [-.5,.5]:led.append(box((x,y,.025),(.7,.7,.05),metal))
    led.append(box((0,.35,.8405),(.44,.5,.001),(.16,.17,.16)))
    for x,color in [(-.28,(.65,.18,.15)),(0,(.2,.55,.22)),(.28,(.15,.26,.66))]:
        led.append(box((x,-.37,.8405),(.16,.16,.001),color))
    led.append(box((-.97,.78,.281),(.16,.20,.002),(.25,.25,.24)))
    (OUT/'WS2812B-2020-preview.wrl').write_text(''.join(led),encoding='utf-8',newline='\n')
    print('Generated two nominal package preview models.')

if __name__=='__main__':main()
