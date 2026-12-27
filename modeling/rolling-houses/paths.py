import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
W = os.environ.get('MODEL_WORK', os.path.join(HERE, '..', 'work'))+'/rolling-houses/'; V = W+'ov/'; os.makedirs(V, exist_ok=True)
FILE = 'ROLLING_HOUSES'; MAT = 'RH'
FONT = W+'font/YujiSyuku-Regular.ttf'      # Yuji Syuku, SIL Open Font License, https://github.com/google/fonts/tree/main/ofl/yujisyuku
