from PIL import Image, ImageOps
import numpy as np

logo_image = Image.open("/home/nathan/git/spraycoater/images/ubc_logo.bmp")
# logo_image = logo_image.convert("1")
logo_arr = np.array(logo_image)

for row in logo_arr:
    for col in row:
        # if sum(col)/len(col) < 128:
        if col[0] == 0:
            col[0] = 255
            col[1] = 255
            col[2] = 255
        else:
            col[0] = 0
            col[1] = 0
            col[2] = 0

new_image = Image.fromarray(logo_arr)
new_image = new_image.convert("1")
new_image.save("/home/nathan/git/spraycoater/images/ubc_logo_bw.bmp")
inverted_image = new_image.convert("L")
inverted_image = ImageOps.invert(inverted_image)
inverted_image = inverted_image.convert("1")
inverted_image.save("/home/nathan/git/spraycoater/images/ubc_logo_bw_inv.bmp")
