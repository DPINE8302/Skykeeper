from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
clean();import_model(1);stage_lights();wire();render('wire1',dist=3.13,w=624,h=680)
