"""work folder of this course, tools of ../../ginza-circuit/tex"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); os.environ['GINZA_WORK'] = os.path.normpath(os.path.join(H, '..', '..', 'work', 'iroha-circuit')); sys.path.insert(1, os.path.normpath(os.path.join(H, '..', '..', 'ginza-circuit', 'tex')))
from PIL import ImageFile; ImageFile.MAXBLOCK = 2**25      # room for busy pictures
