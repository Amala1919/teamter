"""Where this car's working files go. Everything under modeling/work/ is gitignored.

MODEL_WORK  another folder for the parts, meshes and pictures
DRAWING     the four-view drawing (only the overlay check reads it)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = os.path.basename(HERE)
W = os.path.join(os.path.abspath(os.environ.get('MODEL_WORK') or os.path.join(HERE, '..', 'work', NAME)), '')
P = os.path.join(W, 'project', '')   # Partdown part files
S = os.path.join(W, 'stl', '')       # one mesh per part
V = os.path.join(W, 'ov', '')        # check pictures
DRAWING = os.environ.get('DRAWING') or os.path.join(HERE, '..', 'drawings', NAME + '.jpg')
for d in (P, S, V):
    os.makedirs(d, exist_ok=True)
