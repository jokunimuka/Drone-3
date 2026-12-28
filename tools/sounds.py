# Нарезает звуки оружия из Free Firearm Sound Library (CC0) в assets/sfx/*.mp3
# Запуск: python tools/sounds.py <папка с копией github.com/buddingmonkey/FreeFirearmsSFXLibrary>
import subprocess, sys, os
import numpy as np
S=sys.argv[1]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','sfx'); os.makedirs(D,exist_ok=True); R=48000
P,M='Prepared SFX/','Master Tracks/'
# имя: файл, примерное начало, длина, громкость, срез низов
C={'sg1':(P+'Nova/O_21P',.40,1.9,.95,25),'sg2':(P+'Nova/O_21P',3.45,1.9,.95,25),'sg3':(P+'Model 12/K_22P',.80,1.9,.95,25),
 'sgf1':(M+'Nova/O_15',1.05,2.6,.9,40),'sgf2':(M+'Nova/O_15',7.40,2.6,.9,40),
 'mg1':(P+'Mosin Nagant/M_21P',1.0,1.3,.95,35),'mg2':(P+'Mosin Nagant/M_21P',5.0,1.3,.95,35),'mg3':(P+'Mosin Nagant/M_21P',9.15,1.3,.95,35),'mg4':(P+'Mosin Nagant/M_21P',14.1,1.3,.95,35),
 'mgf1':(M+'Mosin Nagant/M_23',1.0,2.2,.9,40),'mgf2':(M+'Mosin Nagant/M_23',9.9,2.2,.9,40),
 'pump':(M+'Nova/O_6',1.15,.62,.8,90),'load1':(M+'Nova/O_3',1.55,.5,.7,90),'load2':(M+'Nova/O_3',6.95,.5,.7,90),'load3':(M+'Nova/O_3',11.75,.5,.7,90),
 'off':(M+'AK-47/C_11',.30,.5,.7,80),'on':(M+'AK-47/C_10',.30,.5,.8,80),'pull':(M+'AK-47/C_12',.25,.6,.8,80),'go':(M+'AK-47/C_13',.20,.5,.8,80),'click':(M+'Nova/O_8',.25,.4,.7,90)}
tot=0
for n,(f,t,L,g,hp) in C.items():
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{S}/{f}.wav','-af',f'highpass=f={hp}','-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,'f4').reshape(-1,2); i=max(0,int((t-.09)*R)); w=np.abs(a[i:i+int(.32*R)]).max(1); k=i+int(np.argmax(w>w.max()*.12))-int(.003*R); b=a[max(0,k):k+int(L*R)].copy()
    k2=7 if n[:3]=='sg1' or n in('sg2','sg3') else 5 if n[:2]=='sg' else 4 if n[:2]=='mg' else 1.5                       # щелчок выстрела короткий: прижимаем пик, чтобы был слышен сам удар и эхо
    b=np.tanh(b/np.abs(b).max()*k2); b*=g/np.abs(b).max(); e=int(L*R*.45); b[-e:]*=(np.linspace(1,0,e)**1.6)[:,None]; b[:48]*=np.linspace(0,1,48)[:,None]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','libmp3lame','-q:a','3',f'{D}/{n}.mp3'],input=b.astype('f4').tobytes(),check=True); tot+=os.path.getsize(f'{D}/{n}.mp3')
    print(n,'%.2f'%(len(b)/R),'начало',round(k/R,3))
print(tot//1024,'КБ')
