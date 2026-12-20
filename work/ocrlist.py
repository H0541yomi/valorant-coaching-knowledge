import glob,re,sys
for f in sorted(glob.glob('work/stills/*.txt')):
 n=int(f.split('/')[-1].split('_')[0])
 if n<int(sys.argv[1]):continue
 t=' '.join(open(f).read().split())
 if re.search('focus|team|to |note|play|aim|strafe|ight',t,re.I):print(f.split('/')[-1],t[:450])
