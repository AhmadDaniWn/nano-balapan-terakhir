import json
def G(**k): d=dict(preset="GALIH",tas=None,polos=1); d.update(k); return d
K={"Nano":G(wajah="KEVIN",rambut="belah_tengah",warna_rambut="#141114",baju="#1d1f27",celana="#2f4a73",kulit="#d99e74",sepatu="#202024"),
"Riko":G(rambut="undercut",warna_rambut="#2a150f",baju="#a3202b",celana="#24252b",kulit="#c98e66",sepatu="#e8e4da",wajah={"mata":"tajam"}),
"Dika":G(wajah="KEVIN",rambut="undercut",warna_rambut="#17120f",baju="#5f86a3",celana="#4b4438",kulit="#b9815a"),
"Polisi":G(rambut="undercut",baju="#b59664",celana="#4a3324",kulit="#bd8a62",sepatu="#111114"),
"Warga":G(rambut="belah_tengah",baju="#4f7a55",celana="#33343c")}
MR,MN='#a3121f','#17181d'
C={'Riko':'#ff8a80','Nano':'#ffd166','Dika':'#8fd3ff','Polisi':'#d9c08a','Ibu':'#ffb3d1','Narasi Nano':'#ffd166','Narator':'#ffffff'}
S=[]
def A(n,x,z,arah=0,emo='netral',**k):
    d=dict(nama=n,x=x,z=z,arah=arah,emosi=emo,aksi='diam',**k)
    if n=='Polisi': d['topi']=1
    return d
def R(n,x,z,motor,helm,arah=0,emo='netral'): return A(n,x,z,arah,emo,naik=1,motor=motor,helm_warna=helm)
def B(e,c,g=None,zoom=.94):
    d=dict(tipe='bebas',e=e,c=c,zoom=zoom,fov=30)
    if g: d['geser']=g
    return d
def E(emo,g=None): return dict(emo=emo,**({'gaya':g} if g else {}))
def shot(loc,dur,aktor,cam,lines=(),waktu='malam',**kw):
    D=[]
    for ln in lines:
        t,who,text=ln[:3]; o=ln[3] if len(ln)>3 else {}
        w=text.split()
        while w:
            n=min(7,len(w))
            if 0<len(w)-n<3: n=len(w)-3
            p=' '.join(w[:n]); w=w[n:]; du=max(1.0,len(p.split())/2.8+.4)
            D.append(dict(mulai=round(t,2),selesai=round(min(dur,t+du),2),nama=who,aktor=who.split()[-1] if who.startswith('Narasi') else who,teks=p,warna=C[who],**o)); t+=du
    for a,b in zip(D,D[1:]): a['selesai']=min(a['selesai'],b['mulai'])
    S.append(dict(lokasi=loc,waktu=waktu,durasi=dur,aktor=aktor,kamera=cam,dialog=D,**kw))
pk=[[1.55,1.5,-1.0,MN],[-1.65,-1.5,.9,MR]]
# 01-04
shot('kota',6,[],B([0,26,30],[0,0,-12],[0,-9,-8]))
shot('jembatan',6,[],B([0,5.5,22],[0,2.6,-12],[0,-1.4,-6]))
shot('jembatan',8,[R('Nano',0,-9,MN,'#101116')],B([4.6,1.0,5.5],[0,1.3,-.5],[-1.2,.2,0]),laju=0,motor=[[-1.8,-1.4,.8,MR]])
S[-1]['aktor'][0].update(ke=[0,0],waktu_gerak=[0,5])
duo=lambda **k:[A('Nano',.9,.5,-.9,bawa=None),A('Riko',-.9,.3,.9,'senang'),A('Dika',-.2,-3,0)]
shot('jembatan',10,duo(),B([0,2.7,10.5],[0,1.7,-.2],[0,-.1,-2.2]),[(.6,'Riko',"Lama banget, Nano!",E('senang','tunjuk')),(2.5,'Nano',"Baru juga datang. Udah ngomel aja.",E('skeptis','bahu')),(5,'Riko',"Gue kira lu nggak jadi.",E('skeptis')),(7.2,'Nano',"Masa gue kalah sebelum mulai?",E('senang','pinggang'))],motor=pk)
# 05-09
shot('jembatan',6,[A('Riko',-.7,.2,.8,'senang'),A('Nano',.9,.4,-.8)],B([.2,2.4,8],[0,1.7,.2]),[(1,'Riko',"Malam ini kita lihat siapa yang paling jago.",E('senang','tunjuk'))],motor=pk)
shot('jembatan',6,[A('Nano',0,.5,-.2,'senang'),A('Riko',-1.7,-1.6,.6),A('Dika',1.7,-2,-.5)],B([.2,2.25,4.8],[0,2.05,.5],zoom=.86),[(1,'Nano',"Lu masih belum kapok kalah?",E('senang','dagu')),(4,'Narator',"(teman-teman tertawa)")],motor=pk,dof=1)
shot('jembatan',6,[A('Nano',.8,1.8,2.9),A('Riko',-.9,1.4,2.6),A('Dika',0,-4,0,'sedih',ke=[0,-.6],waktu_gerak=[0,2.4])],B([.5,2.8,7.4],[0,1.6,-.8]),[(2.6,'Dika',"Bro, serius mau balapan di jalan umum?",E('sedih','bahu'))],motor=pk,dof=1)
shot('jembatan',5,[A('Riko',0,0,.5,'skeptis'),A('Dika',-1.9,-1.4,1.0,'sedih')],B([1.2,2.3,4.6],[0,2,0]),[(1,'Riko',"Kenapa? Takut?",E('skeptis','pinggang'))],motor=pk,dof=1)
shot('jembatan',7,[A('Nano',.55,.4,-.45,'skeptis'),A('Dika',-.9,.1,.7,'sedih')],B([0,2.3,8],[0,1.75,.2],[0,-.8,-1.2]),[(.3,'Dika',"Bukan takut. Gue cuma nggak mau ada yang celaka.",E('sedih','bahu')),(3.8,'Nano',"Udah, santai. Gue cuma mau buktiin kemampuan gue.",E('senang','pinggang'))],motor=pk)
# 10-15
nr=lambda x=0,z=0:R('Nano',x,z,MN,'#101116'); rr=lambda x=0,z=0:R('Riko',x,z,MR,'#5a0f16')
shot('jalan',5,[nr(),rr(-1.9,-.8)],B([1.5,1.55,2.3],[.35,1.1,.45],zoom=.9),parkir=1,dof=1)
shot('jalan',5,[nr(),rr(-1.9,-.8)],B([.7,2.3,4.4],[0,2.0,0]),parkir=1,dof=1)
shot('jalan',5,[rr(-.3,0),nr(1.4,-.8)],B([-2.2,.7,4.6],[.1,1.4,0]),[(.8,'Riko',"Siap?",E('senang')),(2.6,'Nano',"Gas!",E('marah'))],parkir=1)
shot('jalan',8,[nr(.9,0),rr(-1.0,-1.6)],B([0,3.2,10.5],[0,1.3,-1.5],[0,.4,1.5]),laju=11)
shot('jalan',6,[nr(.3,0),rr(-1.6,-2.4)],B([3.9,1.5,2.8],[0,1.2,-.3],[0,0,-1.2]),laju=11)
shot('jalan',6,[nr(0,0),A('Dika',-4.9,-5,.7,'kaget',gaya='tunjuk')],B([.5,2.1,3.6],[0,1.95,.1],zoom=.86),[(2,'Dika',"WOI! POLISI!",E('kaget','tunjuk')),(4,'Nano',"Waduh…",E('kaget'))],laju=9,dof=2,sirine=.8)
# 16-19
berhenti=[nr(.8,1.2),rr(-1.6,2.2)]
shot('jalan',6,berhenti,B([0,4.2,13],[0,1,-4]),patroli=[0,-6],sirine=0)
shot('jalan',7,[A('Polisi',1.9,-5.4,0,'marah',ke=[1.0,-1.6],waktu_gerak=[1.2,5.2])],B([2.6,.9,3.6],[.8,1.9,-4]),mobil=[[0,-6,0]],sirine=0)
shot('jalan',7,[A('Nano',-.1,1.3,.1,'kaget',gaya='garuk'),rr(-1.9,.8)],B([.6,2.5,7.4],[0,1.7,1.0]),motor=[[.9,1.4,0,MN]],mobil=[[0,-6,0]],sirine=0)
pc=dict(mobil=[[0,-7,0]],motor=[[1.9,1.0,-.3,MN],[-2.4,1.6,.4,MR]],sirine=0)
shot('jalan',20,[A('Nano',.75,.6,-1.3,'sedih'),A('Polisi',-.85,.4,1.3,'marah'),A('Riko',-2.2,-1.4,.6,'sedih')],B([0,2.5,8.2],[0,1.75,.3],[0,-.1,-1]),
 [(.4,'Polisi',"Helm dilepas dulu.",E('marah','tunjuk')),(3,'Polisi',"Kamu tahu tadi sedang melakukan apa?",E('marah','pinggang')),(6.4,'Nano',"Iya, Pak.",E('sedih','garuk')),(8.2,'Polisi',"Jalan ini digunakan masyarakat. Bukan tempat balapan.",E('marah','tunjuk')),(12,'Nano',"Maaf, Pak.",E('sedih')),(14.4,'Polisi',"Ikut kami. Kita selesaikan sesuai prosedur.",E('netral','pinggang'))],**pc)
# 20-22 kantor
duduk=lambda emo,**k:A('Nano',0,-.2,0,emo,kasur=True,y=-.1,**k)
shot('kantor',6,[duduk('sedih')],B([0,3.2,11],[0,1.9,-.6]),waktu='ruang')
shot('kantor',6,[duduk('kaget',bawa='hp',gaya='pegang')],B([.3,2,5],[0,1.6,.2]),waktu='ruang',ponsel=1,getar=1)
shot('kantor',23,[duduk('sedih',bawa='hp',gaya='pegang')],B([.9,2.1,5.6],[0,1.65,0],[-.6,-.1,-1.9]),
 [(.4,'Nano',"Halo, Bu.",E('sedih')),(2.2,'Ibu',"Nano, kamu di mana? Sudah malam belum pulang."),(5.8,'Nano',"Aku masih ada urusan, Bu.",E('sedih')),(8.4,'Ibu',"Jangan bikin Ibu khawatir. Hati-hati kalau di jalan."),(13.6,'Nano',"Iya, Bu. Maaf.",E('menangis')),(16,'Narasi Nano',"Gue tadi cuma pengen dianggap hebat sama teman-teman. Tapi gue malah bikin orang rumah khawatir.",E('menangis'))],waktu='ruang',dof=1)
# 23-30 pagi
pg=dict(waktu='pagi')
shot('alun',5,[A('Warga',-1.4,-14,0,ke=[-1.4,-9])],B([0,9,22],[0,1.5,-14],[0,-2.5,-3]),**pg)
shot('alun',6,[A('Nano',0,-7,0,'sedih',ke=[0,-1.5],waktu_gerak=[0,5.6])],B([.6,2.4,4.5],[0,1.6,-6],[0,0,5.5]),**pg)
shot('alun',5,[A('Nano',.7,0,-.9,'sedih'),A('Dika',-4,-2.5,1.0,'netral',ke=[-.8,0],waktu_gerak=[0,3],arah_akhir=.9)],B([0,2.5,9],[0,1.6,-.2]),[(3,'Dika',"Gimana, bro?",E('sedih','bahu'))],**pg)
dn=[A('Nano',.7,0,-.8,'senang'),A('Dika',-.8,0,.8,'netral')]
shot('alun',5,dn,B([-1.3,2.2,4.6],[.6,2.05,0]),[(1.4,'Nano',"Kapok gue.",E('senang','garuk'))],dof=2,**pg)
shot('alun',7,dn,B([0,2.5,8.2],[0,1.75,0]),[(.2,'Dika',"Masih mau balapan?",E('skeptis')),(2,'Nano',"Kalau mau balapan, cari tempat yang memang khusus buat itu.",E('senang','tunjuk')),(5.6,'Dika',"Nah, gitu dong.",E('senang','bahu'))],**pg)
shot('alun',5,[A('Nano',-.8,.2,.9,'senang')],B([-.2,2.2,7.2],[.2,1.3,0],[.4,-.2,-.8]),motor=[[1.0,0,-.5,MN]],dof=1,**pg)
shot('alun',4,[A('Nano',.55,1,3.14159,'senang',ke=[.55,-3],waktu_gerak=[0,4]),A('Dika',-.65,1,3.14159,'senang',ke=[-.65,-3],waktu_gerak=[0,4])],B([0,2.8,9],[0,1.6,-.5],[0,0,-3.4]),**pg)
shot('alun',3,[A('Nano',.55,-6,3.14159),A('Dika',-.65,-6,3.14159)],B([0,4,10],[0,2,-12],[0,9,6]),**pg)
# penutup (di luar 210 detik storyboard)
shot('alun',8,[],B([0,13,20],[0,3,-20],[0,2,2]),[(.3,'Narator',"Keberanian bukan tentang siapa yang paling cepat di jalanan. Tapi siapa yang cukup dewasa untuk tahu kapan harus berhenti.")],**pg)
shot('alun',6,[],B([0,13,20],[0,3,-20]),judul_akhir=1,hitam=True,waktu='pagi',teks=[dict(mulai=2,selesai=6,teks="JANGAN JADIKAN JALANAN TEMPAT MEMBUKTIKAN KEBERANIAN.",y=1100,besar=46),dict(mulai=3,selesai=6,teks="A Film About Choices, Friendship & Consequences",y=1350,besar=34)])

def cam(i,e,c,g=None): S[i]['kamera']=B(e,c,g,.94)
cam(0,[-9,24,26],[-9,0,-14],[0,-9,-8])
cam(2,[6,1.7,7.5],[0,1.4,-.5],[-1.4,.2,0])
cam(9,[2.6,2.0,4.0],[.3,1.25,.35])
cam(10,[.8,2.6,5.4],[0,2.05,0])
cam(11,[-2.6,1.2,8],[.4,1.5,-.2])
cam(13,[7.6,2.0,3.6],[0,1.35,-.6],[0,0,-1.4])
cam(14,[.6,2.3,6.6],[0,1.85,0])
cam(18,[0,2.8,11.5],[-.3,1.75,.2],[0,-.1,-1.2])

cam(2,[2.6,2.0,9.5],[0,1.45,-1.4])
cam(3,[0,3,13.5],[0,1.55,-.3],[0,-.1,-1.5])
cam(4,[.2,2.8,11.5],[0,1.55,.2])
S[6]['aktor'][0].update(x=1.35,z=1.2); S[6]['aktor'][1].update(x=-1.45,z=.8); cam(6,[0,3.2,11],[0,1.6,-.8])
cam(8,[0,2.5,10.5],[0,1.7,.2],[0,-.5,-1.2])
cam(9,[2.0,2.4,3.9],[.35,1.5,.45])
cam(13,[4.2,2.6,9.5],[-.5,1.45,-.9],[0,0,-.8])
cam(16,[3.2,1.6,8],[.9,1.5,-3])
cam(15,[-.3,4.3,15.5],[-.3,1.1,-3])
cam(18,[-.4,2.9,14.5],[-.5,1.6,0],[0,-.1,-1])

cam(24,[0,2.6,11.5],[-.1,1.6,-.2])
cam(26,[0,2.6,10.8],[0,1.7,0])
S[27]['aktor'][0].update(x=-.75); S[27]['motor']=[[.8,0,-.5,MN]]; cam(27,[0,2.7,10],[0,1.4,0],[0,-.2,-.8])
cam(28,[0,3,11],[0,1.6,-.5],[0,0,-3.4])
for s in S:
    for a in s['aktor']:
        if a.get('bawa') is None: a.pop('bawa',None)
json.dump(dict(judul='nano',fps=30,karakter=K,adegan=S),open('cerita.json','w'),ensure_ascii=False)
print(len(S),sum(s['durasi'] for s in S))
