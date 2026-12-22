cd /tmp/claude-0/s/770833075347/scratchpad; W=1100 H=700 tools/w1.sh "$1" "$2" "$3" "$4" && python3 -c "
from PIL import Image
B=Image.new('RGB',(2200,1360))
for i,n in enumerate(['ufer','nah','oben','moor']): B.paste(Image.open(f'outh/$2_{n}.png').convert('RGB'),(i%2*1100,i//2*680))
B.save('outh/$2.png')"
