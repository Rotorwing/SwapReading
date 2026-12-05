from pypdf import PdfReader

parameter = {
    'columns': {'en':[], 'fr':[]},
}

def get_param(idx, lang):
    return keys[inx][lang]

def visitor(text, cm, tm, font_dict, font_size):
    length = len(text)
    font = font_dict.get("/BaseFont", '').split('+')[-1] if font_dict is not None else ""
    position_y = tm[5]
    if(length > 3 and font == 'GoudySCldsStd' and font_size == 1.0 and position_y < 600):
        # print(text, font_dict['/BaseFont'], font_dict['/Encoding'], font_dict['/Subtype'], font_dict['/FontDescriptor'])
        # print(text, font_dict['/BaseFont'], font_dict['/FontDescriptor']['/Ascent'], font_dict['/FontDescriptor']['/FontWeight'], font_dict['/FontDescriptor']['/ItalicAngle'], font_dict['/FontDescriptor']['/FontBBox'])
        
        print(text, font_dict['/BaseFont'], font_size)
        if(length < 8):
            print()
        # print(text, end='')

def pasre_bom(reader, lang):
    verses = []
    verse_num = 5
    param = lambda idx: get_key(idx, lang)
    # printing number of pages in pdf file
    # print(len(reader.pages))

    # creating a page object
    for pg_num in range(23, 24):
        page = reader.pages[pg_num]
        page_text = page.extract_text(visitor_text=visitor)



reader = PdfReader('src/input/bom_en.pdf')
pasre_bom(reader, 'en')


# rejoice, and his whole heart was 
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# filled, because of the things which 
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# he had seen, yea, which the Lord 
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]

# :10;  
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Omni 1:15.   /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# bylon. /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# God, Po
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# wer of. /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Ne. 26
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# :25 (24–28);  
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Alma 5:34 (33–36);  
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Ne. 9
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# :14 (13–14). /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Ezek. 1:
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# 1;  
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# JS—H 1:24 (21–25). /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]