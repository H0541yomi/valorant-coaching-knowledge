from read import *
def append(source):
 p=Path('work/rules');lines=p.read_text().strip().splitlines()
 for line in source.strip().splitlines():
  if not line or line in lines:continue
  n,s,topic,trigger,action,reason,check,caveat=line.strip().split('|')
  assert read(int(n)) and 0<=int(s)<v[int(n)]['duration'],line
  lines.append(line);print(len(lines),n,action[:28])
 p.write_text('\n'.join(lines)+'\n')
if __name__=='__main__':append(sys.stdin.read())
