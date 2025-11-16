print("THESE QUESTIONS WILL DETERMINE YOUR HOUSE")
gr=0
ra=0
hu=0
sl=0
a=int(input("Q1) Do you like dawn or dusk?              1) Dawn    2)dusk      ="))
if a == 1 :
    gr +=1
    ra +=1
elif a ==2 :
    hu +=1
    sl +=1
else:
    print("Wrong input")
b=int(input("Q2)When i'm dead, I want people to remember me as:1)The good  2) The great  3)The wise  4)The Bold   ="))
if b == 1:
    hu+=2
elif b == 2:
    sl+=2
elif b == 3:
    ra+=2
elif b == 4:
    gr+=2
else:
    print("Wrong input")
c=int(input("Q3)Which kind of instrument most pleases your ears?   1)The violin  2)The trumpet  3)The piano  4)The drum  ="))
if c == 1:
    sl+=4
elif c == 2:
    hu+=4
elif c == 3:
    ra+=2
elif c == 4:
    gr+=2
else:
    print("Wrong input")
print("So you belong to the:")
largest = gr
if ra > largest:
    print("RAVENCLAW")
elif hu > largest:
    print("HUFFLEPUFF")
elif sl > largest:
    print("SLYTHERIN")
else:
    print("GRYFFINDOR")