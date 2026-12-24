import tkinter as tk
import math, random, threading, sys, ctypes, tempfile, wave, struct
from pathlib import Path

ROOT=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))
MODES=["传统松树","酒瓶","汽车模型","乐高积木"]
NOTES={"传统松树":[523,659,784,659,587,698,880,784,659,784,988,880],
"酒瓶":[392,494,587,659,587,494,440,523,659,784,659,587],
"汽车模型":[220,330,440,330,247,370,494,370,196,294,392,494],
"乐高积木":[659,784,988,784,659,523,659,784,1047,988,784,659,784,988]}
GOLD="#f1d28a"; MAGENTA="#ff00ff"

def make_track(mode):
    path=Path(tempfile.gettempdir())/("noel_"+str(MODES.index(mode))+".wav")
    if not path.exists():
        sr=22050; frames=[]
        for freq in NOTES[mode]:
            dur=.34 if mode=="酒瓶" else (.27 if mode=="汽车模型" else .38)
            for i in range(int(sr*dur)):
                t=i/sr; env=min(1,t*20)*min(1,(dur-t)*8)
                if mode in ("传统松树","酒瓶"):
                    v=math.sin(2*math.pi*freq*t)*math.exp(-2.5*t)+.25*math.sin(2*math.pi*freq*2.7*t)*math.exp(-5*t)
                else:
                    v=math.sin(2*math.pi*freq*t)*math.exp(-3.5*t)+.18*math.sin(2*math.pi*freq*2*t)*math.exp(-7*t)
                frames.append(int(max(-1,min(1,v*env*.18))*32767))
        with wave.open(str(path),"wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
            f.writeframes(b"".join(struct.pack("<h",v) for v in frames))
    return path

class Noel:
 def __init__(self,root):
    self.root=root; root.title("NOËL Christmas Ornament"); root.geometry("460x620+120+80")
    root.overrideredirect(True); root.attributes("-topmost",True); root.configure(bg=MAGENTA)
    try: root.attributes("-transparentcolor",MAGENTA)
    except tk.TclError: pass
    self.mode=MODES[0]; self.music=True; self.clickthrough=False; self.drag=None; self.tick=0
    self.snow=[[random.randrange(460),random.randrange(620),random.uniform(.5,1.6)] for _ in range(60)]
    self.stop=threading.Event()
    self.c=tk.Canvas(root,width=460,height=620,bg=MAGENTA,highlightthickness=0); self.c.pack()
    self.c.bind("<ButtonPress-1>",self.press); self.c.bind("<B1-Motion>",self.move); self.c.bind("<Button-3>",self.menu)
    root.bind("<Escape>",lambda e:self.quit()); root.bind("<Control-Alt-t>",lambda e:self.toggle_clickthrough()); root.bind("<Control-Alt-m>",lambda e:self.toggle_music())
    self.paint(); self.tray=None; self.install_tray(); self.play(); self.animate()
 def paint(self):
    c=self.c; c.delete("all")
    c.create_oval(55,55,405,520,fill="#183a30",outline="")
    c.create_oval(85,75,375,500,outline="#a8894f",width=1)
    c.create_text(230,35,text="✦  NOËL  ✦",fill=GOLD,font=("Georgia",17,"bold"))
    c.create_text(230,60,text="A LITTLE CHRISTMAS MAGIC",fill="#dce5d9",font=("Segoe UI",8,"bold"))
    c.create_text(230,92,text=self.mode,fill="#fff0ce",font=("Microsoft YaHei",12,"bold"))
    self.tree()
    c.create_oval(110,500,350,535,fill="#6d5430",outline="#e6c77e",width=2)
    c.create_oval(125,500,335,526,fill="#203e32",outline=GOLD)
    c.create_text(230,513,text="NOËL  ·  2026",fill="#f7e6bd",font=("Georgia",9,"bold"))
    c.create_text(230,555,text="圣 诞 快 乐",fill="#f5d58e",font=("Microsoft YaHei",27,"bold"))
    c.create_text(230,582,text="MAY YOUR DAYS BE MERRY & BRIGHT",fill="#d0d9cf",font=("Georgia",8))
    c.create_rectangle(45,595,415,618,fill="#1d382e",outline="#a58b55")
    for i,(label,mode) in enumerate(zip(["传统","酒瓶","汽车","乐高"],MODES)):
        x=90+i*94; c.create_text(x,606,text=label,fill=GOLD if self.mode==mode else "#c4d3c8",font=("Microsoft YaHei",9,"bold"),tags=("mode",str(i)))
        c.tag_bind(str(i),"<Button-1>",lambda e,m=mode:self.change(m))
    c.create_text(230,120,text="♫ 音乐："+("开" if self.music else "关"),fill=GOLD,font=("Microsoft YaHei",9,"bold"),tags="music")
    c.tag_bind("music","<Button-1>",lambda e:self.toggle_music())
 def tree(self):
    c=self.c; c.create_text(230,157,text="★",fill="#ffe6a3",font=("Arial",43))
    if self.mode=="传统松树":
        for y,w in [(230,66),(280,91),(340,120),(405,151),(470,177)]:
            c.create_polygon(230-w,y,230,y-82,230+w,y,fill="#176447",outline="#75a982",width=2)
        for i in range(42):
            y=240+i*5; x=230+math.sin(i*.48)*(65+i*2.5)
            c.create_oval(x-3,y-3,x+3,y+3,fill="#f0cf79",outline="")
        for x,y,col in [(193,285,"#d64e45"),(270,310,"#e7c778"),(165,370,"#e7c778"),(295,390,"#d64e45"),(220,430,"#d64e45"),(260,460,"#e7c778")]:
            c.create_oval(x-8,y-8,x+8,y+8,fill=col,outline="#fff0c9",width=2)
        c.create_rectangle(210,470,250,500,fill="#805332",outline="#c49b60",width=2)
    elif self.mode=="酒瓶":
        items=[(230,245,42,90,"#a4c39a"),(180,315,40,108,"#315d49"),(280,315,40,108,"#7b3434"),(140,395,38,118,"#ad9458"),(185,405,40,132,"#315d49"),(230,405,40,140,"#a4c39a"),(275,405,40,132,"#7b3434"),(320,395,38,118,"#ad9458")]
        for x,y,w,h,col in items:
            c.create_rectangle(x-w/2,y-h/2,x+w/2,y+h/2,fill=col,outline="#ead9aa",width=2)
            c.create_rectangle(x-7,y-h/2-14,x+7,y-h/2+3,fill="#c5a65f",outline="#f4dda0")
            c.create_rectangle(x-w/2+4,y-6,x+w/2-4,y+8,fill="#d8c38c",outline="")
            c.create_text(x,y,text="N",fill="#355545",font=("Georgia",9,"bold"))
    elif self.mode=="汽车模型":
        cars=[(230,245,76,"#c69f58"),(175,325,78,"#b94a42"),(285,325,78,"#4d8492"),(135,410,78,"#c69f58"),(195,415,82,"#4d8492"),(265,415,82,"#b94a42"),(325,410,78,"#d2b96f"),(180,475,82,"#b94a42"),(280,475,82,"#c69f58")]
        for x,y,w,col in cars:
            c.create_rectangle(x-w/2,y-15,x+w/2,y+12,fill=col,outline="#f5e4bd",width=2)
            c.create_polygon(x-w*.29,y-15,x-w*.16,y-33,x+w*.17,y-33,x+w*.3,y-15,fill=col,outline="#f5e4bd",width=2)
            c.create_rectangle(x-w*.12,y-29,x+w*.12,y-19,fill="#b8d2c9",outline="")
            for xx in [x-w*.28,x+w*.28]: c.create_oval(xx-9,y+3,xx+9,y+21,fill="#17231f",outline="#e2d5b8",width=2)
    else:
        colors=["#c84438","#d8b24e","#287653","#397ca3"]
        for ri,(y,n) in enumerate([(240,2),(315,3),(395,4),(470,5)]):
            bw=46; bh=39
            for j in range(n):
                x=230-n*bw/2+j*bw; col=colors[(j+ri)%4]
                c.create_rectangle(x,y,x+bw-3,y+bh,fill=col,outline="#f4d99e",width=2)
                c.create_oval(x+8,y-7,x+18,y+4,fill=col,outline="#f4d99e"); c.create_oval(x+27,y-7,x+37,y+4,fill=col,outline="#f4d99e")
 def change(self,m):
    self.mode=m; self.paint()
    if self.music:self.play()
 def toggle_music(self):
    self.music=not self.music
    if self.music:self.play()
    else:self.stop_audio()
    self.paint()
 def play(self):
    self.stop_audio()
    if not self.music:return
    self.stop=threading.Event(); path=make_track(self.mode)
    def run():
        try:
            import winsound
            while not self.stop.is_set(): winsound.PlaySound(str(path),winsound.SND_FILENAME)
        except Exception: pass
    threading.Thread(target=run,daemon=True).start()
 def stop_audio(self):
    self.stop.set()
    try:
        import winsound; winsound.PlaySound(None,winsound.SND_PURGE)
    except Exception: pass
 def toggle_clickthrough(self):
    try:
        hwnd=self.root.winfo_id(); idx=-20; ex=ctypes.windll.user32.GetWindowLongW(hwnd,idx)
        ex|=0x80000
        if self.clickthrough: ex&=~0x20
        else: ex|=0x20
        ctypes.windll.user32.SetWindowLongW(hwnd,idx,ex); self.clickthrough=not self.clickthrough
    except Exception: self.clickthrough=False
 def install_tray(self):
    try:
        import pystray
        from PIL import Image,ImageDraw
        im=Image.new("RGBA",(64,64),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.polygon([(32,3),(6,56),(58,56)],fill=(23,105,69,255),outline=(232,199,126,255)); d.ellipse((27,0,37,10),fill=(255,225,150,255))
        menu=pystray.Menu(pystray.MenuItem("鼠标穿透开关",lambda:self.root.after(0,self.toggle_clickthrough)),pystray.MenuItem("音乐开关",lambda:self.root.after(0,self.toggle_music)),pystray.MenuItem("退出",lambda:self.root.after(0,self.quit)))
        self.tray=pystray.Icon("NoelChristmas",im,"NOËL Christmas",menu)
        threading.Thread(target=self.tray.run,daemon=True).start()
    except Exception: pass
 def menu(self,e):
    m=tk.Menu(self.root,tearoff=0); m.add_command(label="鼠标穿透 Ctrl+Alt+T",command=self.toggle_clickthrough); m.add_command(label="音乐开关 Ctrl+Alt+M",command=self.toggle_music); m.add_separator(); m.add_command(label="退出",command=self.quit)
    try:m.tk_popup(e.x_root,e.y_root)
    finally:m.grab_release()
 def press(self,e):
    if not self.clickthrough:self.drag=(e.x_root-self.root.winfo_x(),e.y_root-self.root.winfo_y())
 def move(self,e):
    if self.drag and not self.clickthrough:self.root.geometry(f"+{e.x_root-self.drag[0]}+{e.y_root-self.drag[1]}")
 def animate(self):
    self.tick+=1; self.c.delete("fx")
    for f in self.snow:
        f[1]+=f[2]; f[0]+=math.sin((self.tick+f[1])*.017)*.25
        if f[1]>620:f[1]=-5; f[0]=random.randint(0,460)
        self.c.create_oval(f[0],f[1],f[0]+2,f[1]+2,fill="#f0f4e9",outline="",tags="fx")
    p=1+.1*math.sin(self.tick*.08); self.c.create_oval(230-34*p,157-34*p,230+34*p,157+34*p,outline="#d6b96f",width=1,tags="fx")
    self.root.after(45,self.animate)
 def quit(self):
    self.stop_audio()
    try:
        if self.tray:self.tray.stop()
    except Exception:pass
    self.root.destroy()

if __name__=="__main__":
 root=tk.Tk(); app=Noel(root); root.mainloop()
