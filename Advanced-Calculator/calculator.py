
import tkinter as tk
from tkinter import messagebox
import json
from pathlib import Path
import math

HISTORY = Path("history.json")

class CalculatorGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Advanced Calculator")
        self.root.geometry("360x520")
        self.expr = ""

        self.display = tk.Entry(self.root, font=("Arial",20), justify="right")
        self.display.pack(fill="x", padx=10, pady=10, ipady=10)

        buttons = [
            "7","8","9","/",
            "4","5","6","*",
            "1","2","3","-",
            "0",".","=","+",
            "C","√","x²","%"
        ]

        frame = tk.Frame(self.root)
        frame.pack()

        r=c=0
        for b in buttons:
            tk.Button(frame,text=b,width=8,height=3,
                      command=lambda x=b:self.click(x)).grid(row=r,column=c,padx=2,pady=2)
            c+=1
            if c==4:
                c=0;r+=1

    def click(self,val):
        if val=="=":
            try:
                res=str(eval(self.expr))
                self.save(self.expr,res)
                self.expr=res
            except:
                messagebox.showerror("Error","Invalid Expression")
                self.expr=""
        elif val=="C":
            self.expr=""
        elif val=="√":
            try:
                self.expr=str(math.sqrt(float(self.expr)))
            except:
                self.expr=""
        elif val=="x²":
            try:
                self.expr=str(float(self.expr)**2)
            except:
                self.expr=""
        elif val=="%":
            try:
                self.expr=str(float(self.expr)/100)
            except:
                self.expr=""
        else:
            self.expr+=val
        self.display.delete(0,tk.END)
        self.display.insert(0,self.expr)

    def save(self,e,r):
        data=[]
        if HISTORY.exists():
            try:
                data=json.loads(HISTORY.read_text())
            except:
                data=[]
        data.append({"expression":e,"result":r})
        HISTORY.write_text(json.dumps(data,indent=2))

    def run(self):
        self.root.mainloop()
