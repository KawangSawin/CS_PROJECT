import tkinter as tk
window =tk.Tk()
window.geometry("1980x1080")
window.title("YEAR PREDICTOR")
entry = tk.Entry(window)
entry.pack(pady=10)
label=tk.Label(window,text="enter the current year above")
label.pack(pady=10)
def on_click():
    cr = entry.get()
    window.after(2000,lambda:step1(cr))
def step1(cr):
    label.config(text="collecting data")
    window.after(2000,lambda:step2(cr))
def step2(cr):
    label.config(text="almost there")
    window.after(1000,lambda:done(cr))
def done(cr):
    label.config(text=(f"the current year is:{cr}"))
button = tk.Button(window, text="Run", command=on_click)
button.pack(pady=10)
window.mainloop()