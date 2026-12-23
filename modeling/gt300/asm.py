import glob,os,re
from paths import P
MIR=['hood_side','hood_louvre','hood_pin_1','hood_pin_2','hood_pin_3','front_fender','front_fender_lower','fender_return','front_bumper_purple','front_bumper_green','front_bumper_side','canard','side_intake','grille_post',
 'headlamp_cover','headlamp_ring','headlamp_lens','headlamp_small','door','door_lower','door_handle','door_paddle','quarter','quarter_green','quarter_purple_front','quarter_purple_rear','quarter_inlet','side_vent','sill','sill_strip',
 'cabin_frame','window_trim','side_glass','quarter_window','rear_bumper_purple','tail_lamp','tail_lamp_lens','tail_lamp_bright','rear_outlet','diffuser_end','wing_stay','wing_end','mirror_housing','mirror_glass','mirror_arm','front_wheel_well','rear_wheel_well','side_liner','belt_liner','quarter_liner']
WH=['front_tire','rear_tire','rim','center_nut','brake']
FY,RY,AZ=-1225,1225,328
def names(): return sorted(os.path.basename(f)[:-9] for f in glob.glob(P+'*.part.txt'))
def uses():
    """(instance, part, mirrored, offset)"""
    U=[]
    for n in names():
        if n in WH: continue
        if n in MIR: U+= [(n+'_l',n,False,(0,0,0)),(n+'_r',n,True,(0,0,0))]
        else: U.append((n,n,False,(0,0,0)))
    have=names()
    for e,y in (('front',FY),('rear',RY)):
        for d,m in (('l',False),('r',True)):
            for w in WH:
                if w not in have or (w.endswith('_tire') and w!=e+'_tire'): continue
                b='tire' if w.endswith('_tire') else w; U.append(('%s_%s_%s'%(b,e,d),w,m,(0,y,AZ)))
    return U
def write():
    title='GT300レースカー 3Dモデル'; U=uses()
    s='partdown 2\n// Exterior model traced from the four-view drawing. Front is toward -Y, up is +Z.\nassembly "%s" {\n  // axle centres\n'%title
    for e,y in (('front',FY),('rear',RY)):
        s+='  frame %s_axle = place(origin: [0, %d, %d], z: [0, 0, 1], x: [1, 0, 0])\n  frame %s_axle_mirror = place(origin: [0, %d, %d], z: [0, 0, 1], x: [-1, 0, 0])\n'%(e,y,AZ,e,y,AZ)
        s+=''.join('  frame %s_hub%s = place(origin: [0, %d, %d], z: [%d, 0, 0], x: [0, 1, 0])\n'%(e,m,y,AZ,k) for m,k in (('',1),('_mirror',-1)))
    s+='  // the same place for mirrored parts, whose x axis points the other way\n  frame mirror_side = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])\n\n'
    for i,p,m,o in U:
        q=', mirror: yz' if m else ''; w=p in WH; e='front' if '_front_' in i else 'rear'; d=i[-1]
        s+='  use %s = part("%s.part"%s)\n'%(i,p,q)
        if not w: s+='  joint %s_seat = fixed(%s, %s.seat, same_way: true)\n'%(i,'mirror_side' if m else 'world',i)
        elif i.startswith('tire'): s+='  joint wheel_%s_%s = revolute(%s_hub%s, %s.axle, same_way: true)\n'%(e,d,e,'_mirror' if m else '',i)
        elif p=='brake': s+='  joint %s_seat = fixed(%s_axle%s, %s.seat, same_way: true)\n'%(i,e,'_mirror' if m else '',i)
        else: s+='  joint %s_seat = fixed(tire_%s_%s.axle, %s.axle, same_way: true)\n'%(i,e,d,i)
    open(P+'main.asm.txt','w').write(s+'}\n')
if __name__=='__main__': write(); print(len(uses()),'parts placed')
