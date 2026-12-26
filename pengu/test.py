"""python3 pengu/test.py"""
import time, xml.dom.minidom
import draw

plain = draw.plain_sky()
xml.dom.minidom.parseString(draw.draw(plain))
for kind, much, words in {*draw.CODES.values()}:
    for hours in range(0, 24, 3):
        xml.dom.minidom.parseString(draw.draw({**plain, 'kind': kind, 'much': much, 'words': words, 'warm': 14, 'cover': .8}, time.time() + hours * 3600))
print('ok')
