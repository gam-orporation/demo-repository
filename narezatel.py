import os
from PIL import Image

img = Image.open("SPRITE_SHEET.png").convert("RGBA")
width, height = img.size

# Правильная сетка: 11 строк и 10 столбцов
rows = 11
cols = 10
frame_w = width / cols
frame_h = height / rows

os.makedirs("frames", exist_ok=True)

for row in range(rows):
    for col in range(cols):
        left = round(col * frame_w)
        top = round(row * frame_h)
        right = round((col + 1) * frame_w)
        bottom = round((row + 1) * frame_h)
        
        frame = img.crop((left, top, right, bottom))
        
        # Пропускаем пустые кадры (если фон прозрачный)
        if frame.getextrema()[3][1] == 0:
            continue
            
        frame.save(f"frames/row_{row+1}_frame_{col+1}.png")

print("Готово! Кадры сохранены в папку frames.")