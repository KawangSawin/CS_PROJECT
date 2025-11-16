#how to make a gui using tkinter
import tkinter as tk#first import tkinter
from PIL import Image,ImageTk #then import pillow(PIL)
window=tk.Tk()#it will create the window(u give any variable)
window.geometry("400x400")# it will determine the size must put("")
window.title("anything u want")#u can add whatever title u want 
window.config(background="black")#u can add a colour name or hex value

#to add a photo in the window
img=Image.open("Logo.ico")#choose ur image
img = img.resize((100,100))#optional resize
photo=ImageTk.PhotoImage(img)
label = tk.Label(window, image=photo, bg="black")
label.pack(pady=20)

#to add a logo
window.iconbitmap("Logo.ico")
window.mainloop()#it will display the window
