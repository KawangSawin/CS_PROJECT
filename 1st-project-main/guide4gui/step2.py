import tkinter as tk#first import tkinter
window=tk.Tk()#it will create the window(u give any variable)
window.geometry("400x400")# it will determine the size must put("")
window.title("anything u want")#u can add whatever title u want 
label=tk.Label(window,text="hello world",
               font=('Ariel',40,'bold')
               ,foreground='green'
               ,background='black')
label.pack(10)#to place the label(can also use place command and give the x and y co-ord.)
window.config(background="black")#u can add a colour name or hex value
window.mainloop()#it will display the window
