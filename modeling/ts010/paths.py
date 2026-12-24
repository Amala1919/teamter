"""Where this car's working files go. Everything under modeling/work/ is gitignored.

MODEL_WORK  another folder for the parts, meshes and pictures
PHOTOS      folder with the reference photographs (photos.py and compare.py read it)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); NAME = os.path.basename(HERE); sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
W = os.path.join(os.path.abspath(os.environ.get('MODEL_WORK') or os.path.join(HERE, '..', 'work', NAME)), '')
V = os.path.join(W, 'ov', ''); PHOTOS = os.environ.get('PHOTOS') or os.path.join(HERE, '..', 'drawings', NAME)
os.makedirs(V, exist_ok=True)
FILE, MAT = 'TOYOTA_TS010', 'TS010'       # model and folder name, prefix of the materials
