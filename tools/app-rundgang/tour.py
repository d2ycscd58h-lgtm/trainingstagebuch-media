import numpy as np,soundfile as sf,json,re,difflib,sys
import kand
from kand import st,hoer,r16
from akzent import lang
import sherpa_onnx as so
L=sys.argv[1]
T={'de':['So funktioniert dein Trainingstagebuch. Alles im Schnelldurchlauf.','Tippe auf eine Übung. Oben siehst du, was du letztes Mal geschafft hast, und dein Ziel für heute.','Die Sätze sind schon vorbereitet. Geschafft? Dann tippe auf den Haken, oder ändere einfach die Zahlen.','Danach startet die Pause von selbst.','Ein Tipp auf die Satznummer, und du wählst Aufwärmsatz, Dropsatz oder deine Anstrengung.','Trainierst du jede Seite einzeln, trägst du links ein. Rechts füllt sich automatisch.','Das kleine i zeigt dir die Übung in drei D. Dreh die Figur einfach mit dem Finger.','Keine Idee? Die App stellt dir ein Training aus deinen ausgeruhten Muskeln zusammen.','Feste Pläne speicherst du als Routine.','Im Kalender tippst du auf einen Tag in der Zukunft und planst dein nächstes Training.','Im Verlauf findest du alle Trainings. Abgeschlossene Monate sind eingeklappt. Sichere dort ab und zu deine Daten.','Die Muskelkarte zeigt dir, was du gut trainiert hast und was zu kurz kommt.','Abzeichen sammelst du nebenbei. Mit Freunden kannst du dich vergleichen.','Unter Ernährung findest du Rezepte mit Kalorien und Eiweiß.','In den Einstellungen wählst du dein Trainingsziel, die Pausenlänge und deine Studios.','Und jetzt viel Spaß beim Training!'],
'en':['This is how your workout log works. Everything at a glance.','Tap an exercise. At the top you see what you did last time and your goal for today.','Your sets are already prepared. Done? Tap the check mark, or simply change the numbers.','Then the rest timer starts by itself.','Tap the set number to choose warm-up, drop set or your effort.','Training each side separately? Enter the left side, and the right one fills in automatically.','The small i shows you the exercise in three D. Just turn the figure with your finger.','No idea what to train? The app builds a workout from your rested muscles.','Save your fixed plans as routines.','In the calendar, tap a day in the future and plan your next workout.','The history holds all your workouts. Finished months are collapsed. Save a backup there from time to time.','The muscle map shows what you trained well and what you missed.','You collect badges along the way. And you can compare yourself with friends.','Under nutrition you find recipes with calories and protein.','In the settings you choose your training goal, the rest length and your gyms.','And now, enjoy your workout!']}[L]
asr=so.OfflineRecognizer.from_whisper(encoder=kand.W+'encoder.int8.onnx',decoder=kand.W+'decoder.int8.onnx',tokens=kand.W+'tokens.txt',language=L,num_threads=2)
def hoer(x,sr): s=asr.create_stream();s.accept_waveform(16000,r16(x,sr));asr.decode_stream(s);return s.result.text.strip()
def sup(t,text,sid,speed,steps):
    g=so.GenerationConfig();g.sid=sid;g.speed=speed;g.num_steps=steps;g.extra={'lang':L};a=t.generate(text,g);return np.array(a.samples,np.float32),a.sample_rate
N=lambda s:re.sub(r'[^a-zäöüß ]','',s.lower().replace('3-d','drei d').replace('3d','drei d' if L=='de' else 'three d').replace('3 d','drei d').replace('-',' '))
s=st();D=[];O='/home/claude/work/tour/'
for i,t in enumerate(T):
    b=None
    for k in range(6):
        x,sr=sup(s,t,5,[1.08,1.12,1.04][k%3],[12,16][k//3]);q=np.where(np.abs(x)>.006*np.abs(x).max())[0];x=x[max(0,q[0]-int(.02*sr)):q[-1]+int(.13*sr)]
        h=hoer(x,sr);r=difflib.SequenceMatcher(None,N(t).split(),N(h).split()).ratio();d=lang(r16(x,sr))[0] if L=='de' else 1;w=r*.75+d*.25
        if b is None or w>b[0]+.001: b=(w,r,d,x,sr,h)
        if r==1 and d>.95 and k>=1: break
    w,r,d,x,sr,h=b;sf.write(f'{O}{L}_{i}.wav',x,sr);D.append(round(len(x)/sr,3));print(i,round(r,2),round(float(d),2),D[-1],h,flush=True)
json.dump({'t':T,'d':D},open(f'{O}{L}.json','w'));print(sum(D))
