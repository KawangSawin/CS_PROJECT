import tkinter as tk
window =tk.Tk()
window.geometry("400x400")
window.title("Age Gusser")
entry = tk.Entry(window)
entry.pack(pady=10)
label = tk.Label(window, text="Enter your age above")
label.pack(pady=10)
def on_click():
    age = entry.get()
    window.after(2000,lambda:step1(age))
def step1(age):
    label.config(text="the age guesser is running")
    window.after(2000,lambda:step2(age))
def step2(age):
    label.config(text="almost there")
    window.after(1000,lambda:done(age))
def done(age):
    label.config(text=(f"your age is:{age}"))
button = tk.Button(window, text="Run", command=on_click)
button.pack(pady=10)
window.mainloop()
