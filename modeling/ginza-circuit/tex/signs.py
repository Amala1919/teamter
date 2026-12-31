"""python3 signs.py [sheet ...] [--only item,item]   draws the sign sheets"""
import sys, sheet
import signs_shop
for m in ('signs_road', 'signs_race', 'signs_ads'):
    try: __import__(m)
    except ModuleNotFoundError as e: print('missing', e)
SIZE = dict(shop=(4096, 4096), road=(4096, 2048), race=(4096, 4096), ads=(4096, 4096)); Q = dict(shop=88, road=90, race=88, ads=86); BG = dict(shop='#1a1816', road='#888888', race='#1a1a1c', ads='#101010')
if __name__ == '__main__':
    a = sys.argv[1:]; only = None
    if '--only' in a: i = a.index('--only'); only = a[i+1].split(','); a = a[:i]
    for s in a or list(sheet.ITEMS): sheet.build(s, *SIZE[s], BG[s], only, Q[s])
