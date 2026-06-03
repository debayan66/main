import customtkinter as ctk
from PIL import Image

ctk.set_appearance_mode("dark")

app = ctk.CTk()
app.geometry("600x800")

img = Image.open(r"C:\Users\debay\PycharmProjects\pythonProject2\images\food_bg.png")
ctk_img = ctk.CTkImage(img, size=(520, 800))

label = ctk.CTkLabel(app, image=ctk_img, text="")
label.pack(fill="both", expand=True)

app.mainloop()