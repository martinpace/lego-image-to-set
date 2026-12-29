import json
from pathlib import Path
from facades import radial

class Fixture:
    """Two rows of two dark panes in the same calibration frame, no real image."""
    width,height=350,280
    def __init__(self,grooves=False):self.grooves=grooves
    def convert(self,mode):return self
    def getpixel(self,pt):
        x,y=pt
        if 141<=x<213 and 109<=y<155:
            if self.grooves:return 30 if x%8<2 else 145
            if (152<=x<166 or 182<=x<196) and (115<=y<125 or 135<=y<145):return 30
        if x<150 and 150<y<205:return 50
        return 145

def control():
    return radial(Fixture(),json.loads(Path("refinery-view.json").read_text()))


