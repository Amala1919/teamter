"""Outlines of everything built in the upper precinct -> out/keep_built.json, read by nature/place.py: no stems inside; `shrubs` = sides where bushes may touch the wall"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from fi import OUT
K=[dict(name='inner square',pts=[(256.9,-60.6),(257.2,-59.2),(277.6,-59.4),(277.8,-79),(275.7,-88.7),(259,-88.3),(250.2,-76.3),(249.4,-67.6),(249.6,-61),(252.8,-60.4),(252.4,-49),(256.9,-49)],margin=.3,shrubs='behind the walls in the north and east'),
 dict(name='tamayama',pts=[(98.6,30.3),(111.3,30.3),(111.3,37.2),(98.6,37.2)],margin=.3,shrubs='north, south and east side'),
 dict(name='small shrines on the terrace',pts=[(86.2,42.2),(99.8,42.2),(99.8,46.6),(86.2,46.6)],margin=.2,shrubs='north side'),
 dict(name='okumiya',pts=[(119.2,12.3),(130.5,12.3),(130.5,23.1),(119.2,23.1)],margin=.8,shrubs='none, gravel all round; from 1.5 m behind the east side'),
 dict(name='byakko shrine',pts=[(119.8,24.0),(129.2,24.0),(129.2,30.6),(119.8,30.6)],margin=.3,shrubs='north and east side'),
 dict(name='forecourt of okumiya and byakko',pts=[(115.6,11.6),(119.4,11.6),(119.4,30.6),(116.0,30.6),(115.6,25.6)],margin=.2,shrubs='none; gravel, lanterns, lamp, great torii'),
 dict(name='terrace floor',pts=[(93.2,28.6),(101.8,18.1),(101.8,25.4),(98.8,30.3),(98.8,42.2),(93.2,42.2)],margin=.1,shrubs='along the west edge north of the stairs only'),
 dict(name='stairs behind the halls',pts=[(71.6,28.9),(93.2,28.9),(93.2,37.8),(71.6,37.8)],margin=.1,shrubs='both long sides, above the side walls'),
 dict(name='stairs of the hill',pts=[(101.8,18.1),(115.8,18.1),(115.8,25.4),(101.8,25.4)],margin=.1,shrubs='both long sides, above the side walls')]
if __name__=='__main__': json.dump(K,open(OUT+'/keep_built.json','w'),indent=0); print('outlines',len(K))
